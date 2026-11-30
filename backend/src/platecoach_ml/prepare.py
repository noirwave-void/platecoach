"""Reproducible Food.com preparation from the prior audit's local outputs.

No source fitting or EDA repeated. Keys are stable within the checksum-pinned
audit and its retained HMAC key; pseudonymized, not guaranteed anonymous.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import hmac
import json
from pathlib import Path
import sqlite3
import sys

from .core import instant

NONFOOD = {'bath/beauty', 'household cleaner', 'homeopathy/remedies'}
DEFAULT_POLICY = {'validation': '2011-10-16T08:57:32+00:00',
                  'test': '2014-02-02T19:11:54+00:00',
                  'max_kcal':10000, 'max_macro_g':2000,
                  'status':'proposed_engineering_quarantine_not_clinical',
                  'repeat_policy':'first_observable_user_recipe',
                  'sparsity_policy':'retain_all_no_future_kcore'}


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def recipe_quality(r, policy):
    reasons = []
    if str(r.get('category','')).casefold() in NONFOOD:
        reasons.append('nonfood_category')
    values = r.get('nutrients_reported', {})
    keys = ['Calories','ProteinContent','CarbohydrateContent','FatContent']
    import math
    if any(not isinstance(values.get(k),(int,float)) or not math.isfinite(values[k]) or values[k] < 0 for k in keys):
        reasons.append('missing_invalid_macros')
    else:
        if values['Calories'] > policy['max_kcal'] or any(values[k] > policy['max_macro_g'] for k in keys[1:]):
            reasons.append('extreme_reported_serving')
        if values['Calories'] == 0:
            reasons.append('zero_energy_unreliable')
    try:
        instant(r['published'])
    except (ValueError,TypeError,KeyError):
        reasons.append('invalid_publication')
    attrs = []
    if not r.get('ingredients'):
        attrs.append('unknown_ingredients')
    quantities = r.get('ingredient_quantities', [])
    if len(quantities) != len(r.get('ingredients', [])) or not quantities or not all(quantities):
        attrs.append('unreliable_quantities')
    if not r.get('reported_servings') or r['reported_servings'] <= 0:
        attrs.append('missing_serving_count')
    return reasons, attrs


def split_time(value, policy):
    t, v, test = instant(value), instant(policy['validation']), instant(policy['test'])
    if v >= test:
        raise ValueError('validation must precede test')
    return 'train' if t < v else 'validation' if t < test else 'test'


def prepare(audit, output, policy=None):
    if sys.version_info[:2] != (3,11):
        raise RuntimeError('Python 3.11 required')
    policy = {**DEFAULT_POLICY, **(policy or {})}
    split_time(policy['validation'],policy)
    project = Path(__file__).resolve().parents[3]
    if not output.resolve().is_relative_to(project/'data') or output.exists():
        raise ValueError('use a NEW directory under ignored data/')
    stats = json.loads((audit/'statistics.json').read_text())
    identity_secret = (audit/'pseudonym.key').read_bytes()
    if len(identity_secret) != 32:
        raise ValueError('retained 32-byte audit identity key required')
    def recipe_id(value):
        return 'recipe:'+hmac.new(identity_secret,('ml05:'+value).encode(),hashlib.sha256).hexdigest()
    # Protect the prior audit boundary; never silently prepare changed source rows.
    for name in ['audit.sqlite','recipe_features.jsonl.gz']:
        if digest(audit/name) != stats['generated_artifacts'][name]['sha256']:
            raise ValueError('audit artifact hash mismatch: '+name)
    output.mkdir(parents=True)
    db = sqlite3.connect(output/'prepared.sqlite')
    db.execute('PRAGMA cache_size=-131072')
    db.executescript('''CREATE TABLE recipes(item TEXT PRIMARY KEY,published TEXT,indian INTEGER,accepted INTEGER);
      CREATE TABLE events(event TEXT,item TEXT,user TEXT,rating REAL,time TEXT,submitted TEXT,reason TEXT);
      CREATE TABLE accepted(event TEXT PRIMARY KEY,item TEXT,user TEXT,rating REAL,time TEXT,partition TEXT,cohort TEXT,indian INTEGER,snapshot_eligible INTEGER);
      CREATE TABLE quarantine(kind TEXT,key TEXT,reason TEXT);''')
    counts, attrs = Counter(), Counter()
    recipe_map, batch = {}, []
    with gzip.open(audit/'recipe_features.jsonl.gz','rt',encoding='utf-8') as source, \
            (output/'snapshot_content.jsonl').open('w',encoding='utf-8') as content:
        for line in source:
            r = json.loads(line)
            reasons, flags = recipe_quality(r,policy)
            # Retain the existing source-namespaced recipe key; never use USDA IDs.
            item = recipe_id(r['recipe_id']); indian = str(r.get('category','')).casefold() == 'indian' or any(str(k).casefold()=='indian' for k in r.get('keywords',[]))
            recipe_map[item] = (r.get('published'),indian,not reasons,'invalid_publication' not in reasons)
            batch.append((item,r['published'],indian,not reasons))
            counts['recipes_total'] += 1; counts['recipes_accepted'] += not reasons
            attrs.update(flags)
            for reason in reasons:
                counts['recipe_'+reason] += 1
                db.execute('INSERT INTO quarantine VALUES (?,?,?)',('recipe',item,reason))
            if not reasons:
                content.write(json.dumps({'item':item,'published':r['published'],'indian':indian,
                    'ingredients':r.get('ingredients',[]), 'category':r.get('category'),
                    'attribute_flags':flags,'basis_verified':False,'mode':'snapshot_limited'})+'\n')
            if len(batch)>=5000:
                db.executemany('INSERT INTO recipes VALUES (?,?,?,?)',batch);batch.clear()
    db.executemany('INSERT INTO recipes VALUES (?,?,?,?)',batch)
    source = sqlite3.connect(f'file:{(audit/"audit.sqlite").resolve().as_posix()}?mode=ro',uri=True)
    batch = []
    for key,item,user,rating,submitted,modified,available in source.execute(
            'SELECT review_key,recipe,user_key,rating,submitted,modified,available FROM events'):
        item = recipe_id('foodcom:'+item)
        recipe = recipe_map.get(item)
        reason = None
        if not key or not user: reason = 'missing_identity'
        elif rating not in (1,2,3,4,5): reason = 'unrated_invalid_rating'
        elif not recipe: reason = 'orphan'
        elif not recipe[3]: reason = 'invalid_recipe_publication'
        # Snapshot-derived food/nutrient quality cannot filter the strict cohort.
        elif not submitted or not modified or modified < submitted: reason = 'invalid_edit_timestamp'
        elif submitted < recipe[0]: reason = 'before_publication'
        if reason:
            counts['interaction_'+reason] += 1
        counts['interactions_total'] += 1
        batch.append((key,item,user,rating,available,submitted,reason))
        if len(batch)>=5000:
            db.executemany('INSERT INTO events VALUES (?,?,?,?,?,?,?)',batch);batch.clear()
    db.executemany('INSERT INTO events VALUES (?,?,?,?,?,?,?)',batch);source.close()
    print('source preparation complete; ordering interactions',flush=True)
    # Exact copies collapse; all conflicting versions of one review key quarantine.
    db.executescript('''CREATE INDEX event_id ON events(event);
      CREATE TABLE conflicts AS SELECT event,time FROM events GROUP BY event,time
      HAVING count(DISTINCT json_array(item,user,rating,time,submitted,reason))>1;
      CREATE INDEX conflicting_id ON conflicts(event);''')
    counts['conflicting_event_keys'] = db.execute('SELECT count(*) FROM conflicts').fetchone()[0]
    users, items, pairs, events = Counter(), Counter(), set(), set()
    batch = []
    for key,item,user,rating,time in db.execute('''SELECT event,item,user,rating,time FROM events
        WHERE reason IS NULL AND NOT EXISTS (SELECT 1 FROM conflicts c WHERE c.event=events.event AND c.time=events.time) ORDER BY time,event'''):
        if key in events:
            counts['exact_duplicate_events'] += 1;continue
        events.add(key)
        if (user,item) in pairs:
            counts['repeated_user_recipe'] += 1
            db.execute('INSERT INTO quarantine VALUES (?,?,?)',('interaction',key,'repeat_pair'))
            continue
        pairs.add((user,item))
        partition = split_time(time,policy)
        # Training-only knownness. Held-out history never updates fitted profiles.
        cohort = 'new_user' if not users[user] else ('known_user_known_item' if items[item] else 'known_user_unseen_item')
        if partition == 'train':
            users[user] += 1;items[item] += 1;cohort = 'training'
        batch.append((key,item,user,rating,time,partition,cohort,recipe_map[item][1],recipe_map[item][2]))
        counts['partition_'+partition] += 1;counts['cohort_'+partition+'_'+cohort] += 1
        if len(batch)>=5000:
            db.executemany('INSERT INTO accepted VALUES (?,?,?,?,?,?,?,?,?)',batch);batch.clear()
    db.executemany('INSERT INTO accepted VALUES (?,?,?,?,?,?,?,?,?)',batch)
    for partition in ['train','validation','test']:
        with (output/(partition+'.jsonl')).open('w',encoding='utf-8') as f, (output/(partition+'-snapshot.jsonl')).open('w',encoding='utf-8') as snapshot:
            for key,item,user,rating,time,cohort,indian,ok in db.execute('SELECT event,item,user,rating,time,cohort,indian,snapshot_eligible FROM accepted WHERE partition=? ORDER BY time,event',(partition,)):
                f.write(json.dumps(dict(event=key,item=item,user=user,rating=rating,time=time,cohort=cohort,indian=bool(indian)))+'\n')
                if ok:
                    snapshot.write(json.dumps(dict(event=key,item=item,user=user,rating=rating,time=time,cohort=cohort,indian=bool(indian),mode='snapshot_limited'))+'\n')
                else:
                    counts['snapshot_ineligible_'+partition] += 1
    db.commit();db.close()
    manifest = {'schema':'ml05-v1','origin':'external','source_sha256':stats['archive']['sha256'],
        'input_statistics_sha256':digest(audit/'statistics.json'), 'identity_scope':'retained audit HMAC key; users and recipes pseudonymous not guaranteed anonymous',
        'identity_key_fingerprint':hashlib.sha256(identity_secret).hexdigest(),
        'policy':policy,'rights_status':'unresolved','protocol_status':'unapproved','fit_allowed':False,
        'counts':dict(counts),'attribute_flags':dict(attrs),
        'train_sparsity':{'users':len(users),'items':len(items),'users_under_5':sum(n<5 for n in users.values()),
                          'items_under_5':sum(n<5 for n in items.values())},
        'historical_content':'unavailable; strict files contain interactions only',
        'code_sha256':{p.name:digest(p) for p in [Path(__file__),Path(__file__).with_name('core.py')]},
        'artifacts':{p.name:digest(p) for p in output.iterdir() if p.is_file()}}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps(manifest,indent=2),flush=True)
    return manifest


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--audit',type=Path,default=Path('data/qualification/foodcom-v1/run-01'))
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();prepare(a.audit,a.output)
