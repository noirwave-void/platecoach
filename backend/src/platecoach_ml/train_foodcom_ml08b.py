"""Bounded, source-specific Food.com private research run. No final-test decoder."""
from collections import defaultdict
import argparse
import csv
import gzip
import hashlib
import hmac
import importlib.metadata
import io
import json
import platform
import re
import sqlite3
import time
from pathlib import Path
import zipfile

import joblib
import numpy as np
from threadpoolctl import threadpool_limits

from .prepare import digest
from .foodcom_models import (Ratings, Bias, ExplicitMF, Content, clip, metric, paired_ci,
                            fit_boost, boost_predict, support_panel, calibrate, topk)

ROOT=Path(__file__).resolve().parents[3]
PROTOCOL=ROOT/'docs/03-engineering-feasibility/ML08B_PROTOCOL.json'
BUNDLE=ROOT/'data/ml05/foodcom-prepared-v4'
AUDIT=ROOT/'data/qualification/foodcom-v1/run-01'
NUTRIENTS=['Calories','FatContent','SaturatedFatContent','CholesterolContent','SodiumContent',
           'CarbohydrateContent','FiberContent','SugarContent','ProteinContent']


def gate(protocol,meta):
    if (protocol.get('protocol_id')!='ML08B-FOODCOM-PRIVATE-VALIDATION-v1'
        or protocol.get('experimental_disposition')!='bounded_private_factual_research_rationale_not_rights_clearance'
        or protocol.get('commercial_rights')!='unresolved_not_approved'
        or protocol.get('test_access') is not False
        or meta.get('origin')!='external'
        or protocol.get('source_sha256')!=meta.get('source_sha256')
        or meta['policy']['validation']!=protocol['validation_start']
        or meta['policy']['test']!=protocol['test_start']):
        raise ValueError('exact private-source/protocol disposition required; no general rights override')


def load_rows(path,items,users,protocol):
    if path.name not in ['train.jsonl','validation.jsonl']:raise ValueError('test decoding is not implemented')
    part=path.stem;uu=[];ii=[];yy=[];times=[];events=[];last=''
    with path.open(encoding='utf-8') as f:
        for line in f:
            r=json.loads(line);t=r['time']
            if (part=='train' and t>=protocol['validation_start']) or (part=='validation' and not protocol['validation_start']<=t<protocol['test_start']):
                raise ValueError('temporal boundary violation')
            if t<last:raise ValueError('chronological input required')
            last=t
            if r['user'] not in users:users[r['user']]=len(users)
            uu.append(users[r['user']]);ii.append(items[r['item']]);yy.append(r['rating'])
            if part=='validation':times.append(t);events.append(r['event'])
    rows=Ratings(np.array(uu,dtype='int32'),np.array(ii,dtype='int32'),np.array(yy,dtype='float64'),part)
    if not np.all(np.isfinite(rows.rating)&(rows.rating>=1)&(rows.rating<=5)):raise ValueError('invalid explicit label')
    return rows,times,events


def recipe_key(key,value):return 'recipe:'+hmac.new(key,('ml05:'+value).encode(),hashlib.sha256).hexdigest()


def duration(value):
    m=re.fullmatch(r'PT(?:(\d+(?:\.\d+)?)H)?(?:(\d+(?:\.\d+)?)M)?(?:(\d+(?:\.\d+)?)S)?',value or '')
    return (float(m[1] or 0)*60+float(m[2] or 0)+float(m[3] or 0)/60) if m else float('nan')


def load_content(items,archive):
    key=(AUDIT/'pseudonym.key').read_bytes();texts=['']*len(items)
    numeric=np.full((len(items),13),np.nan,dtype='float32');names=['']*len(items);joined=0
    # Only absent model attributes are projected; existing partitions/quarantines are reused.
    with zipfile.ZipFile(archive) as z, z.open('recipes.csv') as raw:
        csv.field_size_limit(10_000_000)
        for r in csv.DictReader(io.TextIOWrapper(raw,encoding='utf-8-sig')):
            i=items[recipe_key(key,'foodcom:'+r['RecipeId'])];joined+=1
            names[i]='|'.join('name:'+t for t in re.findall(r'[a-z0-9]+',r['Name'].lower()))
            numeric[i,9:12]=[duration(r.get(k)) for k in ['CookTime','PrepTime','TotalTime']]
    with gzip.open(AUDIT/'recipe_features.jsonl.gz','rt',encoding='utf-8') as f:
        for line in f:
            r=json.loads(line);i=items[recipe_key(key,r['recipe_id'])]
            norm=lambda s:' '.join(str(s).casefold().replace('|',' ').split())
            ts=[names[i]]+[('ingredient:'+norm(s)) for s in r.get('ingredients',[])]
            if r.get('category'):ts.append('category:'+norm(r['category']))
            ts += ['keyword:'+norm(s) for s in r.get('keywords',[])]
            texts[i]='|'.join(t for t in ts if t)
            numeric[i,:9]=[r['nutrients_reported'].get(k,np.nan) for k in NUTRIENTS]
            numeric[i,12]=r.get('reported_servings') or np.nan
    if joined!=len(items):raise ValueError('recipe identity join failure')
    # Log coding preserves missingness and does not repair/replace source quantities.
    numeric=np.where(numeric>=0,np.log1p(numeric),np.nan)
    return texts,numeric,{'source_recipe_joins':joined,'nutrition_basis':'reported per serving, not individually verified',
                          'historical_content_versions':False,'source_prose_persisted':False}


def cohorts(rows,bias,indian):
    known_u=bias.uc[rows.user]>0;known_i=bias.ic[rows.item]>0
    return {'all':np.ones(len(rows.rating),dtype=bool),'known_user_known_item':known_u&known_i,
            'known_user_unseen_item':known_u&~known_i,'new_user':~known_u,
            'unseen_recipe':~known_i,'both_unseen':~known_u&~known_i,'indian_snapshot_tag':indian[rows.item]}


def prediction(name,u,i,models):
    b=models['bias'];i=np.asarray(i);u=np.broadcast_to(u,i.shape)
    if name=='global_mean':return np.full(i.shape,b.mean)
    if name=='popularity':return b.pop[i].astype(float)
    if name=='rating_bias':return b.predict(u,i)
    if name=='matrix_factorization':return models['mf'].predict(u,i)
    if name=='content_ridge':return models['content'].population[i]
    if name=='bias_content':return clip(b.raw(u,i)+models['content'].residual[i])
    if name=='gradient_boosting':return boost_predict(models['boost'],models['content'],b,u,i)
    if name.startswith('mf_boost_'):
        w=float(name.rsplit('_',1)[1])
        return w*models['mf'].predict(u,i)+(1-w)*boost_predict(models['boost'],models['content'],b,u,i)
    raise ValueError(name)


def ranking(rows,times,models,names,train,published,accepted,limit):
    started=time.perf_counter();first={}
    for j,(u,y) in enumerate(zip(rows.user,rows.rating)):
        if y>=4 and u not in first:first[u]=j
    selected=sorted(first,key=lambda u:hashlib.sha256(f'23:{u}'.encode()).hexdigest())[:limit]
    seen=defaultdict(set)
    for u,i in zip(train.user,train.item):seen[int(u)].add(int(i))
    results={n:{'hits':[],'ndcg':[],'recommended':set(),'candidate_union':np.zeros(len(published),dtype=bool)} for n in names}
    all_ids=np.arange(len(published));denominators=[];costs=defaultdict(float)
    for pos,u in enumerate(selected):
        j=first[u];target=rows.item[j];stamp=np.datetime64(times[j].replace('+00:00',''),'s').astype('int64')
        eligible=(published<=stamp)&accepted
        eligible[list(seen[int(u)])]=False
        if not eligible[target]:continue
        denominators.append(int(eligible.sum()))
        for name in names:
            begin=time.perf_counter();score=prediction(name,u,all_ids,models);costs[name]+=time.perf_counter()-begin
            slate=topk(score,eligible);rank=1+int(np.count_nonzero(eligible&((score>score[target])|((score==score[target])&(all_ids<target)))))
            r=results[name];r['hits'].append(float(rank<=10));r['ndcg'].append(1/np.log2(rank+1) if rank<=10 else 0.)
            r['recommended'].update(map(int,slate));r['candidate_union']|=eligible
        if (pos+1)%16==0:print('ranked full-catalogue queries',pos+1,flush=True)
    return {'query_selection':'first observed validation >=4 per hash-sampled user; one known positive; missing relevance unknown',
            'selected_users':len(selected),'evaluated_queries':len(denominators),'mean_candidates':float(np.mean(denominators)) if denominators else None,
            'seconds':time.perf_counter()-started,'methods':{n:{'recall_at_10':float(np.mean(v['hits'])) if v['hits'] else None,
                'ndcg_at_10':float(np.mean(v['ndcg'])) if v['ndcg'] else None,'recommended_recipes':len(v['recommended']),
                'candidate_union':int(v['candidate_union'].sum()),'catalogue_coverage':len(v['recommended'])/max(1,int(v['candidate_union'].sum())),
                'score_ms_per_full_catalogue':1000*costs[n]/max(1,len(denominators))} for n,v in results.items()}}


def personalization(val,times,events,preds,bias):
    out={};new=bias.uc[val.user]==0
    for reserved in [3,5]:
        panel=support_panel(val,times,events,new,reserved);queries=np.concatenate([q for s,q in panel]) if panel else np.array([],dtype=int)
        results={};arrays={}
        for name,pred in preds.items():
            results[name]={}
            for count in [n for n in [0,1,3,5] if n<=reserved]:
                adjusted=np.concatenate([calibrate(pred,val.rating,s,q,count) for s,q in panel]) if panel else np.array([])
                arrays[name,count]=adjusted
                results[name][str(count)]=metric(val.rating[queries],adjusted,val.user[queries]) if len(queries) else None
        comparisons={}
        if len(queries):
            for count in [n for n in [0,1,3,5] if n<=reserved]:
                base=min(['global_mean','rating_bias'],key=lambda n:results[n][str(count)]['participant_macro_mae'])
                comparisons[str(count)]={'baseline':base,'models':{name:paired_ci(val.rating[queries],arrays[base,count],arrays[name,count],val.user[queries]) for name in preds if name not in ['global_mean','rating_bias']}}
        panel_digest=hashlib.sha256(json.dumps([[events[j] for j in np.concatenate((s,q))] for s,q in panel]).encode()).hexdigest()
        out[str(reserved)]={'people':len(panel),'queries':len(queries),'support_query_sha256':panel_digest,'metrics':results,'comparisons':comparisons,
                            'strict_order':'all support times strictly precede all query times; every reserved support excluded at every support count'}
    return out


def run(output):
    started=time.perf_counter();output=output.resolve()
    if output.exists() or not output.is_relative_to(ROOT/'data/ml08b'):raise ValueError('new output under ignored data/ml08b required')
    p=json.loads(PROTOCOL.read_text());meta=json.loads((BUNDLE/'manifest.json').read_text());gate(p,meta)
    archive=ROOT/'data/raw/ml/foodcom/archive (2).zip'
    if digest(archive)!=p['source_sha256']:raise ValueError('archive drift')
    for name,sha in meta['artifacts'].items():
        if digest(BUNDLE/name)!=sha:raise ValueError('prepared artifact drift: '+name)
    stats=json.loads((AUDIT/'statistics.json').read_text())
    if digest(AUDIT/'recipe_features.jsonl.gz')!=stats['generated_artifacts']['recipe_features.jsonl.gz']['sha256']:raise ValueError('projection drift')
    preserved={}
    for folder in ['data/ml07/restrain-validation-v1','data/ml08/restrain-validation-v1']:
        folder=ROOT/folder;manifest=json.loads((folder/'run_manifest.json').read_text())
        preserved[str(folder.relative_to(ROOT))+'/run_manifest.json']=digest(folder/'run_manifest.json')
        for name,sha in manifest['artifacts'].items():
            if digest(folder/name)!=sha:raise ValueError('Restrain artifact drift')
    output.mkdir(parents=True)
    pre={'protocol':p,'protocol_sha256':digest(PROTOCOL),'disposition_sha256':digest(ROOT/p['disposition_file']),
         'prepared_manifest_sha256':digest(BUNDLE/'manifest.json'),'prepared_artifacts':meta['artifacts'],
         'source_sha256':p['source_sha256'],'retained_restrain':preserved,'Python':platform.python_version(),
         'dependencies':{n:importlib.metadata.version(n) for n in ['numpy','scipy','scikit-learn','threadpoolctl','joblib']},
         'code_sha256':{n:digest(Path(__file__).with_name(n)) for n in ['train_foodcom_ml08b.py','foodcom_models.py']},
         'test_labels_decoded':False,'commercial_rights':'unresolved_not_approved'}
    (output/'pre_fit_manifest.json').write_text(json.dumps(pre,indent=2),encoding='utf-8')
    db=sqlite3.connect(f'file:{(BUNDLE/"prepared.sqlite").as_posix()}?mode=ro',uri=True)
    recipes=db.execute('SELECT item,published,indian,accepted FROM recipes ORDER BY item').fetchall();db.close()
    items={r[0]:j for j,r in enumerate(recipes)};published=np.array([np.datetime64(r[1].replace('+00:00',''),'s').astype('int64') for r in recipes])
    indian=np.array([r[2] for r in recipes],dtype=bool);accepted=np.array([r[3] for r in recipes],dtype=bool);del recipes
    users={};train,_,_=load_rows(BUNDLE/'train.jsonl',items,users,p);val,times,events=load_rows(BUNDLE/'validation.jsonl',items,users,p)
    assert len(train.rating)==1059479 and len(val.rating)==132435 and len(items)==522517
    report={'protocol_sha256':digest(PROTOCOL),'test_evaluated':False,'commercial_rights':'unresolved_not_approved','views':{},
            'rating_scale':[1,5],'counts':{'train':len(train.rating),'validation':len(val.rating),'recipes':len(items)}}
    contents=None
    for view in ['strict','snapshot_limited']:
        tr=train if view=='strict' else train.subset(accepted[train.item]);mask=np.ones(len(val.rating),dtype=bool) if view=='strict' else accepted[val.item]
        va=val.subset(mask);vt=[t for t,ok in zip(times,mask) if ok];ve=[e for e,ok in zip(events,mask) if ok]
        print('start',view,'train',len(tr.rating),'validation',len(va.rating),flush=True)
        b=Bias().fit(tr,len(users),len(items),p['bias']);mf=ExplicitMF().fit(tr,b,p['mf'],p['seed'])
        models={'bias':b,'mf':mf};names=['global_mean','popularity','rating_bias','matrix_factorization']
        fit={'rating_bias':b.info,'matrix_factorization':mf.info}
        if view=='snapshot_limited':
            texts,numeric,joins=load_content(items,archive)
            content=Content().fit(tr,texts,numeric,b,p['content'],p['seed']);del texts,numeric
            boost_config={k:v for k,v in p['boosting'].items() if k!='history_features'}
            boost,boost_info=fit_boost(tr,content,b,boost_config)
            models.update(content=content,boost=boost);fit.update(content=content.info,boost=boost_info)
            names+=['content_ridge','gradient_boosting','bias_content']+[f'mf_boost_{w}' for w in p['hybrid_blend_weights_mf']]
            report['feature_projection']=joins
        predictions={};measure={};costs={}
        for name in names:
            start=time.perf_counter();pred=prediction(name,va.user,va.item,models)
            costs[name]={'validation_prediction_seconds':time.perf_counter()-start}
            if name=='popularity':continue  # counts are ranking scores, not fabricated rating estimates
            predictions[name]=pred;measure[name]={c:metric(va.rating[m],pred[m],va.user[m]) for c,m in cohorts(va,b,indian).items() if np.any(m)}
        base=min(['global_mean','rating_bias'],key=lambda n:measure[n]['all']['participant_macro_mae'])
        comparisons={n:paired_ci(va.rating,predictions[base],pred,va.user) for n,pred in predictions.items()}
        personals=personalization(va,vt,ve,predictions,b)
        # Blends share the same support/query rows; choose one by predefined validation MAE for ranking cost.
        rank_names=[n for n in names if not n.startswith('mf_boost_')]
        if view=='snapshot_limited':
            blend=min([n for n in names if n.startswith('mf_boost_')],key=lambda n:measure[n]['all']['participant_macro_mae']);rank_names.append(blend)
        rank=ranking(va,vt,models,rank_names,tr,published,accepted if view=='snapshot_limited' else np.ones(len(items),dtype=bool),p['ranking']['query_limit'])
        train_diagnostics={n:metric(tr.rating,prediction(n,tr.user,tr.item,models),tr.user) for n in ['rating_bias','matrix_factorization']}
        coverage=None
        if view=='snapshot_limited':
            unseen=np.unique(va.item[b.ic[va.item]==0]);coverage={'unseen_foods':len(unseen),
                'mean_known_token_fraction':float(content.known_fractions[unseen].mean()),
                'foods_with_known_token':int(np.count_nonzero(content.known_fractions[unseen]>0)),
                'hash_collisions':'possible; token coverage measured before hashing; not semantic/identity proof'}
        saved={'bias':b,'mf':mf,'item_ids':items,'user_ids':users,'info':fit}
        if view=='snapshot_limited':saved.update(content=content.saveable(),boost=models['boost'])
        joblib.dump(saved,output/(view+'.models.joblib'),compress=3)
        np.savez_compressed(output/(view+'.validation_predictions.npz'),user=va.user,item=va.item,rating=va.rating,**predictions)
        report['views'][view]={'train_rows':len(tr.rating),'validation_rows':len(va.rating),'baseline':base,
            'models':measure,'comparisons_vs_statistical_baseline':comparisons,'training':fit,'train_diagnostics':train_diagnostics,
            'personalization':personals,'ranking':rank,'coverage':coverage,'costs':costs,
            'nutrition_violation_rate':None,'nutrition_limit':'No verified personal nutrient targets, historical content, portions or exposure labels.'}
        (output/'results.partial.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print('complete',view,{n:round(v['all']['participant_macro_mae'],5) for n,v in measure.items()},flush=True)
        del models,b,mf,predictions
    report['combined_learning']={'ratings_merged':False,'new_restrain_fit':False,
        'decision':'Separate domain-specific heads/normalizers; source categories/recipe ingredients are not matched to Restrain images or USDA IDs. Shared token encoders could be investigated later; no transfer gain is measured.'}
    report['seconds']=time.perf_counter()-started
    for path,sha in preserved.items():assert digest(ROOT/path)==sha
    for name,sha in meta['artifacts'].items():assert digest(BUNDLE/name)==sha
    (output/'validation_results.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    manifest={'test_evaluated':False,'artifact_sha256':{f.name:digest(f) for f in output.iterdir() if f.is_file()},
              'source_attribution':'Food.com contributors; Kaggle irkaal/foodcom-recipes-and-reviews; reported CC0; upstream/commercial rights unresolved',
              'scope':'private local experiment only; not for distribution/production'}
    (output/'run_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('DONE',str(output),'seconds',report['seconds'],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    with threadpool_limits(limits=2):run(args.output)
