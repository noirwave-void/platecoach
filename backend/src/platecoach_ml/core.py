"""Dependency-free baselines and evaluation; never labels unobserved items negative."""
from collections import Counter, defaultdict
from datetime import datetime
import math
import hashlib
import json


def policy_hash(meta):
    return hashlib.sha256(json.dumps(meta.get('policy',{}),sort_keys=True,separators=(',',':')).encode()).hexdigest()


def instant(value):
    d = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if d.tzinfo is None or d.utcoffset() is None:
        raise ValueError('timezone required')
    return d


def authorize(meta, approval=None):
    if meta.get('origin') == 'synthetic_test_fixture':
        return
    if meta.get('origin') != 'external':
        raise ValueError('first-party/unknown origin cannot train shared model')
    a = approval or {}
    if not (meta.get('source_sha256') and a.get('source_sha256') == meta['source_sha256']
            and a.get('rights_status') == 'approved' and a.get('protocol_status') == 'approved'
            and a.get('rights_evidence_id') and a.get('protocol_id')
            and a.get('policy_sha256') == policy_hash(meta)
            and {'training', 'evaluation'}.issubset(a.get('permitted_uses', []))):
        raise ValueError('source-bound rights and protocol approvals required before real fit')


def checked_rows(rows, meta, approval):
    authorize(meta, approval)
    rows = list(rows)
    if meta.get('origin') == 'external':
        if meta.get('policy',{}).get('split_kind')=='participant_food_group':
            if any(r.get('partition')!='train' for r in rows):
                raise ValueError('held-out group reached fit')
        else:
            cutoff = instant(meta['policy']['validation'])
            if any(instant(r['time']) >= cutoff for r in rows):
                raise ValueError('held-out event reached fit')
    scale=meta.get('rating_scale')
    if scale is not None and (len(scale)!=2 or not all(math.isfinite(float(x)) for x in scale) or scale[0]>=scale[1]):
        raise ValueError('invalid declared source rating scale')
    if any(not math.isfinite(float(r['rating'])) or
           (not scale[0]<=r['rating']<=scale[1] if scale else r['rating'] not in (1,2,3,4,5)) for r in rows):
        raise ValueError('explicit rating outside declared source scale')
    return rows


class Popularity:
    def fit(self, rows, *, meta, approval=None):
        rows = checked_rows(rows, meta, approval)
        self.counts = Counter(r['item'] for r in rows if r['rating'] >= meta.get('policy',{}).get('positive_threshold',4))
        return self

    def score(self, user, item):
        return self.counts[item]


class RatingBias:
    """Regularized squared-error global + user + item biases, coordinate descent."""
    def __init__(self, regularization=10., iterations=10):
        if regularization <= 0 or iterations < 1:
            raise ValueError('positive regularization and iterations required')
        self.reg, self.iterations = regularization, iterations

    def fit(self, rows, *, meta, approval=None):
        rows = checked_rows(rows, meta, approval)
        if not rows:
            raise ValueError('no ratings')
        self.mean = sum(r['rating'] for r in rows)/len(rows)
        self.lower,self.upper=meta.get('rating_scale',(1.,5.))
        users, items = defaultdict(list), defaultdict(list)
        for r in rows:
            users[r['user']].append(r); items[r['item']].append(r)
        self.users, self.items = defaultdict(float), defaultdict(float)
        for _ in range(self.iterations):
            for u, rs in users.items():
                self.users[u] = sum(r['rating']-self.mean-self.items[r['item']] for r in rs)/(self.reg+len(rs))
            for i, rs in items.items():
                self.items[i] = sum(r['rating']-self.mean-self.users[r['user']] for r in rs)/(self.reg+len(rs))
        return self

    def score(self, user, item):
        return min(self.upper, max(self.lower, self.mean+self.users.get(user, 0.)+self.items.get(item, 0.)))


def content_tokens(content):
    """Exact feature allowlist; no arbitrary text/aggregate or health features."""
    return {f'ingredient:{str(x).casefold().strip()}' for x in (content.get('ingredients') or []) if x} | {
        f'name:{x}' for x in content.get('name_tokens',[]) if x} | {
        f'category:{content["category"].casefold()}' for _ in [0] if content.get('category')}


class ContentPreference:
    """Train-vocabulary binary content cosine against prior observed-positive items."""
    def fit(self, rows, *, content, mode, meta, approval=None):
        rows = checked_rows(rows, meta, approval)
        if mode not in ('snapshot_limited','cross_sectional'):
            raise ValueError('unversioned Food.com content forbidden in strict temporal experiment')
        if mode=='cross_sectional' and meta.get('policy',{}).get('split_kind')!='participant_food_group':
            raise ValueError('cross-sectional mode requires a declared group split')
        if meta.get('origin')=='external' and mode not in (approval or {}).get('approved_modes',[]):
            raise ValueError('snapshot experiment not approved')
        rows = list(rows)
        vocabulary = set()
        for r in rows:
            vocabulary.update(content_tokens(content.get(r['item'], {})))
        self.vocabulary, self.content = vocabulary, content
        self.profiles = defaultdict(Counter)
        for r in rows:
            if r['rating'] >= meta.get('policy',{}).get('positive_threshold',4):
                self.profiles[r['user']].update(self.vector(r['item']))
        return self

    def vector(self, item):
        return content_tokens(self.content.get(item, {})) & self.vocabulary

    def score(self, user, item):
        v, p = self.vector(item), self.profiles.get(user, {})
        denominator = math.sqrt(len(v)*sum(x*x for x in p.values()))
        return sum(p.get(x, 0) for x in v)/denominator if denominator else 0.

    def score_with_preferences(self, user, item, ingredient_preferences):
        """Explicit inference-only preferences; never updates shared parameters."""
        p = Counter(self.profiles.get(user, {}))
        p.update(content_tokens({'ingredients':ingredient_preferences}) & self.vocabulary)
        v = self.vector(item)
        denominator = math.sqrt(len(v)*sum(x*x for x in p.values()))
        return sum(p.get(x,0) for x in v)/denominator if denominator else 0.

    def score_with_named_preferences(self,user,item,name_tokens):
        """Explicit food-name likes; never inferred ingredient/allergen evidence."""
        p=Counter(self.profiles.get(user,{}))
        p.update({f'name:{t}' for t in name_tokens}&self.vocabulary)
        v=self.vector(item);denominator=math.sqrt(len(v)*sum(x*x for x in p.values()))
        return sum(p.get(x,0) for x in v)/denominator if denominator else 0.


class Hybrid:
    """Fixed development weight; no claim of a chosen production algorithm."""
    def __init__(self, bias, content, content_weight=.5):
        if not 0 <= content_weight <= 1:
            raise ValueError('weight outside [0,1]')
        self.bias, self.content, self.weight = bias, content, content_weight

    def score(self, user, item):
        return (1-self.weight)*(self.bias.score(user,item)-self.bias.lower)/(self.bias.upper-self.bias.lower) + self.weight*self.content.score(user,item)


def rating_metrics(truth, predictions):
    pairs = list(zip(truth, predictions, strict=True))
    if not pairs:
        return {'n': 0, 'mae': None, 'rmse': None}
    if any(not math.isfinite(float(x)) for pair in pairs for x in pair):
        raise ValueError('nonfinite rating or prediction')
    errors = [a-b for a,b in pairs]
    return {'n': len(pairs), 'mae': sum(map(abs,errors))/len(pairs),
            'rmse': math.sqrt(sum(e*e for e in errors)/len(pairs))}


def ranking_metrics(ranked, positives, candidates, k=10):
    if k < 1 or len(ranked) != len(set(ranked)) or not set(ranked) <= set(candidates):
        raise ValueError('invalid slate/candidate universe')
    eligible = set(positives) & set(candidates)
    if not eligible:
        return {'ndcg': None, 'recall': None, 'hit': None, 'positive_retention': len(eligible),
                'source_positives': len(set(positives))}
    hits = [int(i in eligible) for i in ranked[:k]]
    dcg = sum(h/math.log2(j+2) for j,h in enumerate(hits))
    ideal = sum(1/math.log2(j+2) for j in range(min(k,len(eligible))))
    return {'ndcg': dcg/ideal, 'recall': sum(hits)/len(eligible), 'hit': int(any(hits)),
            'positive_retention': len(eligible), 'source_positives': len(set(positives))}


def eligible(item, constraints):
    """Fixture/serving eligibility audit; missing evidence fails applicable rules."""
    if not item.get('food_valid', False):
        return False
    for field, wanted in [('allergens', 'excluded_allergens'), ('ingredients', 'excluded_ingredients')]:
        if constraints.get(wanted) and (item.get(field) is None or
                set(constraints[wanted]) & set(item[field])):
            return False
    if constraints.get('required_tags') and not set(constraints['required_tags']) <= set(item.get('tags', [])):
        return False
    if constraints.get('remaining') is not None:
        values = item.get('nutrients', {})
        if not item.get('basis_verified'):
            return False
        for key, budget in constraints['remaining'].items():
            value = values.get(key)
            if value is None or not math.isfinite(float(value)) or value < 0 or value > budget:
                return False
    return True


def candidates_at(recipes, query_time, seen=()):
    """Published recipes only; caller supplies as-of history, never future events."""
    t = instant(query_time)
    return sorted(i for i,r in recipes.items() if i not in seen and r.get('food_valid')
                  and instant(r['published']) <= t)


def evaluate_queries(model, queries, recipes, content_mode=False):
    """Queries contain declared labels/universe/context; no negatives manufactured."""
    groups, union, universe = defaultdict(list), set(), set()
    violations = returned = bad_slates = 0
    for q in queries:
        pool = candidates_at(recipes, q['time'], set(q.get('seen', [])))
        if content_mode and q.get('mode') != 'snapshot_limited':
            raise ValueError('content experiment must be labelled snapshot_limited')
        pool = [i for i in pool if eligible(recipes[i], q.get('constraints', {}))]
        ranked = sorted(pool, key=lambda i: (-model.score(q['user'], i), i))[:10]
        metric = ranking_metrics(ranked, q['positives'], pool)
        cohorts = list(dict.fromkeys(['all', q['cohort']]))
        for c in cohorts:
            groups[c].append((q['user'],metric))
        indian_pool = [i for i in pool if recipes[i].get('indian')]
        indian_positive = set(q['positives']) & set(indian_pool)
        if indian_positive:
            # Report Indian hits in the original overall slate, not a reranked cuisine-only slate.
            groups['indian'].append((q['user'],ranking_metrics(ranked, indian_positive, pool)))
        nbad = sum(not eligible(recipes[i], q.get('constraints', {})) for i in ranked)
        violations += nbad; returned += len(ranked); bad_slates += bool(nbad)
        union.update(ranked); universe.update(pool)
    summary = {}
    for c, rows in groups.items():
        valid = [(u,r) for u,r in rows if r['ndcg'] is not None]
        users = defaultdict(list)
        for u,r in valid: users[u].append(r)
        scores = {u:{'ndcg':sum(r['ndcg'] for r in rs)/len(rs),
                     'recall':sum(r['recall'] for r in rs)/len(rs),
                     'hit':int(any(r['hit'] for r in rs))} for u,rs in users.items()}
        summary[c] = {'queries':len(rows), 'evaluable':len(valid),'users':len(scores),
                      'user_scores':scores,
                      **{k:sum(r[k] for r in scores.values())/len(scores) if scores else None for k in ['ndcg','recall','hit']}}
    return {'cohorts':summary, 'catalogue_coverage':len(union)/len(universe) if universe else None,
            'eligible_catalogue':len(universe), 'recommended_catalogue':len(union),
            'constraint_violations':violations, 'returned':returned, 'violating_slates':bad_slates,
            'violation_rate':violations/returned if returned else None}


def audit_slates(slates, recipes):
    """Independent scorer audit can detect a ranker bypassing eligibility."""
    total = violations = bad_slates = 0
    for slate, constraints in slates:
        bad = sum(i not in recipes or not eligible(recipes[i],constraints) for i in slate)
        violations += bad; total += len(slate); bad_slates += bool(bad)
    return {'returned':total, 'violations':violations, 'violating_slates':bad_slates,
            'rate':violations/total if total else None}


def paired_bootstrap(left, right, *, seed=23, samples=1000):
    """Paired user scores, not individual events. No tuning or cohort resampling."""
    import random
    if set(left) != set(right) or samples < 1:
        raise ValueError('same evaluable users and positive sample count required')
    deltas = [left[u]-right[u] for u in sorted(left)]
    if not deltas:
        return {'users':0,'mean':None,'lower':None,'upper':None}
    rng=random.Random(seed)
    draws=sorted(sum(rng.choices(deltas,k=len(deltas)))/len(deltas) for _ in range(samples))
    return {'users':len(deltas),'mean':sum(deltas)/len(deltas),
            'lower':draws[int((samples-1)*.025)],'upper':draws[int((samples-1)*.975)],'seed':seed}
