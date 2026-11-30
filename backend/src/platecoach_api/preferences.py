"""Participant-local experimental ranking over domain-eligible candidates."""
import psycopg
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from threading import RLock
from typing import Protocol
from uuid import uuid4

from platecoach_domain.recommendations import prepare_candidates, deterministic_fallback


@dataclass(frozen=True)
class Grant:
    consent_reference: str
    authorized: bool = False
    phase: str = 'support'

    def __post_init__(self):
        if self.phase not in ('support','evaluation'):
            raise ValueError('invalid preference phase')


@dataclass
class IndividualState:
    version: int = 0
    feature_version: str = "pairwise-68-v1"
    consent_receipt: dict | None = None
    events: list = field(default_factory=list)
    presentations: dict = field(default_factory=dict)
    model: dict | None = None


class PreferenceRepository(Protocol):
    """Persistent adapters must atomically lock a verified subject, including reset."""
    def transaction(self, subject): ...
    def get(self, subject) -> IndividualState: ...
    def reset(self, subject): ...


class MemoryPreferences:
    """Single-process local adapter. Deployments need durable user-scoped transactions."""
    def __init__(self):
        self.lock = RLock()
        self.states = {}

    def transaction(self, subject):
        return self.lock

    def get(self, subject):
        return self.states.setdefault(str(subject), IndividualState())

    def reset(self, subject):
        self.states.pop(str(subject), None)


class PreferenceService:
    def __init__(self, provider, repository=None, mode='disabled', grants=None):
        if mode not in ('disabled', 'shadow', 'experimental_beta'):
            raise ValueError('invalid experimental mode')
        self.provider = provider
        self.repository = repository or MemoryPreferences()
        self.mode = mode
        self.grants = grants or {}

    def grant(self, subject):
        reader=getattr(self.repository,'read_grant',None)
        grant = reader(subject) if reader else self.grants.get(str(subject))
        return grant if grant and grant.authorized and grant.consent_reference else None

    def status(self, subject):
        with self.repository.transaction(subject):
            state = self.repository.get(subject)
            return {'version':state.version, 'directional_support':(state.model or {}).get('directional_support',0),
                    'mode':self.mode, 'authorized':bool(self.grant(subject)), 'consent_accepted':bool(state.consent_receipt), 'feature_version':state.feature_version}

    def reset(self, subject):
        with self.repository.transaction(subject):
            self.repository.reset(subject)
        return {'reset':True}

    def recommend(self, subject, request):
        try:
            return self._recommend(subject,request)
        except psycopg.Error:
            result=self._recommend(subject,request,force_disabled=True)
            result['fallback']='preference_storage_unavailable'
            return result

    def _recommend(self, subject, request,force_disabled=False):
        # Provider owns the authenticated user's nutrition context and catalogue.
        candidates, context = self.provider(subject, request)
        candidates = list(candidates)
        rows = prepare_candidates(candidates, **context, occasion=request.occasion,
                                  preferred_dietary_tags=request.dietary_preferences)
        deterministic = deterministic_fallback(rows)
        display_names={c.food.food_id:c.food.name for c in candidates}
        deterministic=[{**row,'display_name':display_names[row['candidate_id']]} for row in deterministic]
        names = {c.food.food_id:c.food.name for c in candidates}
        portions={c.food.food_id:(str(c.quantity),c.unit) for c in candidates}
        cards = {r['candidate_id']:{'id':r['candidate_id'], 'name':names[r['candidate_id']],
                    'version':str(r['source_version']), 'source':r['source_id'],
                    'quantity':portions[r['candidate_id']][0],'unit':portions[r['candidate_id']][1],
                    'quantity_nutrients':{k:float(v) for k,v in r['nutrients'].items()},
                    'nutrients':{k:float(v) for k,v in r['nutrients'].items()}} for r in rows}
        result = {'recommendations':deterministic, 'mode':'disabled', 'fallback':'deterministic',
                  'presentation':None}
        if force_disabled or self.mode=='disabled':
            return result
        grant = self.grant(subject)
        if not grant:
            return result
        with self.repository.transaction(subject):
            grant=self.grant(subject)
            if not grant:
                return result
            state = self.repository.get(subject)
            result.update(mode=self.mode, model_version=state.version)
            scores = None
            try:
                from platecoach_ml.pairwise import vector
                import numpy as np
                if state.feature_version!='pairwise-68-v1':
                    raise ValueError('unsupported model features')
                if state.model and state.model['directional_support']>=3:
                    weights = np.array(state.model['weights'])
                    scores = {key:float(vector(card)@weights) for key,card in cards.items()}
                    if not all(np.isfinite(v) for v in scores.values()):
                        raise ValueError('nonfinite model score')
                    result['fallback'] = None
                    result['shadow_scores'] = scores if self.mode=='shadow' else None
            except Exception:
                result['fallback'] = 'inference_unavailable'
            if scores is None and result['fallback']!='inference_unavailable':
                result['fallback']='insufficient_evidence'
            if self.mode=='experimental_beta' and scores:
                ranked=sorted(deterministic,key=lambda row:(-scores[row['candidate_id']],row['rank_position']))
                result['recommendations']=[{**row,'rank_position':j+1,'ranking_mode':'experimental_pairwise'} for j,row in enumerate(ranked)]
            if len(cards)>=2 and getattr(request,'collect_preference',True):
                import random
                pair = random.SystemRandom().sample(list(cards.values()),2)
                identifier = str(uuid4())
                # Bounded local outstanding-presentation cache.
                if len(state.presentations)>=100:
                    state.presentations.pop(next(iter(state.presentations)))
                context_record = {'occasion':request.occasion,'local_date':str(request.local_date),
                                  'time_zone':request.time_zone,'dietary_preferences':request.dietary_preferences}
                presentation = {'id':identifier,'a':deepcopy(pair[0]),'b':deepcopy(pair[1]),
                                'presented_at':datetime.now(timezone.utc).isoformat(),
                                'context':context_record,'model_version':state.version,
                                'phase':grant.phase,'consent_reference':grant.consent_reference,
                                'feature_version':'pairwise-68-v1',
                                'probability_a':self.probability(scores,pair),
                                'deterministic_probability_a':.75 if next(r['rank_position'] for r in deterministic if r['candidate_id']==pair[0]['id']) < next(r['rank_position'] for r in deterministic if r['candidate_id']==pair[1]['id']) else .25}
                state.presentations[identifier]=presentation
                result['presentation']=deepcopy(presentation)
            return result

    def feedback(self, subject, identifier, outcome):
        if outcome not in ('prefer_a','prefer_b','reject_a','reject_b','neither','no_preference','skipped'):
            raise ValueError('unsupported feedback outcome')
        grant = self.grant(subject)
        if self.mode=='disabled' or not grant:
            raise PermissionError('consented experimental access required')
        with self.repository.transaction(subject):
            grant=self.grant(subject)
            if not grant:
                raise PermissionError('consent withdrawn')
            state=self.repository.get(subject)
            if state.feature_version!='pairwise-68-v1':
                raise ValueError('reset required for incompatible model features')
            presentation=state.presentations.get(identifier)
            if not presentation:
                raise KeyError('presentation unavailable')
            previous=next((e for e in state.events if e['id']==identifier),None)
            if previous:
                if previous['response']!=outcome:
                    raise ValueError('presentation already answered')
                return {'version':previous['applied_version'],'duplicate':True}
            if (datetime.now(timezone.utc)-datetime.fromisoformat(presentation['presented_at'])).total_seconds()>600:
                raise ValueError('presentation expired')
            if presentation['model_version']!=state.version or presentation['phase']!=grant.phase or presentation['consent_reference']!=grant.consent_reference:
                raise ValueError('presentation stale')
            event={**deepcopy(presentation),'response':outcome,'responded_at':datetime.now(timezone.utc).isoformat()}
            model=state.model
            if grant.phase=='support':
                from platecoach_ml.pairwise import fit
                try:
                    model=fit([*state.events,event])
                except Exception:
                    model=None
                    event['model_update']='unavailable'
            # Evaluation events retain the frozen support model.
            state.version+=1
            event['applied_version']=state.version
            state.events.append(event)
            state.model=model
            return {'version':state.version,'duplicate':False}

    @staticmethod
    def probability(scores,pair):
        if scores is None:
            return .5
        import math
        difference=max(-50.,min(50.,scores[pair[0]['id']]-scores[pair[1]['id']]))
        return 1/(1+math.exp(-difference))

    def evaluation(self,subject):
        import math
        with self.repository.transaction(subject):
            events=[e for e in self.repository.get(subject).events if e['phase']=='evaluation']
            directional=[e for e in events if e['response'] in ('prefer_a','prefer_b')]
            result={'responses':len(events),'directional':len(directional),'outcomes':{},'methods':{}}
            for event in events:
                key=event['response']
                result['outcomes'][key]=result['outcomes'].get(key,0)+1
            if directional:
                for name,field in [('personal','probability_a'),('deterministic','deterministic_probability_a'),('random',None)]:
                    accuracy=loss=0.
                    for event in directional:
                        y=event['response']=='prefer_a'
                        p=event[field] if field else .5
                        p=max(1e-12,min(1-1e-12,p))
                        accuracy+=.5 if p==.5 else int((p>.5)==y)
                        loss-=math.log(p if y else 1-p)
                    result['methods'][name]={'accuracy':accuracy/len(directional),'log_loss':loss/len(directional)}
            return result

    def withdraw(self,subject):
        if hasattr(self.repository,'withdraw'):
            self.repository.withdraw(subject)
        else:
            self.grants.pop(str(subject),None)
            self.reset(subject)
        return {'withdrawn':True}

    def delete(self,subject):
        if hasattr(self.repository,'delete'):
            self.repository.delete(subject)
        else:
            self.withdraw(subject)
        return {'deleted':True}

    def initialize(self,subject):
        with self.repository.transaction(subject):
            grant=self.grant(subject)
            if not grant:
                raise PermissionError('approved consent enrollment required')
            state=self.repository.get(subject)
            state.consent_receipt={'reference':grant.consent_reference,'accepted_at':datetime.now(timezone.utc).isoformat()}
            return self.status(subject)
