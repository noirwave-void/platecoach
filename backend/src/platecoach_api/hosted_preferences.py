"""Hosted composition using the existing restricted connection pools and catalogue repository."""
import os
from decimal import Decimal
from pathlib import Path
from .auth import VerifiedIdentity
from .db_context import recommendation_transaction
from .persistent import Repository
from .postgres_preferences import PostgresPreferences
from .preferences import PreferenceService
from .presentation import load_foods
from .demo_recipes import build_recipes
from platecoach_domain.nutrition import FoodBasis,NUTRIENTS
from platecoach_domain.recommendations import Candidate


def create_preference_service(pools):
    # The existing measured assemblies have ingredient-reviewed dietary tags.
    # Arbitrary USDA rows deliberately retain unknown compatibility.
    recipes=build_recipes(load_foods(Path(__file__).parent/'assets/usda-serving.jsonl.gz')[0])
    with pools['preferences'].connection() as connection:
        with connection.transaction():
            connection.execute('set local role platecoach_preference_runtime')
            row=connection.execute("""select c.relrowsecurity,c.relforcerowsecurity
                from pg_class c join pg_namespace n on n.oid=c.relnamespace
                where n.nspname='platecoach_private' and c.relname='individual_preference_state'""").fetchone()
            if row!=(True,True):
                raise ValueError('Preference storage requires the reviewed RLS migration.')
    def provider(subject,request):
        with pools['recommendation'].connection() as connection:
            with recommendation_transaction(connection,VerifiedIdentity(subject)):
                candidates,context,_=Repository(connection,subject).preference_inputs(request)
                measured=[Candidate(FoodBasis(f['id'],f['description'],Decimal(100),'g',
                    dict(zip(NUTRIENTS,(Decimal(str(f['nutrition'][k])) for k in
                        ('calories','protein','carbohydrates','fat')))),f['sourceKey'],'usda-final-v1'),
                    Decimal(str(f.get('portionGrams',100))),'g',dietary_tags=frozenset(f['dietaryPatterns']),
                    allergen_evidence_known=False,ingredient_evidence_known=False) for f in recipes]
                return measured,context
    repository=PostgresPreferences(pools['preferences'].connection)
    return PreferenceService(provider,repository,mode=os.environ.get('PLATECOACH_PREFERENCE_MODE','disabled'))
