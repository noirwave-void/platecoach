"""Diagnostics on one frozen ML-09 run, including a popularity-to-stars baseline."""
import json
import time
from pathlib import Path

import joblib
import numpy as np

from .foodcom_models import clip, metric, support_panel, calibrate
from .train_foodcom_ml08b import ROOT,BUNDLE,PROTOCOL,load_rows
from .ml09 import unit


def run():
    folder=ROOT/'data/ml09/individual-v1'
    m=joblib.load(ROOT/'data/ml08b/foodcom-private-validation-v1/snapshot_limited.models.joblib')
    b=m['bias']
    p=json.loads(PROTOCOL.read_text())
    # Snapshot rows already include the historical split and eligibility projection.
    def rows(part):
        from .foodcom_models import Ratings
        users=[];items=[];stars=[];times=[];events=[]
        with (BUNDLE/(part+'-snapshot.jsonl')).open() as src:
            for line in src:
                row=json.loads(line)
                users.append(m['user_ids'][row['user']]);items.append(m['item_ids'][row['item']])
                stars.append(row['rating']);times.append(row['time']);events.append(row['event'])
        return Ratings(np.array(users),np.array(items),np.array(stars),part),times,events
    train,_,_=rows('train');val,t,e=rows('validation')
    bins=np.floor(np.log2(1+b.pop)).astype(int)
    # For each training label, omit its own positive vote from the count predictor.
    train_bins=np.floor(np.log2(1+b.pop[train.item]-(train.rating>=4))).astype(int)
    n=len(np.bincount(bins))
    means=(np.bincount(train_bins,weights=train.rating,minlength=n)+10*b.mean)/(np.bincount(train_bins,minlength=n)+10)
    pop=means[bins[val.item]]
    out={'mapping':'log2 positive-count bins, training-only mean stars with 10-rating shrinkage','all':metric(val.rating,pop,val.user),'panels':{}}
    for count in (3,5,10,20):
        panel=support_panel(val,t,e,b.uc[val.user]==0,count)
        if not panel:continue
        query=np.concatenate([q for _,q in panel]);out['panels'][count]={}
        for k in (0,1,3,5,10,20):
            if k>count:continue
            adjusted=np.concatenate([calibrate(pop,val.rating,s,q,k) for s,q in panel])
            out['panels'][count][k]=metric(val.rating[query],adjusted,val.user[query])
    (folder/'popularity_rating.json').write_text(json.dumps(out,indent=2))


if __name__=='__main__':
    run()
