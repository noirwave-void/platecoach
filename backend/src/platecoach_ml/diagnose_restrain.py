"""Post-fit diagnostics on train/validation only. No refits or test metrics."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import statistics

from .core import content_tokens
from .prepare import digest
from .train_restrain import read_validation_only,content_for,predict
from .alternatives import calibration_queries


def vector(saved,features):
    row={'name_tokens':features.get('name_tokens',[])}
    if saved['mode']=='name_category':row['category']=features.get('category')
    ts=sorted(content_tokens(row)&set(saved['vocabulary']))
    return {t:1/math.sqrt(len(ts)) for t in ts} if ts else {}


def run(bundle,experiment):
    project=Path(__file__).resolve().parents[3]
    if not experiment.resolve().is_relative_to(project/'data'):raise ValueError('local ignored experiment required')
    rows,skipped=read_validation_only(bundle/'restrain_interactions.jsonl')
    train=[r for r in rows if r['partition']=='train']
    features=json.loads((bundle/'restrain_features.json').read_text())
    qs,_=calibration_queries(rows,'validation_user')
    report={'test_evaluated':False,'model_refits':0,'models':{}}
    for mode in ['name_only','name_category']:
        file=experiment/(mode+'.model.json');before=digest(file);saved=json.loads(file.read_text())
        gradient={t:saved['regularization']*w for t,w in saved['weights'].items()}
        objective=0.
        for r in train:
            x=vector(saved,features[r['item']]);raw=saved['mean']+sum(saved['weights'][t]*v for t,v in x.items())
            error=raw-r['rating'];objective+=.5*error*error/len(train)
            for t,v in x.items():gradient[t]+=error*v/len(train)
        objective+=.5*saved['regularization']*sum(w*w for w in saved['weights'].values())
        all_unknown=[];partly_unknown=[]
        train_vocabulary=set(saved['vocabulary'])
        for r in rows:
            if r['partition']!='train':
                original=content_tokens(content_for({r['item']:features[r['item']]},mode)[r['item']])
                if not original&train_vocabulary:all_unknown.append(r['event'])
                if original-train_vocabulary:partly_unknown.append(r['event'])
        effective=total=0
        for q in qs:
            support=[vector(saved,features[r['item']]) for r in q['support']]
            for r in q['queries']:
                x=vector(saved,features[r['item']]);total+=1
                effective+=any(sum(v*s.get(t,0) for t,v in x.items())>0 for s in support)
        report['models'][mode]={'vocabulary':len(saved['vocabulary']),
            'nonzero_weights':sum(abs(w)>1e-12 for w in saved['weights'].values()),
            'l2_objective_train':objective,'gradient_l2_after_fixed_100_steps':math.sqrt(sum(v*v for v in gradient.values())),
            'validation_rows_all_features_unknown':len(all_unknown),
            'validation_rows_some_features_unknown':len(partly_unknown),
            'calibration_queries_with_nonzero_support_similarity':effective,'calibration_queries':total,
            'model_file_sha256_unchanged':before==digest(file)}
    (experiment/'post_fit_diagnostics.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bundle',type=Path,default=Path('data/ml06/qualification-v4'))
    p.add_argument('--experiment',type=Path,required=True)
    a=p.parse_args();run(a.bundle,a.experiment)
