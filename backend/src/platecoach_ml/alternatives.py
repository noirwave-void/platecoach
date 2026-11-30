"""ML-06 local qualification/adapters. No models fitted and no rights approved."""
from collections import Counter, defaultdict
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import hmac
import io
import json
import math
from pathlib import Path
import re
import statistics
import zipfile

from .prepare import digest

STOPWORDS={'a','an','the','and','or','with','in','of','on','for','to','from','by','at','as'}

def tokens(name):
    return sorted(set(re.findall(r'[^\W\d_]+',str(name).casefold()))-STOPWORDS)


def identity(key, source, family, value):
    return family+':'+hmac.new(key,f'{source}:{family}:{value}'.encode(),hashlib.sha256).hexdigest()


def normalized(source, row, key):
    """Allowlisted original labels only. Zero is a valid Restrain VAS rating."""
    if source=='restrain':
        u,i,label=row.get('ProlificID'),row.get('FoodID'),row.get('Taste')
        low,high=0,100; name=row.get('Food',''); category=row.get('SubCategory','');time=None
    elif source=='uci911':
        u,i,label=row.get('user_id'),row.get('recipe_code'),row.get('stars')
        low,high=1,5;name=row.get('recipe_name','');category=''
        try:
            epoch=float(row['created_at'])
            if not math.isfinite(epoch) or epoch<=0:raise ValueError()
            time=datetime.fromtimestamp(epoch,timezone.utc).isoformat()
        except (ValueError,KeyError,OverflowError,OSError):
            return None,'invalid_timestamp'
    elif source=='japanese':
        u,i,label=row.get('sub_ID'),row.get('img'),row.get('res_L')
        low,high=1,8;name='';category='';time=None
    else:raise ValueError('unknown source')
    if not u or not i:return None,'missing_identity'
    try:
        rating=float(label)
        if not math.isfinite(rating) or not low<=rating<=high:raise ValueError()
    except (ValueError,TypeError):return None,'missing_invalid_or_unrated_label'
    if source!='restrain' and not rating.is_integer():return None,'nonordinal_label'
    event= row.get('comment_id') if source=='uci911' else f'{u}:{i}'
    if not event:return None,'missing_event'
    return {'user':identity(key,source,'user',u),'item':identity(key,source,'item',i),
            'event':identity(key,source,'event',event),'rating':rating,'time':time,
            'name':name,'category':category,'rating_scale':[low,high]},None


def fold(value, seed='ml06-v1'):
    n=int(hashlib.sha256((seed+':'+value).encode()).hexdigest(),16)%100
    return 'train' if n<80 else 'validation' if n<90 else 'test'


def group_split(row, item_group):
    u,f=fold(row['user']),fold(item_group)
    if u=='train' and f=='train':return 'train'
    if f=='validation' and u=='train':return 'validation_food'
    if u=='validation' and f=='train':return 'validation_user'
    if u==f=='validation':return 'validation_both'
    if f=='test' and u=='train':return 'test_food'
    if u=='test' and f=='train':return 'test_user'
    if u==f=='test':return 'test_both'
    return 'unused_cross_holdout'


def calibration_queries(rows,cohort='test_user',support_count=3,minimum_queries=3):
    """Observed-only held-out-person support. Never select by rating magnitude."""
    if cohort not in ('test_user','validation_user','test_both','validation_both'):
        raise ValueError('unknown held-out participant cohort')
    if support_count<1 or minimum_queries<1:raise ValueError('positive support/query counts required')
    support_cell='test_user' if cohort.startswith('test') else 'validation_user'
    people=defaultdict(list)
    for r in rows:people[r['user']].append(r)
    accepted=[];excluded=0
    for user,rs in sorted(people.items()):
        pool=sorted((r for r in rs if r['partition']==support_cell),
                    key=lambda r:hashlib.sha256(('ml06-support-v1:'+r['item']).encode()).hexdigest())
        queries=[r for r in rs if r['partition']==cohort]
        if not queries:continue
        support=pool[:support_count]
        keys={r['event'] for r in support}
        queries=[r for r in queries if r['event'] not in keys]
        if len(support)!=support_count or len(queries)<minimum_queries:
            excluded+=1;continue
        if {r['item'] for r in support}&{r['item'] for r in queries}:raise ValueError('support/query item collision')
        accepted.append({'user':user,'support':support,'queries':queries,'cohort':cohort})
    return accepted,excluded


def read_rows(root, source):
    if source=='uci911':
        with zipfile.ZipFile(root/'uci911.zip') as z:
            with z.open('Recipe Reviews and User Feedback Dataset.csv') as f:
                yield from csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig'))
    else:
        name='restrain_primary.csv' if source=='restrain' else 'japanese_responses.csv'
        with (root/name).open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)


def summarize(values):
    if not values:return {'n':0}
    return {'n':len(values),'min':min(values),'median':statistics.median(values),
            'max':max(values),'mean':statistics.mean(values)}


def audit_candidate(root, source, key):
    counts, missing, distribution=Counter(),Counter(),Counter()
    raw_users,raw_items=set(),set(); records=[];schema=[]
    user_field,item_field,label_field={'restrain':('ProlificID','FoodID','Taste'),
        'uci911':('user_id','recipe_code','stars'),'japanese':('sub_ID','img','res_L')}[source]
    for raw in read_rows(root,source):
        schema=list(raw);counts['raw_rows']+=1
        missing.update(k for k,v in raw.items() if v in ('','NA','NaN','NULL'))
        raw_users.add(raw[user_field]);raw_items.add(raw[item_field]);distribution[raw[label_field]]+=1
        row,reason=normalized(source,raw,key)
        if reason:counts[reason]+=1
        else:records.append(row)
    # Conflicting versions are not resolved by selecting a convenient rating.
    by_event=defaultdict(list)
    for r in records:by_event[r['event']].append(r)
    accepted=[]
    for event,rs in sorted(by_event.items()):
        if len({(r['user'],r['item'],r['rating'],r['time']) for r in rs})>1:
            counts['conflicting_event_rows']+=len(rs);continue
        counts['exact_duplicate_excess']+=len(rs)-1;accepted.append(rs[0])
    accepted.sort(key=lambda r:(r['time'] or '',r['event']))
    unique=[];pairs=set()
    for r in accepted:
        pair=(r['user'],r['item'])
        if pair in pairs:counts['repeated_pair_excess']+=1;continue
        pairs.add(pair);unique.append(r)
    users,items=defaultdict(list),defaultdict(list)
    for r in unique:users[r['user']].append(r['rating']);items[r['item']].append(r['rating'])
    counts['accepted_pairs']=len(unique)
    features={r['item']:{'name':r['name'],'category':r['category'],
              'name_tokens':tokens(r['name']),'ingredients':None,'cuisine':None,
              'preparation':None,'nutrients':None,'basis_verified':False} for r in unique}
    part=Counter();cutoffs=None; split_rows=[]
    if source=='uci911' and unique:
        cutoffs=[unique[int(len(unique)*p)]['time'] for p in [.8,.9]]
    for r in unique:
        safe={k:r[k] for k in ['event','user','item','rating','time']}
        if source=='uci911':
            partition='train' if r['time']<cutoffs[0] else 'validation' if r['time']<cutoffs[1] else 'test'
        else:
            # Same-name variants are grouped together; image IDs are not independent food folds.
            group=' '.join(tokens(r['name'])) if r['name'] else r['item']
            partition=group_split(r,source+':'+group)
        safe['partition']=partition;part[partition]+=1;split_rows.append(safe)
    stats={'schema':schema,'counts':dict(counts),'raw_users':len(raw_users),'raw_foods':len(raw_items),
           'accepted_users':len(users),'accepted_foods':len(items),'raw_rating_distribution':dict(distribution),
           'missing_by_column':dict(missing),
           'density':len(pairs)/(len(users)*len(items)) if users and items else None,
           'ratings_per_user':summarize([len(v) for v in users.values()]),
           'ratings_per_food':summarize([len(v) for v in items.values()]),
           'rating_summary':summarize([r['rating'] for r in unique]),
           'users_with_varying_ratings':sum(len(set(v))>1 for v in users.values()),
           'users_with_range_at_least_10':sum(max(v)-min(v)>=10 for v in users.values()),
           'foods_with_varying_ratings':sum(len(set(v))>1 for v in items.values()),
           'names':len({r['name'] for r in unique if r['name']}),'partitions':dict(part),
           'chronological_cutoffs':cutoffs,'timestamps_present':source=='uci911'}
    parent={i:i for i in items}
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    user_items=defaultdict(list)
    for r in unique:user_items[r['user']].append(r['item'])
    for ids in user_items.values():
        for i in ids[1:]:parent[find(i)]=find(ids[0])
    stats['food_graph_components']=len({find(i) for i in items})
    stats['food_graph_component_sizes']=sorted(Counter(find(i) for i in items).values())
    stats['users_with_one_rating']=sum(len(v)==1 for v in users.values())
    stats['top_timestamp_days']=Counter(r['time'][:10] for r in unique if r['time']).most_common(5)
    stats['partition_users']={p:len({r['user'] for r in split_rows if r['partition']==p}) for p in part}
    stats['partition_foods']={p:len({r['item'] for r in split_rows if r['partition']==p}) for p in part}
    return stats,split_rows,features


def transfer(features, catalogue_names):
    by_name=defaultdict(list)
    for name in catalogue_names:by_name[' '.join(tokens(name))].append(name)
    vocabulary={t for name in catalogue_names for t in tokens(name)}
    counts=Counter(confirmed_identity_mappings=0,ambiguous_identity_candidates=0,unmapped_identity=0,
                   single_exact_lexical_candidate=0,multiple_exact_lexical_candidates=0,
                   shared_name_token_representation=0,no_name_or_no_shared_token=0)
    evidence=[]
    for item,f in features.items():
        matches=by_name.get(' '.join(tokens(f['name'])),[]) if f['name'] else []
        # Even a unique string match is not a verified portion/ingredient identity.
        status='ambiguous_identity_candidates' if matches else 'unmapped_identity'
        counts[status]+=1
        if matches:counts['single_exact_lexical_candidate' if len(matches)==1 else 'multiple_exact_lexical_candidates']+=1
        overlap=sorted(set(f['name_tokens'])&vocabulary)
        counts['shared_name_token_representation' if overlap else 'no_name_or_no_shared_token']+=1
        evidence.append({'item':item,'name':f['name'],'mapping_status':status,
                         'exact_lexical_candidates':matches,'shared_tokens':overlap})
    return dict(counts),evidence


def integrity(root):
    expected={}
    for file in list(root.glob('*listing.json'))+list(root.glob('*_files.json')):
        for r in json.loads(file.read_bytes()).get('data',[]):
            a=r['attributes']
            if a.get('kind')=='file':
                expected[r.get('links',{}).get('download')] = (a.get('size'),a.get('extra',{}).get('hashes',{}).get('sha256'))
    result=[]
    logs=[]
    for name in ['acquisition.json','requests.jsonl','recovery_acquisition.jsonl']:
        p=root/name
        if p.exists():logs.extend(json.loads(p.read_text()) if name.endswith('.json') else [json.loads(l) for l in p.read_text().splitlines()])
    for row in logs:
        f=root/row['file']
        if not f.exists():continue
        actual=digest(f);size,sha=expected.get(row['url'],(None,None))
        valid=actual==row['sha256'] and (size is None or size==f.stat().st_size) and (not sha or sha==actual)
        if not valid:raise ValueError('integrity failure: '+f.name)
        result.append({'file':f.name,'bytes':f.stat().st_size,'sha256':actual,'publisher_verified':bool(sha)})
    with zipfile.ZipFile(root/'uci911.zip') as z:
        if z.testzip() is not None:raise ValueError('UCI archive CRC failed')
    return result


def run(root, output, catalogue):
    project=Path(__file__).resolve().parents[3]
    if output.exists() or not output.resolve().is_relative_to(project/'data'):
        raise ValueError('use new ignored data/ output directory')
    verified=integrity(root)
    # Reuse retained key, never generate a fresh identity scope on a rerun.
    key=(project/'data/qualification/foodcom-v1/run-01/pseudonym.key').read_bytes()
    catalogue_names=[json.loads(l)['name'] for l in catalogue.open(encoding='utf-8')]
    output.mkdir(parents=True)
    report={'version':'ml06-v1','integrity':verified,'model_fit':False,'protocol_status':'proposed',
            'key_fingerprint':hashlib.sha256(key).hexdigest(),'catalogue_sha256':digest(catalogue),'candidates':{}}
    for source in ['restrain','uci911','japanese']:
        stats,rows,features=audit_candidate(root,source,key)
        stats['transfer'],evidence=transfer(features,catalogue_names)
        report['candidates'][source]=stats
        # Japanese no-licence source is qualification evidence only; never a training bundle.
        if source!='japanese':
            with (output/(source+'_interactions.jsonl')).open('w',encoding='utf-8') as f:
                for r in rows:f.write(json.dumps(r)+'\n')
            (output/(source+'_features.json')).write_text(json.dumps(features,indent=2),encoding='utf-8')
            policy={'split_kind':'participant_food_group' if source=='restrain' else 'chronological',
                    'seed':'ml06-v1','positive_threshold':75 if source=='restrain' else 4,
                    'same_name_food_groups':True,'status':'proposed_not_approved'}
            if source=='uci911':policy['validation'],policy['test']=stats['chronological_cutoffs']
            manifest={'origin':'external','source_sha256':digest(root/('restrain_primary.csv' if source=='restrain' else 'uci911.zip')),
                      'rating_scale':[0,100] if source=='restrain' else [1,5],
                      'policy':policy,'rights_status':'not_owner_approved','protocol_status':'proposed',
                      'fit_allowed':False,'source':source,'content_mode':'cross_sectional' if source=='restrain' else 'snapshot_limited'}
            (output/(source+'_manifest.json')).write_text(json.dumps(manifest,indent=2),encoding='utf-8')
        (output/(source+'_transfer.json')).write_text(json.dumps(evidence,indent=2),encoding='utf-8')
    report['artifacts']={p.name:digest(p) for p in output.iterdir() if p.is_file()}
    report['code_sha256']=digest(Path(__file__))
    (output/'qualification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:{'counts':v['counts'],'users':v['accepted_users'],'foods':v['accepted_foods'],
                         'partitions':v['partitions'],'transfer':v['transfer']} for k,v in report['candidates'].items()},indent=2))
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path('data/raw/ml/ml06'))
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--catalogue',type=Path,default=Path('data/serving/usda-final-v1/foods.jsonl'))
    a=p.parse_args();run(a.root,a.output,a.catalogue)
