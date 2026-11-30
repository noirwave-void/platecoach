"""Read-only model/split verification; writes a separate local verification record, never fits."""
from collections import defaultdict
import argparse
import hashlib
import json
import math
from pathlib import Path

from .alternatives import calibration_queries
from .prepare import digest
from .revised_content import Regression
from .train_restrain import read_validation_only, validate_layout, metrics


def run(experiment):
    old=Path('data/ml07/restrain-validation-v1');bundle=Path('data/ml06/qualification-v4')
    pre=json.loads((experiment/'pre_fit_manifest.json').read_text())
    manifest=json.loads((experiment/'run_manifest.json').read_text())
    result=json.loads((experiment/'validation_results.json').read_text())
    assert digest(old/'run_manifest.json')==pre['old_run_manifest_sha256']
    for folder,record in [(old,json.loads((old/'run_manifest.json').read_text())),(experiment,manifest)]:
        for name,sha in record['artifacts'].items():assert digest(folder/name)==sha,name
    for name,sha in pre['inputs'].items():assert digest(bundle/name)==sha,name
    for name,sha in pre['code_sha256'].items():assert digest(Path(__file__).with_name(name))==sha,name
    assert digest(Path('docs/03-engineering-feasibility/ML08_PROTOCOL_AMENDMENT.json'))==pre['amendment_sha256']
    assert digest(Path('docs/03-engineering-feasibility/ML06_RESTRAIN_PROTOCOL.json'))==pre['amendment']['original_protocol_sha256']
    rows,skipped=read_validation_only(bundle/'restrain_interactions.jsonl')
    features=json.loads((bundle/'restrain_features.json').read_text());train=validate_layout(rows,features)
    selected=defaultdict(list)
    for line in (experiment/'selected_validation_predictions.jsonl').read_text().splitlines():
        r=json.loads(line);assert r['partition'].startswith('validation_')
        selected[r['model'],r['partition']].append(r)
    parameter_hashes={};roundtrip_rows=0;bias_objectives={}
    for entry in result['grid']:
        name=entry['name'];saved=json.loads((experiment/(name+'.model.json')).read_text())
        data=saved.get('content',saved);model=Regression.load(data)
        assert model.export()==data
        parameters={k:v for k,v in data.items() if k!='info'}
        if 'bias' in saved:parameters['bias']=saved['bias']
        parameter_hashes[name]=hashlib.sha256(json.dumps(parameters,sort_keys=True).encode()).hexdigest()
        assert all(math.isfinite(model.predict(features[r['item']])) for r in rows[:20])
        for part in ['validation_food','validation_user','validation_both']:
            records=selected.get((name,part),[])
            if not records:continue
            assert metrics(records)==result['analysis'][name][part]['metrics']
            assert {r['event'] for r in records}=={r['event'] for r in rows if r['partition']==part}
            for r in records:
                prediction=model.predict(features[r['item']])
                if 'bias' in saved:
                    b=saved['bias'];prediction=min(100,max(0,prediction+b['users'].get(r['user'],0)+b['items'].get(r['item'],0)))
                assert abs(prediction-r['prediction'])<1e-10
                roundtrip_rows+=1
        if 'bias' in saved:
            b=saved['bias'];residuals=[r['rating']-model.predict(features[r['item']]) for r in train]
            # Exact post-fit sum objective for the residual-bias stage; no optimization.
            squared=sum((v-b['users'][r['user']]-b['items'][r['item']])**2 for r,v in zip(train,residuals))
            penalty=b['penalty']*(sum(v*v for v in b['users'].values())+sum(v*v for v in b['items'].values()))
            bias_objectives[name]={'half_sum_squared_loss_plus_l2':.5*(squared+penalty),'computed_after_fit':True}
    panels={}
    for n in [3,5]:
        queries,excluded=calibration_queries(rows,'validation_user',n,3)
        expected={r['event'] for q in queries for r in q['queries']};groups=defaultdict(list)
        for line in (experiment/f'personalization-panel-{n}.jsonl').read_text().splitlines():
            r=json.loads(line);groups[r['setting']].append(r)
        for key,records in groups.items():
            assert {r['event'] for r in records}==expected
            assert metrics(records)==result['personalization'][str(n)]['metrics'][key]
        if n==3:
            old_queries={json.loads(line)['event'] for line in (old/'calibration_predictions.jsonl').read_text().splitlines()}
            assert old_queries==expected
        panels[str(n)]={'people':len(queries),'query_rows':len(expected),'settings_verified':len(groups),'excluded_people':excluded}
    verification={'all_checks_passed':True,'model_refits':0,'test_evaluated':False,
                  'skipped_test_or_cross_rows_before_decoding':skipped,'model_artifacts':len(parameter_hashes),
                  'selected_roundtrip_predictions':roundtrip_rows,'matched_panels':panels,
                  'numeric_parameter_sha256':parameter_hashes,'postfit_bias_objectives':bias_objectives,
                  'postfit_artifacts':{n:digest(experiment/n) for n in ['run_manifest.json','supplemental_diagnostics.json']},
                  'verification_code_sha256':digest(Path(__file__))}
    (experiment/'verification.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in verification.items() if k not in ['numeric_parameter_sha256','postfit_bias_objectives']},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--experiment',type=Path,required=True)
    run(p.parse_args().experiment)
