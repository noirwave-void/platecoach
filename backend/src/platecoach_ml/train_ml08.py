"""Bounded ML-08 validation revision. No test labels decoded, no automatic next search."""
from collections import defaultdict,Counter
import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import random
import statistics
import time

from .alternatives import identity,calibration_queries,tokens
from .core import policy_hash
from .prepare import digest
from .train_restrain import read_validation_only,validate_layout,predict,errors,metrics,per_user,grouped
from .revised_content import Regression,fit_residual_bias,calibrated


def cluster_ci(values,blocks,samples=10000,seed=23):
    groups=defaultdict(list)
    for user,v in sorted(values.items()):groups[blocks[user]].append(v)
    stats=[(sum(v),len(v)) for _,v in sorted(groups.items())]
    if not stats:return {'mean':None,'lower':None,'upper':None,'clusters':0}
    rng=random.Random(seed);draws=[]
    for _ in range(samples):
        sample=rng.choices(stats,k=len(stats));draws.append(sum(s for s,n in sample)/sum(n for s,n in sample))
    draws.sort();alpha=.05/194
    return {'mean':statistics.mean(values.values()),'lower':draws[int((samples-1)*.025)],'upper':draws[int((samples-1)*.975)],
            'familywise_lower':draws[int((samples-1)*alpha/2)],'familywise_upper':draws[int((samples-1)*(1-alpha/2))],
            'clusters':len(stats),'participants':len(values),'draws':samples,'seed':seed,'familywise_settings':194}


def effect(base,model,blocks):
    if {r['event'] for r in base}!={r['event'] for r in model}:raise ValueError('unmatched predictions')
    a,b=per_user(base),per_user(model)
    return cluster_ci({u:a[u]['mae']-b[u]['mae'] for u in a},blocks)


def panel(rows,n):
    # The five-support panel holds all five items out of ALL query conditions.
    return calibration_queries(rows,'validation_user',n,3)


def run(output,amendment_path,bundle=Path('data/ml06/qualification-v4'),old=Path('data/ml07/restrain-validation-v1')):
    started=time.perf_counter();project=Path(__file__).resolve().parents[3]
    if output.exists() or not output.resolve().is_relative_to(project/'data'):raise ValueError('new ignored output directory required')
    amendment=json.loads(amendment_path.read_text());old_manifest=json.loads((old/'run_manifest.json').read_text())
    if digest(old/'run_manifest.json')!=amendment['original_run_manifest_sha256']:raise ValueError('ML07 drift')
    for n,sha in old_manifest['artifacts'].items():
        if digest(old/n)!=sha:raise ValueError('ML07 artifact drift: '+n)
    original=project/'docs/03-engineering-feasibility/ML06_RESTRAIN_PROTOCOL.json'
    if digest(original)!=amendment['original_protocol_sha256'] or amendment['practical_target']!=2.:raise ValueError('original target/protocol changed')
    raw=project/'data/raw/ml/ml06'
    if digest(raw/'restrain_primary.csv')!=amendment['source_sha256']:raise ValueError('source drift')
    old_pre=json.loads((old/'pre_fit_manifest.json').read_text())
    for name,sha in old_pre['raw_checksums'].items():
        if digest(raw/name)!=sha:raise ValueError('source/rights evidence drift: '+name)
    proof=json.loads((bundle/'qualification.json').read_text())
    for name in ['restrain_interactions.jsonl','restrain_features.json','restrain_manifest.json']:
        if digest(bundle/name)!=proof['artifacts'][name]:raise ValueError('prepared artifact drift')
    meta=json.loads((bundle/'restrain_manifest.json').read_text())
    approval=json.loads((project/'docs/03-engineering-feasibility/ML07_TRAINING_AUTHORIZATION.json').read_text())
    approval.update(protocol_id=amendment['protocol_id'],protocol_sha256=digest(amendment_path),
                    authorization_id='OWNER-ML08-2026-11-29',authorization_reference=amendment['authorization_reference'])
    if meta['source']!='restrain' or approval['source_sha256']!=amendment['source_sha256'] or approval['policy_sha256']!=policy_hash(meta):raise ValueError('source approval mismatch')
    features=json.loads((bundle/'restrain_features.json').read_text())
    rows,skipped=read_validation_only(bundle/'restrain_interactions.jsonl');train=validate_layout(rows,features)
    parts={p:[r for r in rows if r['partition']==p] for p in ['train','validation_food','validation_user','validation_both']}
    key=(project/'data/qualification/foodcom-v1/run-01/pseudonym.key').read_bytes();item_blocks={}
    with (raw/'restrain_stim_order.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):item_blocks[identity(key,'restrain','item',r['FoodID'])]=r['BlockID number']
    user_blocks={}
    for r in rows:
        if r['user'] in user_blocks and user_blocks[r['user']]!=item_blocks[r['item']]:raise ValueError('block design changed')
        user_blocks[r['user']]=item_blocks[r['item']]
    if len(set(item_blocks.values()))!=52:raise ValueError('exposure blocks changed')
    output.mkdir(parents=True)
    pre={'amendment_sha256':digest(amendment_path),'amendment':amendment,'authorization':approval,
         'inputs':{n:digest(bundle/n) for n in ['restrain_interactions.jsonl','restrain_features.json','restrain_manifest.json']},
         'old_run_manifest_sha256':digest(old/'run_manifest.json'),'skipped_test_or_cross_rows_without_decoding':skipped,
         'training_rows':len(train),'validation_counts':{p:len(v) for p,v in parts.items() if p!='train'},
         'Python':platform.python_version(),'new_dependencies':[],
         'code_sha256':{n:digest(Path(__file__).with_name(n)) for n in ['train_ml08.py','revised_content.py','train_restrain.py','core.py','alternatives.py']}}
    (output/'pre_fit_manifest.json').write_text(json.dumps(pre,indent=2),encoding='utf-8')
    baselines={n:json.loads((old/(n+'.model.json')).read_text()) for n in ['global_mean','category_mean','rating_bias']}
    predictions={};scores={};models={};configs={};grid=[];pure_cache={}
    def record(name,fn):
        predictions[name]={p:errors(rs,[fn(r) for r in rs]) for p,rs in parts.items()}
        scores[name]={p:metrics(v) for p,v in predictions[name].items()}
    for name,saved in baselines.items():record(name,lambda r,saved=saved:predict(saved,features[r['item']],r['user'],r['item']))
    def add(name,model):
        models[name]=model
        pure_cache[name]={i:model.predict(features[i]) for i in {r['item'] for r in rows}}
        record(name,lambda r:pure_cache[name][r['item']])
        data=model.export();(output/(name+'.model.json')).write_text(json.dumps(data,sort_keys=True),encoding='utf-8')
        grid.append({'name':name,'mode':model.mode,'kind':model.kind,'lambda':model.lam,'l1_ratio':model.l1_ratio,
                     'convergence':model.info,'metrics':scores[name]})
        print('fitted',name,'converged',model.info['converged'],'MAE',scores[name]['validation_food']['mae'],flush=True)
    for mode in amendment['representations']:
        for lam in amendment['ridge']['lambda']:
            add(mode+f'-ridge-{lam}',Regression(mode,lam).fit(train,features,meta,approval))
    for lam in amendment['elastic_net']['lambda']:
        for ratio in amendment['elastic_net']['l1_ratio']:
            add(f'word_category-elastic-{lam}-{ratio}',Regression('word_category',lam,'elastic',ratio).fit(train,features,meta,approval))
    audit=Regression('word_category',.01).fit(train,features,meta,approval,solver='cg')
    reference=models['word_category-ridge-0.01']
    agreement=max(abs(audit.predict(features[i])-reference.predict(features[i])) for i in {r['item'] for r in rows})
    if not audit.info['converged'] or agreement>1e-5:raise ValueError('solver reference check failed')
    solver_audit={'cholesky':reference.info,'cg':audit.info,'maximum_prediction_difference':agreement}
    valid=[n for n,m in models.items() if m.info['converged']]
    if not valid:raise ValueError('no converged models; bounded search stops')
    retained={}
    for mode in amendment['representations']:
        family=[n for n in valid if models[n].mode==mode and models[n].kind=='ridge']
        if not family:continue
        chosen=min(family,key=lambda n:(scores[n]['validation_food']['mae'],n));retained[mode]=chosen
        model=models[chosen];bias=fit_residual_bias(train,[model.predict(features[r['item']]) for r in train],meta,approval)
        name=chosen+'-bias';configs[name]={'base':chosen,'bias':bias}
        record(name,lambda r,model=model,bias=bias:min(100,max(0,model.predict(features[r['item']])+bias['users'].get(r['user'],0)+bias['items'].get(r['item'],0))))
        (output/(name+'.model.json')).write_text(json.dumps({'content':model.export(),'bias':bias},sort_keys=True),encoding='utf-8')
        grid.append({'name':name,'base':chosen,'kind':'content_bias','convergence':bias,'metrics':scores[name]})
        print('fitted',name,'MAE',scores[name]['validation_food']['mae'],flush=True)
    pure=min(valid,key=lambda n:(scores[n]['validation_food']['mae'],n))
    augmented=min([n for n,v in configs.items() if v['bias']['converged']],key=lambda n:(scores[n]['validation_food']['mae'],n))
    chosen=min([pure,augmented],key=lambda n:(scores[n]['validation_food']['mae'],n))
    def predictor(name):
        if name in baselines:return lambda r:predict(baselines[name],features[r['item']],r['user'],r['item'])
        if name in models:return lambda r:pure_cache[name][r['item']]
        c=configs[name];m=models[c['base']];b=c['bias']
        return lambda r:min(100,max(0,pure_cache[c['base']][r['item']]+b['users'].get(r['user'],0)+b['items'].get(r['item'],0)))
    baseline_by_part={p:min(baselines,key=lambda n:scores[n][p]['mae']) for p in ['validation_food','validation_user','validation_both']}
    analysis={}
    for name in [pure,augmented]:
        analysis[name]={}
        model=models[name] if name in models else models[configs[name]['base']]
        for p in ['validation_food','validation_user','validation_both']:
            records=predictions[name][p];units=per_user(records)
            unique={r['item'] for r in parts[p]}
            name_vector_count=sum(bool(model.rep.vector(features[i])) for i in unique)
            analysis[name][p]={'metrics':scores[name][p],'confidence_intervals':{k:cluster_ci({u:v[k] for u,v in units.items()},user_blocks) for k in ['mae','rmse']},
                'gain_vs_strongest_baseline':effect(predictions[baseline_by_part[p]][p],records,user_blocks),
                'coverage':{'foods':len(unique),'nonempty_vectors':name_vector_count,'unsupported_foods':len(unique)-name_vector_count},
                'category_errors':{c:metrics(v) for c,v in grouped([{**r,'category':features[r['item']]['category']} for r in records],'category').items()}}
    # Equal support/query partitions and kernel representation for every model/baseline.
    class CachedVectors:
        def __init__(self,rep):self.rep=rep;self.cache={}
        def vector(self,f):
            key=(f.get('name',''),f.get('category'))
            if key not in self.cache:self.cache[key]=self.rep.vector(f)
            return self.cache[key]
    personal={};selected_bases=[pure,augmented]+list(baselines);kernel=CachedVectors(models[pure].rep)
    for panel_count,support_counts in [(3,[0,1,3]),(5,[0,1,3,5])]:
        queries,excluded=panel(rows,panel_count);store={};summary={}
        for name in selected_bases:
            fn=predictor(name)
            for method in ['offset','similarity']:
                for shrink in [1.,5.,10.]:
                    for count in support_counts:
                        if count==0 and (method!='offset' or shrink!=5.):continue
                        records=[]
                        for q in queries:
                            records.extend(errors(q['queries'],[calibrated(fn,r,q['support'][:count],features,kernel,method,shrink) for r in q['queries']]))
                        key=f'{name}|{method}|{shrink}|{count}';store[key]=records;summary[key]=metrics(records)
        comparisons={}
        for count in support_counts:
            methods=['offset'] if count==0 else ['offset','similarity']
            for method in methods:
                baseline=min(baselines,key=lambda n:summary[f'{n}|{method}|5.0|{count}']['mae'])
                for name in [pure,augmented]:
                    key=f'{name}|{method}|5.0|{count}'
                    comparisons[key]={'baseline':baseline,'gain':effect(store[f'{baseline}|{method}|5.0|{count}'],store[key],user_blocks),
                                     'gain_vs_same_zero_support':effect(store[f'{name}|offset|5.0|0'],store[key],user_blocks)}
        personal[str(panel_count)]={'eligible_users':len(queries),'excluded_users':excluded,
            'query_rows':sum(len(q['queries']) for q in queries),'metrics':summary,'comparisons_primary_shrinkage_5':comparisons}
        with (output/f'personalization-panel-{panel_count}.jsonl').open('w',encoding='utf-8') as f:
            for key,records in store.items():
                # Preserve all primary ablations, with sensitivities retained as metrics.
                if '|5.0|' in key:
                    for r in records:f.write(json.dumps({'setting':key,**r})+'\n')
        print('personalization panel complete',panel_count,flush=True)
    costs={}
    for name in [pure,augmented]:
        if name in models:fn=lambda r:models[name].predict(features[r['item']])
        else:
            cfg=configs[name];base_model=models[cfg['base']];b=cfg['bias']
            fn=lambda r:min(100,max(0,base_model.predict(features[r['item']])+b['users'].get(r['user'],0)+b['items'].get(r['item'],0)))
        probe=parts['validation_food'];start=time.perf_counter()
        for _ in range(3):
            for r in probe:fn(r)
        costs[name]={'validation_inference_ms_per_item':1000*(time.perf_counter()-start)/(3*len(probe)),
                     'model_bytes':(output/(name+'.model.json')).stat().st_size}
    gain=analysis[chosen]['validation_food']['gain_vs_strongest_baseline']
    predictive_nomination=gain['mean']>=2 and gain['lower']>0 and gain['familywise_lower']>0
    calibrated_nomination=any(x['gain']['mean']>=2 and x['gain']['lower']>0 and x['gain']['familywise_lower']>0
        for p in personal.values() for key,x in p['comparisons_primary_shrinkage_5'].items() if not key.endswith('|0'))
    result={'protocol_sha256':digest(amendment_path),'test_evaluated':False,'grid':grid,'solver_audit':solver_audit,
            'selected_pure':pure,'selected_augmented':augmented,'selected_overall':chosen,'retained_representations':retained,
            'baseline_by_cohort':baseline_by_part,'baseline_metrics':{n:scores[n] for n in baselines},
            'analysis':analysis,'personalization':personal,'costs':costs,'nomination':{'unseen_food':predictive_nomination,'personalization':calibrated_nomination,
            'overall':predictive_nomination and calibrated_nomination,'target':2.,'validation_reuse_caveat':'CI sensitivity corrects declared ML08 settings only; prior adaptive validation use remains.'},
            'seconds':time.perf_counter()-started,'models_fitted':len(grid),'unsupported_input_predictions':{
                n:models[n].predict({'name':'','category':None}) for n in [pure]}}
    (output/'validation_results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (output/'selected_validation_predictions.jsonl').open('w',encoding='utf-8') as f:
        for name in [pure,augmented]:
            for p,records in predictions[name].items():
                if p!='train':
                    for r in records:f.write(json.dumps({'model':name,**r})+'\n')
    manifest={'amendment_sha256':digest(amendment_path),'test_evaluated':False,'artifacts':{p.name:digest(p) for p in output.iterdir() if p.is_file()},'seconds':result['seconds']}
    (output/'run_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps({'selected':chosen,'unseen_food':analysis[chosen]['validation_food']['metrics'],'gain':gain,'nomination':result['nomination'],'seconds':result['seconds']},indent=2),flush=True)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--amendment',type=Path,default=Path('docs/03-engineering-feasibility/ML08_PROTOCOL_AMENDMENT.json'))
    a=p.parse_args();run(a.output,a.amendment)
