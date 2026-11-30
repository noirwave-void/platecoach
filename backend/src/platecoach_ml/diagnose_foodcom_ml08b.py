"""Post-fit verification and content-transfer diagnosis. No model fitting or test decoder."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import time
import zipfile
from pathlib import Path
import joblib
import numpy as np
from scipy import sparse
from threadpoolctl import threadpool_limits

from .prepare import digest
from .foodcom_models import metric,clip
from .train_foodcom_ml08b import (ROOT,BUNDLE,AUDIT,PROTOCOL,NUTRIENTS,load_rows,recipe_key,duration,prediction)


def encode_recipe(r):
    """Only inference-compatible fields. No prose, aggregates, IDs or user-health fields."""
    norm=lambda s:' '.join(str(s).casefold().replace('|',' ').split())
    tokens=['name:'+t for t in re.findall(r'[a-z0-9]+',str(r.get('name') or '').lower())]
    tokens+=['ingredient:'+norm(t) for t in (r.get('ingredients') or [])]
    if r.get('category'):tokens.append('category:'+norm(r['category']))
    tokens+=['keyword:'+norm(t) for t in (r.get('keywords') or [])]
    numeric=[(r.get('nutrients_reported') or {}).get(k,np.nan) for k in NUTRIENTS]
    numeric += [duration(r.get(k)) for k in ['cook_time','prep_time','total_time']]
    numeric += [r.get('servings') or np.nan]
    a=np.array(numeric,dtype='float32');a=np.where(a>=0,np.log1p(a),np.nan)
    return tokens,a


def content_predict(saved,recipes,mean):
    encoded=[encode_recipe(r) for r in recipes]
    text=saved['idf'].transform(saved['hash'].transform(ts for ts,n in encoded))
    numeric=np.array([n for ts,n in encoded]);missing=np.isnan(numeric)
    coded=np.column_stack((np.nan_to_num((numeric-saved['numeric_mean'])/saved['numeric_scale']),missing))
    x=sparse.hstack([text,sparse.csr_matrix(coded)],format='csr')
    pred=np.asarray(clip(saved['ridge'].predict(x)),dtype='float64')
    for j,(ts,n) in enumerate(encoded):
        if not ts and not np.any(np.isfinite(n)):pred[j]=mean
    return pred


def run(experiment):
    report=json.loads((experiment/'validation_results.json').read_text());pre=json.loads((experiment/'pre_fit_manifest.json').read_text())
    manifest=json.loads((experiment/'run_manifest.json').read_text());protocol=json.loads(PROTOCOL.read_text())
    for n,sha in manifest['artifact_sha256'].items():assert digest(experiment/n)==sha,n
    assert digest(PROTOCOL)==pre['protocol_sha256']
    assert digest(ROOT/protocol['disposition_file'])==pre['disposition_sha256']
    for n,sha in pre['code_sha256'].items():assert digest(Path(__file__).with_name(n))==sha,n
    for n,sha in pre['prepared_artifacts'].items():assert digest(BUNDLE/n)==sha,n
    for n,sha in pre['retained_restrain'].items():
        assert digest(ROOT/n)==sha
        old=ROOT/n;old_manifest=json.loads(old.read_text())
        for name,value in old_manifest['artifacts'].items():assert digest(old.parent/name)==value
    checked=0;output={'model_refits':0,'test_evaluated':False,'views':{},'source_hashes_preserved':True}
    saved_snapshot=None
    for view in ['strict','snapshot_limited']:
        before=checked
        saved=joblib.load(experiment/(view+'.models.joblib'))
        arrays=np.load(experiment/(view+'.validation_predictions.npz'))
        models={'bias':saved['bias'],'mf':saved['mf']}
        if 'content' in saved:
            class SavedContent:pass
            c=SavedContent()
            for k,v in saved['content'].items():setattr(c,k,v)
            models.update(content=c,boost=saved['boost']);saved_snapshot=saved
        maximum=0.
        for name in arrays.files:
            if name in ['user','item','rating']:continue
            actual=prediction(name,arrays['user'],arrays['item'],models)
            maximum=max(maximum,float(np.max(np.abs(actual-arrays[name]))))
            assert np.allclose(actual,arrays[name],atol=1e-12,rtol=0)
            assert metric(arrays['rating'],actual,arrays['user'])==report['views'][view]['models'][name]['all']
            checked+=len(actual)
        output['views'][view]={'reload_prediction_rows':checked-before,'max_difference':maximum}
    b=saved_snapshot['bias'];c=saved_snapshot['content'];items=saved_snapshot['item_ids']
    key=(AUDIT/'pseudonym.key').read_bytes();training_words=set();training_names=set();sample={}
    sample_indices=set(np.flatnonzero(b.ic)[:32].tolist());archive=ROOT/'data/raw/ml/foodcom/archive (2).zip'
    with zipfile.ZipFile(archive) as z,z.open('recipes.csv') as f:
        csv.field_size_limit(10_000_000)
        for r in csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig')):
            i=items[recipe_key(key,'foodcom:'+r['RecipeId'])]
            if b.ic[i]:
                words=re.findall(r'[a-z0-9]+',r['Name'].lower());training_words.update(words);training_names.add(' '.join(words))
            if i in sample_indices:
                sample[i]={'name':r['Name'],'cook_time':r.get('CookTime'),'prep_time':r.get('PrepTime'),'total_time':r.get('TotalTime')}
    with gzip.open(AUDIT/'recipe_features.jsonl.gz','rt',encoding='utf-8') as f:
        for line in f:
            r=json.loads(line);i=items[recipe_key(key,r['recipe_id'])]
            if i in sample:sample[i].update(ingredients=r['ingredients'],category=r.get('category'),keywords=r.get('keywords',[]),
                                         nutrients_reported=r['nutrients_reported'],servings=r.get('reported_servings'))
    ordered=sorted(sample);start=time.perf_counter();actual=content_predict(c,[sample[i] for i in ordered],b.mean)
    costs=1000*(time.perf_counter()-start)/len(ordered)
    difference=float(np.max(np.abs(actual-c['population'][ordered])));assert difference<1e-5
    empty=float(content_predict(c,[{}],b.mean)[0]);assert empty==b.mean
    restrain=json.loads((ROOT/'data/ml06/qualification-v4/restrain_features.json').read_text());covered=exact=total=known=0
    for r in restrain.values():
        words=re.findall(r'[a-z0-9]+',r['name'].lower());total+=len(words);known+=sum(w in training_words for w in words)
        covered+=bool(set(words)&training_words);exact+=' '.join(words) in training_names
    output['inference_contract']={'actual_food_roundtrips':len(ordered),'max_difference':difference,
        'fresh_feature_encoding_ms_per_food':costs,'empty_input_prediction':empty,'population_fallback':b.mean,
        'unknown_tokens':'hash collisions possible; nonempty features do not establish semantic support',
        'prohibited_fields_used':False,'nutrition_basis':'source reports; no verified USDA/portion identity'}
    output['combined_learning']={'new_restrain_fits':0,'rating_labels_merged':False,'restrain_foods':len(restrain),
        'restrain_names_with_some_foodcom_train_word':covered,'shared_name_token_fraction':known/total,
        'exact_normalized_name_overlap':exact,'identity_mappings_created':0,
        'interpretation':'Lexical overlap supports encoder feasibility only; no identity, shared target, transfer performance or Indian-food coverage is established. Retain separate domain heads/scales and source-specific evaluation.'}
    assertion=ROOT/'docs/03-engineering-feasibility/ML08B_OWNER_LOCAL_RIGHTS_ASSERTION.json'
    output['owner_local_rights_assertion']={'sha256':digest(assertion),'evidence_type':'owner assertion, not independently verified grant',
                                          'received_after_run_launch':True,'test_scope_changed':False}
    output['all_checks_passed']=True;output['total_reloaded_prediction_rows']=checked;output['code_sha256']=digest(Path(__file__))
    (experiment/'verification_and_transfer.json').write_text(json.dumps(output,indent=2),encoding='utf-8')
    print(json.dumps(output,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--experiment',type=Path,required=True)
    with threadpool_limits(limits=2):run(p.parse_args().experiment)
