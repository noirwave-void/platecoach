import argparse,json
from pathlib import Path
import numpy as np
from .pairwise import evaluate

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('sessions',nargs='+',type=Path)
    args=parser.parse_args()
    reports=[evaluate(json.loads(p.read_text())) for p in args.sessions]
    if len({r['participant'] for r in reports})!=len(reports):raise ValueError('duplicate participant')
    usable=[r for r in reports if r['methods']['personal']]
    result={'participants':len(reports),'status':'inconclusive'}
    if usable:
        personal=np.array([[r['methods']['personal'][k] for k in ['accuracy','log_loss']] for r in usable])
        baselines=np.array([[max(r['methods'][n]['accuracy'] for n in ['population','explicit_rules']),min(r['methods'][n]['log_loss'] for n in ['population','explicit_rules'])] for r in usable])
        gain=np.column_stack((personal[:,0]-baselines[:,0],baselines[:,1]-personal[:,1]))
        rng=np.random.default_rng(23)
        draws=gain[rng.integers(len(gain),size=(2000,len(gain)))].mean(axis=1)
        lower=np.quantile(draws,.025,axis=0)
        result.update(personal_macro=personal.mean(axis=0).tolist(),paired_gains=gain.mean(axis=0).tolist(),lower_95=lower.tolist())
        count=sum(r['response_counts']['prefer_a']+r['response_counts']['prefer_b'] for r in usable)
        if len(usable)>=12 and count>=120:
            passed=personal[:,0].mean()>=.65 and personal[:,1].mean()<=.65 and gain[:,0].mean()>=.10 and gain[:,1].mean()>=.03 and all(lower>0)
            result['status']='passes_screening' if passed else 'fails_screening'
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
