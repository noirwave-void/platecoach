"""Opt-in local catalogue adapter. Existing JWT authentication remains required."""
import json
import os
from decimal import Decimal
from pathlib import Path
from .app import app
from .preferences import PreferenceService,Grant
from platecoach_domain.nutrition import FoodBasis,NUTRIENTS
from platecoach_domain.recommendations import Candidate


def create_app():
    catalog=Path(os.environ.get('PLATECOACH_LOCAL_CATALOG','data/ml10/catalog.json'))
    cards=json.loads(catalog.read_text(encoding='utf-8'))
    from platecoach_ml.pairwise import checksum
    if any(card['version']!=checksum({k:v for k,v in card.items() if k!='version'}) for card in cards):
        raise ValueError('catalogue version mismatch')
    candidates=[]
    for card in cards:
        if not card.get('basis_verified'):continue
        food=FoodBasis(card['id'],card['name'],Decimal(100),'g',
            {k:Decimal(str(card['nutrients'][k])) for k in NUTRIENTS},
            card['source'],card['version'])
        candidates.append(Candidate(food,Decimal(100),'g',
            allergen_evidence_known=False,ingredient_evidence_known=False))
    profiles={}
    if os.getenv('PLATECOACH_LOCAL_PROFILES'):
        profiles=json.loads(Path(os.environ['PLATECOACH_LOCAL_PROFILES']).read_text())
    def provider(subject,request):
        profile=profiles.get(str(subject),{})
        return candidates,{'targets':profile.get('targets'),
                           'consumed':profile.get('consumed',{k:0 for k in NUTRIENTS}),
                           'excluded_allergens':profile.get('excluded_allergens',[]),
                           'excluded_ingredients':profile.get('excluded_ingredients',[]),
                           'required_dietary_tags':profile.get('required_dietary_tags',[])}
    grants={}
    if os.getenv('PLATECOACH_BETA_APPROVAL_FILE'):
        approval=json.loads(Path(os.environ['PLATECOACH_BETA_APPROVAL_FILE']).read_text())
        if approval.get('owner_approved') and approval.get('privacy_consent_approved'):
            grants={key:Grant(value['consent_reference'],value.get('authorized',False),value.get('phase','support'))
                    for key,value in approval.get('participants',{}).items()}
    repository=None
    if os.getenv('PLATECOACH_PREFERENCE_DATABASE_URL'):
        import psycopg
        from .postgres_preferences import PostgresPreferences
        repository=PostgresPreferences(lambda:psycopg.connect(os.environ['PLATECOACH_PREFERENCE_DATABASE_URL']))
    app.state.preferences=PreferenceService(provider,repository=repository,mode=os.getenv('PLATECOACH_PREFERENCE_MODE','disabled'),grants=grants)
    return app
