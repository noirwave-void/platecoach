"""Local, participant-isolated pairwise pilot. Genuine collection requires approvals."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import uuid

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from sklearn.feature_extraction import FeatureHasher

from .core import eligible

OUTCOMES = ('prefer_a', 'prefer_b', 'neither', 'no_preference', 'skipped')
PROTOCOL = {
    'version': 'ml10-v1', 'adult_minimum_age': 18, 'participants_planned': 12,
    'support_choices': 20, 'later_evaluation_choices': 20,
    'regularization': 1.0, 'gradient_tolerance': 1e-7, 'max_iterations': 300,
    'acceptance': {'accuracy_min': .65, 'accuracy_gain_min': .10,
                   'log_loss_max': .65, 'log_loss_gain_min': .03,
                   'paired_participant_bootstrap_lower_gain': 0},
    'uncertainty': '2000 participant bootstrap draws, seed 23. Minimum 12 adults and 120 directional evaluation outcomes. Otherwise inconclusive.',
    'scope': 'local individual learning only', 'evaluation': 'directional outcomes only for binary accuracy/log loss; all five response counts and directional coverage reported',
    'nonpersonalized_baseline': 'p(A)=0.5, equal-prior symmetric model without pooled personal training',
    'random_baseline': 'expected accuracy 0.5, log loss log(2)',
    'rules': 'participant explicitly supplied preferred name tokens, frozen before presentation',
    'experimental_baseline': 'optional frozen ML09 individual content scoring only with verified identity/feature adapter; unavailable for USDA cards'
}


def checksum(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def vector(food):
    tokens = food['name'].casefold().split()
    text = FeatureHasher(n_features=64, input_type='string', alternate_sign=False).transform([tokens]).toarray()[0]
    text /= max(1., np.linalg.norm(text))
    values = np.array([food['nutrients'][k] for k in ('calories_kcal','protein_g','carbohydrate_g','fat_g')], float)
    values = np.log1p(values)
    values /= max(1., np.linalg.norm(values))
    return np.r_[text, values] / np.sqrt(2)


def fit(events):
    support = [e for e in events if e['phase']=='support' and e['response'] in OUTCOMES[:2]]
    if not support:
        return {'weights': [0.]*68, 'directional_support': 0, 'gradient_max': 0., 'converged': True}
    x = np.array([vector(e['a'])-vector(e['b']) for e in support])
    y = np.array([e['response']=='prefer_a' for e in support], float)
    def objective(w):
        z = x@w
        return np.mean(np.logaddexp(0,z)-y*z)+.5*(w@w), x.T@(expit(z)-y)/len(y)+w
    result = minimize(objective, np.zeros(68), jac=True, method='L-BFGS-B',
                      options={'gtol':1e-9,'ftol':1e-15,'maxiter':300})
    gradient = float(np.max(np.abs(objective(result.x)[1])))
    if gradient > 1e-7:
        raise ValueError('solver failed convergence requirement')
    return {'weights':result.x.tolist(), 'directional_support':len(y),
            'gradient_max':gradient, 'objective':float(result.fun), 'iterations':int(result.nit), 'converged':True}


@contextmanager
def locked(path):
    lock = path.with_suffix('.lock')
    fd = os.open(lock, os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    try:
        os.close(fd)
        yield
    finally:
        lock.unlink()


def save(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value,indent=2),encoding='utf-8')
    os.replace(temporary,path)


def approval_check(approval):
    if not all(approval.get(k) for k in ('owner_approved','privacy_consent_approved','approval_reference','retention_days','local_storage_reviewed')):
        raise ValueError('owner and privacy/consent approval references required')
    if approval['retention_days']<=0:
        raise ValueError('positive retention required')


def create(path, catalog, approval, consent, constraints, preferred_tokens=()):
    approval_check(approval)
    if not (consent.get('adult_18_or_over') is True and consent.get('voluntary_consent') is True):
        raise ValueError('voluntary adult consent required')
    if path.exists():
        raise ValueError('session already exists')
    foods = [f for f in catalog if eligible(f,constraints)]
    if any(not f.get('description_reviewed') or f['version'] != checksum({k:v for k,v in f.items() if k!='version'}) for f in foods):
        raise ValueError('reviewed versioned food cards required')
    pairs = list(itertools.combinations(foods,2))
    if len(pairs)<40:
        raise ValueError('at least 40 distinct eligible pairs required')
    rng=random.Random(int.from_bytes(os.urandom(16),'big'))
    rng.shuffle(pairs)
    schedule=[]
    for j,(a,b) in enumerate(pairs[:40]):
        swapped=bool(rng.getrandbits(1))
        if swapped:a,b=b,a
        schedule.append({'phase':'support' if j<20 else 'evaluation','a':a,'b':b,'swapped':swapped})
    session={'participant':uuid.uuid4().hex,'created_at':now(),'protocol':PROTOCOL,'protocol_hash':checksum(PROTOCOL),
             'approval':approval,'consent':consent,'constraints':constraints,
             'preferred_tokens':list(preferred_tokens),'schedule':schedule,'events':[],'pending':None,'model':None}
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as f:json.dump(session,f,indent=2)


def present(session):
    if session['pending'] is not None:
        return session['pending']
    index=len(session['events'])
    if index>=40:
        raise ValueError('session complete')
    pair=session['schedule'][index]
    if pair['phase']=='evaluation' and session['model'] is None:
        session['model']=fit(session['events'])
        session['model']['support_digest']=checksum(session['events'])
    if not all(eligible(pair[k],session['constraints']) for k in ('a','b')):
        raise ValueError('candidate eligibility changed')
    w=np.zeros(68) if session['model'] is None else np.array(session['model']['weights'])
    probability=float(expit((vector(pair['a'])-vector(pair['b']))@w))
    tokens=set(t.casefold() for t in session['preferred_tokens'])
    rule_a=len(tokens & set(pair['a']['name'].casefold().split()))
    rule_b=len(tokens & set(pair['b']['name'].casefold().split()))
    session['pending']={**pair,'presentation_id':uuid.uuid4().hex,'presented_at':now(),
                        'context':session['constraints'],'participant':session['participant'],
                        'prediction':probability,'rule_prediction':.75 if rule_a>rule_b else .25 if rule_a<rule_b else .5}
    return session['pending']


def respond(session, outcome):
    if outcome not in OUTCOMES or session['pending'] is None:
        raise ValueError('valid outcome and a persisted presentation required')
    event={**session['pending'],'response':outcome,'responded_at':now()}
    session['events'].append(event)
    session['pending']=None


def evaluate(session):
    if len(session['events'])!=40:
        raise ValueError('complete later evaluation required')
    if checksum(session['events'][:20])!=session['model']['support_digest']:
        raise ValueError('support changed after model freeze')
    evaluation=[e for e in session['events'] if e['phase']=='evaluation']
    directional=[e for e in evaluation if e['response'] in OUTCOMES[:2]]
    result={'participant':session['participant'],'response_counts':{k:sum(e['response']==k for e in evaluation) for k in OUTCOMES},
            'directional_coverage':len(directional)/20,'methods':{}}
    for name,field in [('personal','prediction'),('explicit_rules','rule_prediction'),('population',None)]:
        if not directional:
            result['methods'][name]=None
            continue
        y=np.array([e['response']=='prefer_a' for e in directional])
        p=np.array([e[field] if field else .5 for e in directional])
        p=np.clip(p,1e-12,1-1e-12)
        accuracy=np.where(p==.5,.5,(p>.5)==y).mean()
        loss=-(y*np.log(p)+(1-y)*np.log1p(-p)).mean()
        result['methods'][name]={'accuracy':float(accuracy),'log_loss':float(loss)}
    result['methods']['random_expected']={'accuracy':.5,'log_loss':float(np.log(2))}
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    init=sub.add_parser('init')
    for name in ('session','catalog','approval','consent','context'):
        init.add_argument('--'+name,type=Path,required=True)
    for command in ('collect','evaluate'):
        sub.add_parser(command).add_argument('--session',type=Path,required=True)
    args=parser.parse_args()
    if not args.session.resolve().is_relative_to((Path.cwd()/'data').resolve()):
        raise ValueError('participant sessions must be under ignored data/')
    if args.command=='init':
        read=lambda p:json.loads(p.read_text(encoding='utf-8'))
        context=read(args.context)
        create(args.session,read(args.catalog),read(args.approval),read(args.consent),context,
               context.get('preferred_tokens',[]))
        print('Created consented participant session.')
    elif args.command=='collect':
        while True:
            with locked(args.session):
                s=json.loads(args.session.read_text(encoding='utf-8'))
                approval_check(s['approval'])
                if len(s['events'])==40:break
                card=present(s)
                save(args.session,s)  # persist exposure before asking for an answer
                print(json.dumps({k:card[k] for k in ('a','b','phase')},indent=2))
                answer=input('prefer_a / prefer_b / neither / no_preference / skipped (q exits): ').strip()
                if answer=='q':break
                respond(s,answer)
                save(args.session,s)
    else:
        print(json.dumps(evaluate(json.loads(args.session.read_text(encoding='utf-8'))),indent=2))


if __name__=='__main__':
    main()
