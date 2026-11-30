"""Supplement completed ML-08 metrics; no fits, no test decoding, no search expansion."""
from collections import defaultdict
import argparse
import json
from pathlib import Path
import statistics

from .alternatives import tokens
from .prepare import digest
from .revised_content import Regression,family_terms
from .train_restrain import read_validation_only,per_user,grouped,interval


def secondary(base,model,features):
    if {r['event'] for r in base}!={r['event'] for r in model}:raise ValueError('unmatched queries')
    a,b=per_user(base),per_user(model)
    da=grouped(base,'item');db=grouped(model,'item');foods=defaultdict(list)
    for i in da:
        foods[' '.join(tokens(features[i]['name']))].append(statistics.mean(r['absolute_error'] for r in da[i])-statistics.mean(r['absolute_error'] for r in db[i]))
    return {'participant':interval({u:a[u]['mae']-b[u]['mae'] for u in a},samples=10000),
            'food_group_macro':interval({i:statistics.mean(v) for i,v in foods.items()},samples=10000)}


def run(experiment,bundle=Path('data/ml06/qualification-v4'),old=Path('data/ml07/restrain-validation-v1')):
    result=json.loads((experiment/'validation_results.json').read_text());features=json.loads((bundle/'restrain_features.json').read_text())
    rows,_=read_validation_only(bundle/'restrain_interactions.jsonl');train=[r for r in rows if r['partition']=='train']
    valitems={r['item'] for r in rows if r['partition']=='validation_food'}
    report={'model_refits':0,'test_evaluated':False,'representations':{},'secondary_intervals':{}}
    for mode,name in result['retained_representations'].items():
        model=Regression.load(json.loads((experiment/(name+'.model.json')).read_text()))
        families={}
        for family,idf in model.rep.idf.items():
            total=known=0
            for i in valitems:
                ts=set(family_terms(features[i]['name'],family));total+=len(ts);known+=len(ts&set(idf))
            families[family]={'vocabulary':len(idf),'known_term_fraction':known/total if total else None}
        report['representations'][mode]={'selected':name,'validation_foods':len(valitems),
            'supported_foods':sum(bool(model.rep.vector(features[i])) for i in valitems),
            'families':families,'categories':len(model.rep.categories)}
    saved=defaultdict(list);old_saved=defaultdict(list)
    for line in (experiment/'selected_validation_predictions.jsonl').read_text().splitlines():
        row=json.loads(line);saved[row['model'],row['partition']].append(row)
    for line in (old/'validation_predictions.jsonl').read_text().splitlines():
        row=json.loads(line);old_saved[row['model'],row['partition']].append(row)
    for name in [result['selected_pure'],result['selected_augmented']]:
        for part in ['validation_food','validation_user','validation_both']:
            base=result['baseline_by_cohort'][part]
            report['secondary_intervals'][name+'|'+part]=secondary(old_saved[base,part],saved[name,part],features)
    report['personalization_secondary']={}
    for panel,count in [('3',3),('5',5)]:
        by_setting=defaultdict(list)
        for line in (experiment/f'personalization-panel-{panel}.jsonl').read_text().splitlines():
            row=json.loads(line);by_setting[row['setting']].append(row)
        for name in [result['selected_pure'],result['selected_augmented']]:
            key=f'{name}|offset|5.0|{count}';base=result['personalization'][panel]['comparisons_primary_shrinkage_5'][key]['baseline']
            report['personalization_secondary'][panel+'|'+key]=secondary(by_setting[f'{base}|offset|5.0|{count}'],by_setting[key],features)
    report['training_disagreement']={}
    foods=grouped(train,'item')
    within=sum(sum((r['rating']-statistics.mean(x['rating'] for x in rs))**2 for r in rs) for rs in foods.values())/len(train)
    report['training_disagreement']={'within_food_rating_sd':within**.5,'food_design_rows':len(foods),'human_ratings':len(train),
        'caveat':'disagreement is not proved irreducible noise; person/context information is missing'}
    (experiment/'supplemental_diagnostics.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'coverage':report['representations'],'training_disagreement':report['training_disagreement']},indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--experiment',type=Path,required=True)
    a=p.parse_args();run(a.experiment)
