from datetime import date
from decimal import Decimal
from uuid import UUID
from typing import Literal
from fastapi import Depends,HTTPException,Query
from pydantic import BaseModel,ConfigDict,Field,field_validator
from zoneinfo import ZoneInfo,ZoneInfoNotFoundError
from .app import app,authenticated_identity
from .db_context import recommendation_transaction
from .persistent import Repository


def repository(identity=Depends(authenticated_identity)):
    yield from repository_for('nutrition',identity)


def repository_for(purpose,identity):
    pools=getattr(app.state,'runtime_pools',{})
    if purpose not in pools:raise HTTPException(503,'Runtime database credentials are not configured.')
    with pools[purpose].connection() as connection:
        with recommendation_transaction(connection,identity):
            yield Repository(connection,identity.subject)


class Input(BaseModel):model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
class Zoned(Input):
    time_zone:str=Field(max_length=100)
    @field_validator('time_zone')
    @classmethod
    def zone(cls,value):
        try:ZoneInfo(value)
        except (ZoneInfoNotFoundError,ValueError):raise ValueError('Invalid IANA timezone') from None
        return value
class Profile(Zoned):
    age:int=Field(ge=18,le=120)
    height_cm:Decimal=Field(gt=0,le=300)
    weight_kg:Decimal=Field(gt=0,le=700)
    sex:Literal['male','female']
    activity_id:str=Field(min_length=1,max_length=80)
    goal_id:Literal['loss','maintenance','gain']
    adult_attested:Literal[True]
    attestation_version:str=Field(min_length=1,max_length=80)
class Goals(Zoned):
    goal_id:Literal['loss','maintenance','gain']
    bmr_kcal:Decimal=Field(gt=0,le=20000)
    tdee_kcal:Decimal=Field(gt=0,le=20000)
    calories_kcal:Decimal=Field(gt=0,le=20000)
    protein_g:Decimal=Field(ge=0,le=3000)
    carbohydrate_g:Decimal=Field(ge=0,le=5000)
    fat_g:Decimal=Field(ge=0,le=3000)
class MealFood(Input):
    release_id:UUID
    source_key:str=Field(min_length=1,max_length=100)
    source_food_id:str=Field(pattern=r'^\d+$',max_length=30)
    grams:Decimal=Field(gt=0,le=100000,max_digits=10,decimal_places=3)
class Meal(Zoned):
    local_date:date
    name:str=Field(min_length=1,max_length=200)
    items:list[MealFood]=Field(min_length=1,max_length=100)


@app.get('/v1/profile')
def profile(repo=Depends(repository)):return repo.profile()
@app.put('/v1/profile')
def save_profile(body:Profile,repo=Depends(repository)):return repo.save_profile(body)
@app.get('/v1/goals')
def goals(local_date:date,repo=Depends(repository)):return repo.goals(local_date)
@app.post('/v1/goals')
def save_goals(body:Goals,repo=Depends(repository)):return repo.save_goals(body)
@app.get('/v1/foods')
def foods(q:str=Query('',max_length=200),limit:int=Query(30,ge=1,le=100),repo=Depends(repository)):return repo.foods(q,limit)
@app.get('/v1/meals')
def meals(local_date:date,repo=Depends(repository)):return repo.meals(local_date)
@app.post('/v1/meals')
def add_meal(body:Meal,repo=Depends(repository)):return repo.add_meal(body)
@app.get('/v1/meals/{meal_id}/items')
def snapshots(meal_id:UUID,repo=Depends(repository)):return repo.snapshots(meal_id)
@app.get('/v1/nutrition/daily')
def daily(local_date:date,repo=Depends(repository)):return repo.daily(local_date)


class Weight(Zoned):
    logged_date:date
    weight_kg:Decimal=Field(gt=0,le=700)
class Workout(Input):
    local_workout_date:date
    notes:str=Field('',max_length=4000)


def owner_rest(table,identity,credentials,body=None):
    # User JWT plus publishable key only. Workout/weight access is never granted
    # to either nutrition or food-ranking database role.
    import os,requests
    from fastapi.encoders import jsonable_encoder
    url=os.environ.get('SUPABASE_URL','')
    key=os.environ.get('SUPABASE_PUBLISHABLE_KEY','')
    if url!='https://ublmaovyouwryajqrnwx.supabase.co' or not key.startswith('sb_publishable_'):
        raise HTTPException(503,'Supabase publishable configuration is unavailable.')
    headers={'apikey':key,'Authorization':'Bearer '+credentials.credentials,'Prefer':'return=representation'}
    try:
        response=requests.request('GET' if body is None else 'POST',url+'/rest/v1/'+table,
            headers=headers,params={'user_id':'eq.'+str(identity.subject),'limit':'100'},
            json=None if body is None else jsonable_encoder({'user_id':identity.subject,**body}),
            timeout=15,allow_redirects=False)
    except requests.RequestException:raise HTTPException(503,'Database is unavailable.') from None
    if response.status_code not in (200,201):raise HTTPException(409,'Record could not be saved or retrieved.')
    return response.json()


from .app import bearer
@app.get('/v1/weight-logs')
def weights(identity=Depends(authenticated_identity),credentials=Depends(bearer)):
    return owner_rest('weight_logs',identity,credentials)
@app.post('/v1/weight-logs')
def weight(body:Weight,identity=Depends(authenticated_identity),credentials=Depends(bearer)):
    return owner_rest('weight_logs',identity,credentials,body.model_dump())
@app.get('/v1/workouts')
def workouts(identity=Depends(authenticated_identity),credentials=Depends(bearer)):
    return owner_rest('workout_sessions',identity,credentials)
@app.post('/v1/workouts')
def workout(body:Workout,identity=Depends(authenticated_identity),credentials=Depends(bearer)):
    return owner_rest('workout_sessions',identity,credentials,{**body.model_dump(),'performed_at':None})

class Exercise(Input):
    name:str=Field(min_length=1,max_length=200)
    position:int=Field(0,ge=0)
class WorkoutSet(Input):
    position:int=Field(0,ge=0)
    reps:int=Field(gt=0,le=10000)
    weight_kg:Decimal=Field(ge=0,le=3000)
    is_drop_set:bool=False
@app.post('/v1/workouts/{session_id}/exercises')
def exercise(session_id:UUID,body:Exercise,identity=Depends(authenticated_identity),credentials=Depends(bearer)):
    return owner_rest('workout_exercises',identity,credentials,{**body.model_dump(),'session_id':session_id})
@app.post('/v1/workout-exercises/{exercise_id}/sets')
def workout_set(exercise_id:UUID,body:WorkoutSet,identity=Depends(authenticated_identity),credentials=Depends(bearer)):
    return owner_rest('workout_sets',identity,credentials,{**body.model_dump(),'exercise_id':exercise_id})
