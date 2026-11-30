"""Frozen-train offline runner. Default real-source calls fail closed."""
from collections import defaultdict
import json
from pathlib import Path
import sqlite3

from .core import (authorize, Popularity, RatingBias, ContentPreference, Hybrid,
                   rating_metrics, evaluate_queries, paired_bootstrap)
from .prepare import digest


def run(bundle: Path, *, approval=None, mode='strict', partition='validation'):
    meta=json.loads((bundle/'manifest.json').read_text())
    authorize(meta,approval)  # before reading labels or fitting anything
    if meta.get('origin')=='external' and mode not in (approval or {}).get('approved_modes',[]):
        raise ValueError('experiment mode not covered by protocol approval')
    if mode not in ('strict','snapshot_limited') or partition not in ('validation','test'):
        raise ValueError('unknown experiment mode/partition')
    if partition == 'test' and not (approval or {}).get('locked_test_access_approved'):
        raise ValueError('locked test access requires protocol approval')
    for name, checksum in meta['artifacts'].items():
        if digest(bundle/name) != checksum:
            raise ValueError('prepared artifact drift')
    suffix='-snapshot' if mode=='snapshot_limited' else ''
    train=[json.loads(l) for l in (bundle/('train'+suffix+'.jsonl')).read_text().splitlines()]
    held=[json.loads(l) for l in (bundle/(partition+suffix+'.jsonl')).read_text().splitlines()]
    seen=defaultdict(set)
    for r in train: seen[r['user']].add(r['item'])
    db=sqlite3.connect(f'file:{(bundle/"prepared.sqlite").resolve().as_posix()}?mode=ro',uri=True)
    recipes={i:dict(published=p,indian=bool(ind),food_valid=True) for i,p,ind,ok in db.execute('SELECT * FROM recipes')
             if mode=='strict' or ok}
    db.close()
    queries=[dict(user=r['user'],time=r['time'],seen=seen[r['user']],
                  positives=[r['item']] if r['rating']>=4 else [],cohort=r['cohort'],mode=mode) for r in held]
    methods={'popularity':Popularity().fit(train,meta=meta,approval=approval),
             'rating_bias':RatingBias().fit(train,meta=meta,approval=approval)}
    if mode=='snapshot_limited':
        content={r['item']:r for r in map(json.loads,(bundle/'snapshot_content.jsonl').read_text().splitlines())}
        methods['content']=ContentPreference().fit(train,content=content,mode=mode,meta=meta,approval=approval)
        methods['hybrid']=Hybrid(methods['rating_bias'],methods['content'])
    output={'mode':mode,'partition':partition,'source_sha256':meta['source_sha256'],
            'candidate_protocol':'full published catalogue at event time, train-seen items excluded',
            'history_protocol':'frozen training only; no held-out profile updates',
            'nutrition_compliance':'unmeasurable on Food.com users; no targets/impressions',
            'indian_cohort_caveat':'final snapshot tag, not historically verified', 'methods':{}}
    for name, model in methods.items():
        result=evaluate_queries(model,queries,recipes,content_mode=mode=='snapshot_limited')
        if name=='rating_bias':
            result['rating']=rating_metrics([r['rating'] for r in held],[model.score(r['user'],r['item']) for r in held])
        # Food-valid-only strict candidate checks are not nutrition safety evidence.
        result['nutrition_violation_rate']=None
        output['methods'][name]=result
    output['paired_user_comparisons']={}
    reference=output['methods']['popularity']['cohorts'].get('all',{}).get('user_scores',{})
    for name,result in output['methods'].items():
        scores=result['cohorts'].get('all',{}).get('user_scores',{})
        output['paired_user_comparisons'][name]=paired_bootstrap(
            {u:s['hit'] for u,s in scores.items()}, {u:s['hit'] for u,s in reference.items()})
    return output


if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle',type=Path,required=True)
    parser.add_argument('--approval',type=Path)
    parser.add_argument('--mode',choices=['strict','snapshot_limited'],default='strict')
    parser.add_argument('--partition',choices=['validation','test'],default='validation')
    args=parser.parse_args()
    approval=json.loads(args.approval.read_text()) if args.approval else None
    print(json.dumps(run(args.bundle,approval=approval,mode=args.mode,partition=args.partition),indent=2))
