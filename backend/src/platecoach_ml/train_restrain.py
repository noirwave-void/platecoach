"""ML-07: local Restrain training/validation only. Final test labels are skipped."""
from collections import defaultdict,Counter
import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import platform
import random
import re
import statistics
import time

from .alternatives import calibration_queries,identity,tokens,group_split
from .content_regression import ContentRidge,MeanPreference
from .core import RatingBias,content_tokens,policy_hash
from .prepare import digest

ALLOWED={'train','validation_food','validation_user','validation_both'}
PARTITION=re.compile(r'"partition"\s*:\s*"([^"]+)"')


def read_validation_only(path):
    rows=[];skipped=0
    with path.open(encoding='utf-8') as f:
        for line in f:
            match=PARTITION.search(line)
            if not match:raise ValueError('missing partition')
            if match.group(1) not in ALLOWED:
                skipped+=1;continue  # no JSON decoding/access of final-test labels
            row=json.loads(line)
            if set(row)!={'user','item','event','rating','time','partition'}:
                raise ValueError('unexpected feature in interaction')
            rows.append(row)
    return rows,skipped


def content_for(features,mode):
    return {i:{'name_tokens':v['name_tokens'],**({'category':v['category']} if mode=='name_category' else {})}
            for i,v in features.items()}


def artifact(model,kind,mode=None):
    if kind=='content':
        return {'kind':kind,'mode':mode,'mean':model.mean,'low':model.low,'high':model.high,
                'vocabulary':sorted(model.vocabulary),'weights':model.weights,
                'regularization':model.reg,'steps':model.steps,'learning_rate':model.rate}
    if kind=='bias':
        return {'kind':kind,'mean':model.mean,'low':model.lower,'high':model.upper,
                'user_bias':dict(model.users),'item_bias':dict(model.items),'regularization':model.reg,'iterations':model.iterations}
    return {'kind':'mean','mean':model.mean,'by_category':model.by_category,
            'shrinkage':model.shrinkage,'categories':model.categories,'low':0,'high':100}


def predict(saved,features,user=None,item=None):
    if saved['kind']=='content':
        row={'name_tokens':features.get('name_tokens',[])}
        if saved['mode']=='name_category':row['category']=features.get('category')
        values=sorted(content_tokens(row)&set(saved['vocabulary']))
        value=saved['mean']+sum(saved['weights'][t]/math.sqrt(len(values)) for t in values) if values else saved['mean']
    elif saved['kind']=='bias':
        value=saved['mean']+saved['user_bias'].get(user,0)+saved['item_bias'].get(item,0)
    else:
        total,n=saved['categories'].get(features.get('category'),(0,0))
        value=(total+saved['shrinkage']*saved['mean'])/(n+saved['shrinkage']) if saved['by_category'] else saved['mean']
    return min(saved['high'],max(saved['low'],value))


def errors(rows,predictions):
    if len(rows)!=len(predictions):raise ValueError('prediction length mismatch')
    return [{**r,'prediction':p,'absolute_error':abs(r['rating']-p),'squared_error':(r['rating']-p)**2}
            for r,p in zip(rows,predictions,strict=True)]


def grouped(records,field):
    result=defaultdict(list)
    for r in records:result[r[field]].append(r)
    return result


def per_user(records):
    return {u:{'mae':statistics.mean(r['absolute_error'] for r in rs),
               'rmse':math.sqrt(statistics.mean(r['squared_error'] for r in rs))}
            for u,rs in grouped(records,'user').items()}


def metrics(records):
    if not records:return {'rows':0,'users':0,'mae':None,'rmse':None}
    users=per_user(records)
    return {'rows':len(records),'users':len(users),'foods':len({r['item'] for r in records}),
            'mae':statistics.mean(v['mae'] for v in users.values()),
            'rmse':statistics.mean(v['rmse'] for v in users.values()),
            'micro_mae':statistics.mean(r['absolute_error'] for r in records),
            'micro_rmse':math.sqrt(statistics.mean(r['squared_error'] for r in records)),
            'food_macro_mae':statistics.mean(statistics.mean(r['absolute_error'] for r in rs) for rs in grouped(records,'item').values())}


def interval(values,clusters=None,*,seed=23,samples=10000):
    """Cluster-resampled mean of unit scores, preserving participant weights."""
    if not values:return {'units':0,'clusters':0,'lower':None,'upper':None}
    sums=defaultdict(lambda:[0.,0])
    for unit,value in sorted(values.items()):
        cluster=clusters[unit] if clusters is not None else unit
        sums[cluster][0]+=value;sums[cluster][1]+=1
    blocks=[sums[k] for k in sorted(sums)]
    rng=random.Random(seed);draws=[]
    for _ in range(samples):
        selected=rng.choices(blocks,k=len(blocks))
        draws.append(sum(v[0] for v in selected)/sum(v[1] for v in selected))
    draws.sort()
    return {'units':len(values),'clusters':len(blocks),'mean':statistics.mean(values.values()),
            'lower':draws[int((samples-1)*.025)],'upper':draws[int((samples-1)*.975)],
            'seed':seed,'samples':samples}


def uncertainty(records,user_blocks,samples):
    units=per_user(records)
    return {metric:{'participant':interval({u:v[metric] for u,v in units.items()},samples=samples),
                    'exposure_block':interval({u:v[metric] for u,v in units.items()},user_blocks,samples=samples)}
            for metric in ['mae','rmse']}


def comparison(base,model,user_blocks,item_groups,samples):
    if {r['event'] for r in base}!={r['event'] for r in model}:raise ValueError('unpaired query sets')
    a,b=per_user(base),per_user(model)
    deltas={u:a[u]['mae']-b[u]['mae'] for u in a}
    food_a=grouped(base,'item');food_b=grouped(model,'item')
    food_deltas={i:statistics.mean(r['absolute_error'] for r in food_a[i])-statistics.mean(r['absolute_error'] for r in food_b[i]) for i in food_a}
    per_group=defaultdict(list)
    for item,value in food_deltas.items():per_group[item_groups[item]].append(value)
    blocks=defaultdict(list)
    for u,v in deltas.items():blocks[user_blocks[u]].append(v)
    # Leave-one-exposure-block-out sensitivity of the same participant-macro effect.
    omitted=[]
    for block in blocks:
        remain=[v for u,v in deltas.items() if user_blocks[u]!=block]
        if remain:omitted.append(statistics.mean(remain))
    return {'mae_gain':statistics.mean(deltas.values()) if deltas else None,
            'participant':interval(deltas,samples=samples),
            'exposure_block':interval(deltas,user_blocks,samples=samples),
            'food_group_macro':interval({g:statistics.mean(v) for g,v in per_group.items()},samples=samples),
            'leave_one_block_out_gain_range':[min(omitted),max(omitted)] if omitted else None}


def validate_layout(rows,features):
    train=[r for r in rows if r['partition']=='train'];users={r['user'] for r in train};items={r['item'] for r in train}
    if len({r['event'] for r in rows})!=len(rows):raise ValueError('duplicate event')
    if len({(r['user'],r['item']) for r in rows})!=len(rows):raise ValueError('repeated pair')
    for r in rows:
        group='restrain:'+' '.join(tokens(features[r['item']]['name']))
        if group_split(r,group)!=r['partition']:raise ValueError('split assignment drift')
        if r['partition'] in ('validation_user','validation_both') and r['user'] in users:raise ValueError('user leakage')
        if r['partition'] in ('validation_food','validation_both') and r['item'] in items:raise ValueError('item leakage')
    return train


def run(bundle,output,authorization,protocol_path,samples=10000):
    started=time.perf_counter();project=Path(__file__).resolve().parents[3]
    if output.exists() or not output.resolve().is_relative_to(project/'data'):
        raise ValueError('use NEW ignored data/ output directory')
    approval=json.loads(authorization.read_text());protocol=json.loads(protocol_path.read_text())
    if digest(protocol_path)!=approval['protocol_sha256'] or approval.get('locked_test_access_approved') is not False:
        raise ValueError('protocol changed or authorization exceeds validation scope')
    if set(approval.get('allowed_partitions',[]))!=ALLOWED:raise ValueError('validation-only scope required')
    meta=json.loads((bundle/'restrain_manifest.json').read_text())
    if meta['source']!='restrain' or meta['source_sha256']!=protocol['source_sha256'] or policy_hash(meta)!=approval['policy_sha256']:
        raise ValueError('unapproved source or policy')
    raw=project/'data/raw/ml/ml06';proof=json.loads((bundle/'qualification.json').read_text())
    if digest(raw/'restrain_primary.csv')!=protocol['source_sha256'] or digest(raw/'restrain_catalogue.csv')!=protocol['catalogue_sha256']:
        raise ValueError('raw source checksum mismatch')
    evidence={r['file']:r['sha256'] for r in proof['integrity']}
    for name in ['restrain_primary.csv','restrain_catalogue.csv','restrain_license.json','restrain_survey.qsf','restrain_stim_order.csv']:
        if name not in evidence or digest(raw/name)!=evidence[name]:
            raise ValueError('approved source/rights/exposure evidence drift: '+name)
    for name in ['restrain_interactions.jsonl','restrain_features.json','restrain_manifest.json']:
        if digest(bundle/name)!=proof['artifacts'][name]:raise ValueError('prepared artifact drift')
    license_record=json.loads((raw/'restrain_license.json').read_bytes())['data']['attributes']
    if '4.0' not in license_record['name'] or 'Attribution' not in license_record['name']:raise ValueError('licence evidence mismatch')
    key=(project/'data/qualification/foodcom-v1/run-01/pseudonym.key').read_bytes()
    if hashlib.sha256(key).hexdigest()!=protocol['split']['identity_key_fingerprint']:raise ValueError('identity scope drift')
    features=json.loads((bundle/'restrain_features.json').read_text())
    rows,skipped=read_validation_only(bundle/'restrain_interactions.jsonl')
    train=validate_layout(rows,features)
    item_groups={i:' '.join(tokens(f['name'])) for i,f in features.items()}
    item_blocks={}
    with (raw/'restrain_stim_order.csv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):item_blocks[identity(key,'restrain','item',row['FoodID'])]=row['BlockID number']
    user_blocks={}
    for r in rows:
        block=item_blocks[r['item']]
        if r['user'] in user_blocks and user_blocks[r['user']]!=block:raise ValueError('participant crosses exposure blocks')
        user_blocks[r['user']]=block
    if len(set(item_blocks.values()))!=52:raise ValueError('unexpected exposure design')
    output.mkdir(parents=True)
    frozen={'authorization':approval,'protocol_sha256':digest(protocol_path),
            'bootstrap':{'samples':samples,'seed':23,'units':['participant','exposure_block','canonical_food_group']},
            'inputs':{name:digest(bundle/name) for name in ['restrain_interactions.jsonl','restrain_features.json','restrain_manifest.json']},
            'raw_checksums':{name:digest(raw/name) for name in ['restrain_primary.csv','restrain_catalogue.csv','restrain_license.json','restrain_survey.qsf','restrain_stim_order.csv']},
            'code_sha256':{name:digest(Path(__file__).with_name(name)) for name in ['train_restrain.py','core.py','content_regression.py','alternatives.py']},
            'Python':platform.python_version(),'dependencies':{n:importlib.metadata.version(n) for n in ['pytest','requests']},
            'excluded_test_or_cross_rows_not_decoded':skipped,'selected_partition_counts':dict(Counter(r['partition'] for r in rows)),
            'train_rows':len(train),'attribution':approval['attribution'],'final_test_evaluation':False}
    # This record exists before the first real fit.
    (output/'pre_fit_manifest.json').write_text(json.dumps(frozen,indent=2),encoding='utf-8')
    parts={p:[r for r in rows if r['partition']==p] for p in sorted(ALLOWED)}
    models={};artifacts={};timings={};predictions={};grid=[]
    def save(name,model,kind,mode=None):
        models[name]=model;artifacts[name]=artifact(model,kind,mode)
        (output/(name+'.model.json')).write_text(json.dumps(artifacts[name],sort_keys=True,indent=2),encoding='utf-8')
        predictions[name]={p:errors(rs,[model.score(r['user'],r['item']) for r in rs]) for p,rs in parts.items()}
    for name,model,kind in [('global_mean',MeanPreference(),'mean'),('category_mean',MeanPreference(True),'mean'),('rating_bias',RatingBias(10,10),'bias')]:
        t=time.perf_counter();model.fit(train,content=features,meta=meta,approval=approval) if kind=='mean' else model.fit(train,meta=meta,approval=approval)
        timings[name]=time.perf_counter()-t;save(name,model,kind)
        print('fitted',name,'validation_food_MAE',metrics(predictions[name]['validation_food'])['mae'],flush=True)
    for mode in ['name_only','name_category']:
        content=content_for(features,mode);trials=[]
        for reg in protocol['tuning']['ridge_lambda']:
            t=time.perf_counter();model=ContentRidge(reg,100,.5).fit(train,content=content,meta=meta,approval=approval)
            elapsed=time.perf_counter()-t
            validation=errors(parts['validation_food'],[model.score(r['user'],r['item']) for r in parts['validation_food']])
            score=metrics(validation)['mae'];grid.append({'mode':mode,'regularization':reg,'fit_seconds':elapsed,
                'train':metrics(errors(train,[model.score(r['user'],r['item']) for r in train])),
                'validation_food':metrics(validation),'weight_l2':math.sqrt(sum(w*w for w in model.weights.values()))})
            (output/(mode+f'-lambda-{reg}.model.json')).write_text(json.dumps(artifact(model,'content',mode),sort_keys=True,indent=2),encoding='utf-8')
            trials.append((score,reg,model,elapsed));print('fitted',mode,reg,'validation_food_MAE',score,flush=True)
        score,reg,model,elapsed=min(trials,key=lambda x:(x[0],x[1]));timings[mode]=sum(x[3] for x in trials)
        save(mode,model,'content',mode)
    result={'scope':'local experimental validation only','scale':[0,100],'test_evaluated':False,'training_grid':grid,
            'model_fit_seconds':timings,'methods':{},'feedback':{},'diagnostics':{}}
    baseline=min(['global_mean','category_mean','rating_bias'],key=lambda n:metrics(predictions[n]['validation_food'])['mae'])
    stat_baseline=min(['global_mean','category_mean'],key=lambda n:metrics(predictions[n]['validation_food'])['mae'])
    result['strongest_validation_food_baseline']=baseline;result['strongest_statistical_baseline']=stat_baseline
    result['baseline_by_cohort']={p:min(['global_mean','category_mean','rating_bias'],key=lambda n:metrics(predictions[n][p])['mae']) for p in ['validation_food','validation_user','validation_both']}
    result['statistical_baseline_by_cohort']={p:min(['global_mean','category_mean'],key=lambda n:metrics(predictions[n][p])['mae']) for p in ['validation_food','validation_user','validation_both']}
    for name in models:
        result['methods'][name]={p:metrics(rs) for p,rs in predictions[name].items()}
        for p in ['validation_food','validation_user','validation_both']:
            rs=predictions[name][p]
            result['methods'][name][p]['confidence_intervals']=uncertainty(rs,user_blocks,samples)
            result['methods'][name][p]['gain_vs_baseline']=comparison(predictions[result['baseline_by_cohort'][p]][p],rs,user_blocks,item_groups,samples)
            result['methods'][name][p]['gain_vs_statistical_baseline']=comparison(predictions[result['statistical_baseline_by_cohort'][p]][p],rs,user_blocks,item_groups,samples)
        print('uncertainty complete',name,flush=True)
    for name in ['name_only','name_category']:
        model=models[name]
        for p in ['validation_food','validation_user','validation_both']:
            rs=parts[p];unique={r['item'] for r in rs}
            known=[len(model.vector(i)) for i in unique]
            total=sum(len(content_tokens(model.content.get(i,{}))) for i in unique)
            result['diagnostics'][name+'_'+p]={'items':len(unique),'items_with_known_features':sum(n>0 for n in known),
                'items_without_known_features':sum(n==0 for n in known),'known_token_fraction':sum(known)/total if total else None,
                'category_errors':{cat:metrics(group) for cat,group in grouped([{**r,'category':features[r['item']]['category']} for r in predictions[name][p]],'category').items()},
                'block_errors':{b:metrics(group) for b,group in grouped([{**r,'block':user_blocks[r['user']]} for r in predictions[name][p]],'block').items()}}
        unknown=predict(artifacts[name],{'name_tokens':['zzzzneverobserved'],'category':'unknown'})
        result['diagnostics'][name+'_unsupported_input']={'empty_or_unknown_prediction':unknown,'training_mean':model.mean,'fallback':'training mean; no nutrient/eligibility inference'}
    calibrated,excluded=calibration_queries(rows,'validation_user')
    feedback_records={}
    for name in ['name_only','name_category']:
        model=models[name];before=json.dumps(artifact(model,'content',artifacts[name]['mode']),sort_keys=True)
        trials=[]
        for shrink in protocol['tuning']['feedback_shrinkage']:
            records=[]
            for q in calibrated:
                records.extend(errors(q['queries'],[model.score_with_feedback(r['item'],q['support'],shrink) for r in q['queries']]))
            trials.append((metrics(records)['mae'],shrink,records))
        _,shrink,records=min(trials,key=lambda v:(v[0],v[1]))
        query_rows=[r for q in calibrated for r in q['queries']]
        no_support=errors(query_rows,[model.score(r['user'],r['item']) for r in query_rows])
        entry={'support_count':3,'eligible_users':len(calibrated),'excluded_users':excluded,'chosen_shrinkage':shrink,
               'tuning':[{'shrinkage':sh,'metrics':metrics(rs)} for _,sh,rs in trials],
               'no_support_same_queries':metrics(no_support),'calibrated':metrics(records),
               'confidence_intervals':uncertainty(records,user_blocks,samples),
               'gain_vs_no_support':comparison(no_support,records,user_blocks,item_groups,samples),'sensitivity':{}}
        for count in [1,2,3]:
            reduced=[]
            for q in calibrated:reduced.extend(errors(q['queries'],[model.score_with_feedback(r['item'],q['support'][:count],shrink) for r in q['queries']]))
            entry['sensitivity'][str(count)]=metrics(reduced)
        result['feedback'][name]=entry
        feedback_records[name]=records
        assert before==json.dumps(artifact(model,'content',artifacts[name]['mode']),sort_keys=True)
    # A fair non-ML comparator uses the same three support ratings and query rows.
    feedback_mean=[]
    for q in calibrated:
        feedback_mean.extend(errors(q['queries'],[statistics.mean(r['rating'] for r in q['support'])]*len(q['queries'])))
    result['feedback']['support_mean_baseline']=metrics(feedback_mean)
    for name,records in feedback_records.items():
        result['feedback'][name]['gain_vs_support_mean']=comparison(feedback_mean,records,user_blocks,item_groups,samples)
    selected=min(['name_only','name_category'],key=lambda n:result['methods'][n]['validation_food']['mae'])
    result['selected_content_model']=selected
    result['diagnostics']['interpretation']='Validation-selected models and intervals are exploratory; no final-test acceptance or production transfer claim.'
    result['total_seconds']=time.perf_counter()-started
    for name,saved in artifacts.items():
        for r in parts['validation_food'][:10]:
            if abs(predict(saved,features[r['item']],r['user'],r['item'])-models[name].score(r['user'],r['item']))>1e-9:
                raise AssertionError('serialized prediction round-trip failed')
    (output/'validation_results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (output/'calibration_predictions.jsonl').open('w',encoding='utf-8') as f:
        for name,records in feedback_records.items():
            for r in records:f.write(json.dumps({'model':name,**r})+'\n')
    with (output/'validation_predictions.jsonl').open('w',encoding='utf-8') as f:
        for name,by_part in predictions.items():
            for part,rs in by_part.items():
                if part=='train':continue
                for r in rs:f.write(json.dumps({'model':name,**r})+'\n')
    final={'pre_fit_manifest_sha256':digest(output/'pre_fit_manifest.json'),'protocol_sha256':digest(protocol_path),
           'artifacts':{p.name:digest(p) for p in output.iterdir() if p.is_file()},'test_evaluated':False,
           'scope':'local only; not for public distribution or production','seconds':result['total_seconds']}
    (output/'run_manifest.json').write_text(json.dumps(final,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(output),'seconds':result['total_seconds'],'baseline':baseline,'selected':selected,
                     'validation_food':{n:r['validation_food']['mae'] for n,r in result['methods'].items()}},indent=2),flush=True)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bundle',type=Path,default=Path('data/ml06/qualification-v4'))
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--authorization',type=Path,default=Path('docs/03-engineering-feasibility/ML07_TRAINING_AUTHORIZATION.json'))
    p.add_argument('--protocol',type=Path,default=Path('docs/03-engineering-feasibility/ML06_RESTRAIN_PROTOCOL.json'))
    a=p.parse_args();run(a.bundle,a.output,a.authorization,a.protocol)
