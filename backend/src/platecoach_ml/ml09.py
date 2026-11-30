"""One bounded explicit-feedback content ridge experiment on the saved ML08B representation."""
import hashlib
import json
import sqlite3
import time
from pathlib import Path

import joblib
import numpy as np
from scipy.linalg import solve
from threadpoolctl import threadpool_limits

from .foodcom_models import clip, metric, paired_ci, support_panel, topk
from .train_foodcom_ml08b import BUNDLE, ROOT, PROTOCOL, load_rows, cohorts
from .prepare import digest


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


def ridge(x, residual):
    """Use the smaller primal or dual positive-definite system."""
    if len(x) < x.shape[1]:
        w = x.T @ solve(x @ x.T + 5*np.eye(len(x)), residual, assume_a='pos')
    else:
        w = solve(x.T @ x + 5*np.eye(x.shape[1]), x.T @ residual, assume_a='pos')
    error = float(np.max(np.abs(x.T @ (x @ w-residual)+5*w)))
    if not error <= 1e-7:
        raise ArithmeticError('ridge stationarity tolerance exceeded')
    return w, error


def run():
    start=time.perf_counter()
    old=ROOT/'data/ml08b/foodcom-private-validation-v1'
    out=ROOT/'data/ml09/individual-v1'
    out.mkdir(parents=True,exist_ok=False)
    model_file=old/'snapshot_limited.models.joblib'
    assert digest(model_file)==json.loads((old/'run_manifest.json').read_text())['artifact_sha256'][model_file.name]
    manifest=json.loads((BUNDLE/'manifest.json').read_text())
    for name in ['train.jsonl','validation.jsonl','prepared.sqlite']:
        assert digest(BUNDLE/name)==manifest['artifacts'][name]
    (out/'prefit.json').write_text(json.dumps({'protocol':digest(ROOT/'docs/03-engineering-feasibility/ML09_PROTOCOL.md'),'code':digest(Path(__file__)),'frozen_model':digest(model_file)}))
    model=joblib.load(model_file)
    b=model['bias']
    compact=model['content']['compact']
    x=np.column_stack((unit(compact[:,:24]),unit(compact[:,24:]))).astype(float)/np.sqrt(2)
    db=sqlite3.connect(f'file:{(BUNDLE/"prepared.sqlite").as_posix()}?mode=ro',uri=True)
    recipes=db.execute('select item,published,indian,accepted from recipes order by item').fetchall()
    db.close()
    assert all(model['item_ids'][row[0]]==j for j,row in enumerate(recipes))
    pub=np.array([r[1] for r in recipes]);ind=np.array([bool(r[2]) for r in recipes]);ok=np.array([bool(r[3]) for r in recipes])
    p=json.loads(PROTOCOL.read_text())
    def load(part):
        rows,t,e=load_rows(BUNDLE/(part+'.jsonl'),model['item_ids'],model['user_ids'],p)
        mask=ok[rows.item]
        return rows.subset(mask),[z for z,k in zip(t,mask) if k],[z for z,k in zip(e,mask) if k]
    tr,_,_=load('train');val,t,e=load('validation')
    assert np.array_equal(np.bincount(tr.user,minlength=len(b.uc)),b.uc)
    w=np.zeros((len(b.uc),x.shape[1]))
    order=np.argsort(tr.user,kind='stable');offset=np.r_[0,np.cumsum(b.uc)]
    max_error=0.
    tick=time.perf_counter()
    for u in np.flatnonzero(b.uc):
        ix=order[offset[u]:offset[u+1]]
        items=tr.item[ix]
        w[u],err=ridge(x[items],tr.rating[ix]-b.raw(u,items))
        max_error=max(max_error,err)
    fit_time=time.perf_counter()-tick
    np.save(out/'personal_weights.npy',w)
    base=b.predict(val.user,val.item)
    pred=clip(b.raw(val.user,val.item)+np.sum(w[val.user]*x[val.item],axis=1))
    result={'fit_seconds':fit_time,'max_stationarity_error':max_error,'fitted_users':int(sum(b.uc>0)),
            'snapshot_recipes':int(ok.sum()),'numeric_missing_counts':compact[ok,-13:].sum(axis=0).astype(int).tolist(),'cohorts':{},'panels':{},'ranking':{}}
    for label,mask in cohorts(val,b,ind).items():
        y=val.rating[mask];users=val.user[mask]
        constant=np.full(len(y),5.)
        result['cohorts'][label]={n:metric(y,z,users) for n,z in [('bias',base[mask]),('personal',pred[mask]),('five',constant)]}
        result['cohorts'][label]['gain_vs_bias']=paired_ci(y,base[mask],pred[mask],users)
    for n in [3,5,10,20]:
        panels=support_panel(val,t,e,b.uc[val.user]==0,n)
        if not panels:continue
        q=np.concatenate([qi for _,qi in panels]);scores={}
        for k in [k for k in [0,1,3,5,10,20] if k<=n]:
            rated=[];personal=[];ceiling=[]
            for support,query in panels:
                s=support[:k];res=val.rating[s]-base[s]
                shift=res.sum()/(5+k)
                pop=base[query]+shift
                adjust=x[val.item[query]]@ridge(x[val.item[s]],res-shift)[0] if k else 0.
                rated.extend(clip(pop));personal.extend(clip(pop+adjust))
                ceiling.extend(np.full(len(query),5+(val.rating[s]-5).sum()/(5+k)))
            scores[k]={name:metric(val.rating[q],np.array(a),val.user[q]) for name,a in [('bias',rated),('personal',personal),('five',ceiling)]}
            scores[k]['gain_vs_bias']=paired_ci(val.rating[q],np.array(rated),np.array(personal),val.user[q])
        result['panels'][n]=scores
    first={}
    for j,u in enumerate(val.user):
        if val.rating[j]>=4:first.setdefault(u,j)
    ordered=sorted(first,key=lambda u:hashlib.sha256(f'23:{u}'.encode()).digest())
    for label,users in [('replication',ordered[:64]),('known',[u for u in ordered if b.uc[u]][:256])]:
        hits={n:[] for n in ['popularity','bias','personal']};recommended={n:set() for n in hits}
        union=np.zeros(len(x),bool);lat=[];sizes=[];unseen=0
        for u in users:
            j=first[u];target=val.item[j]
            eligible=ok&(pub<=t[j]);eligible[tr.item[order[offset[u]:offset[u+1]]]]=False
            assert eligible[target]
            sizes.append(int(sum_np(eligible)));union|=eligible;unseen+=int(b.ic[target]==0)
            baseline=b.mean+b.u[u]+b.i
            tick=time.perf_counter();personal=clip(baseline+x@w[u]);lat.append(time.perf_counter()-tick)
            for name,scores in [('popularity',b.pop),('bias',clip(baseline)),('personal',personal)]:
                slate=topk(scores,eligible);recommended[name].update(slate);rank=np.flatnonzero(slate==target)
                hits[name].append(float(1/np.log2(rank[0]+2)) if len(rank) else 0.)
        result['ranking'][label]={'users':len(users),'known_users':int(sum(b.uc[u]>0 for u in users)),'unseen_targets':unseen,'mean_candidates':float(np.mean(sizes)),'median_personal_scoring_ms':1000*float(np.median(lat)),
            'methods':{n:{'recall':float(np.mean(np.array(h)>0)),'ndcg':float(np.mean(h)),'distinct':len(recommended[n]),'coverage':len(recommended[n])/union.sum()} for n,h in hits.items()}}
    result['seconds']=time.perf_counter()-start
    (out/'validation.json').write_text(json.dumps(result,indent=2))
    print('completed',result['seconds'],flush=True)


sum_np=np.sum
if __name__=='__main__':
    with threadpool_limits(limits=2):run()
