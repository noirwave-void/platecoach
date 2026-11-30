"""Reproduce descriptive ML-08B cohort comparisons, without fitting or reading test rows."""
import argparse
import json
import sqlite3
from pathlib import Path
import joblib
import numpy as np
from .foodcom_models import paired_ci,metric
from .train_foodcom_ml08b import BUNDLE


def run(experiment):
    saved=joblib.load(experiment/'snapshot_limited.models.joblib')
    a=np.load(experiment/'snapshot_limited.validation_predictions.npz');b=saved['bias']
    u=a['user'];i=a['item'];y=a['rating'];known_u=b.uc[u]>0;known_i=b.ic[i]>0
    c=sqlite3.connect(f'file:{(BUNDLE/"prepared.sqlite").as_posix()}?mode=ro',uri=True)
    indian=np.array([r[0] for r in c.execute('select indian from recipes order by item')],dtype=bool);c.close()
    masks={'unseen_recipe':~known_i,'known_user_unseen_item':known_u&~known_i,'new_user':~known_u,
           'both_unseen':~known_u&~known_i,'indian_snapshot_tag':indian[i]};out={}
    names=[n for n in a.files if n not in ['user','item','rating']]
    for cohort,m in masks.items():
        baseline=min(['global_mean','rating_bias'],key=lambda n:metric(y[m],a[n][m],u[m])['participant_macro_mae'])
        best=min(names,key=lambda n:metric(y[m],a[n][m],u[m])['participant_macro_mae'])
        out[cohort]={'rows':int(m.sum()),'best_validation_selected':best,'baseline':baseline,
            'best_gain':paired_ci(y[m],a[baseline][m],a[best][m],u[m]),
            'content_gain':paired_ci(y[m],a[baseline][m],a['content_ridge'][m],u[m])}
    (experiment/'cohort_comparisons.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--experiment',type=Path,required=True)
    run(p.parse_args().experiment)
