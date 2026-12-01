"""Owner-scoped presentation session adapter over the existing nutrition repository.

The sample-week store is deliberately separate. Every personal read/write uses the
verified Auth subject, a restricted nutrition login and transaction-local RLS claims.
"""
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from uuid import UUID
import json
import os
import requests

from .db_context import recommendation_transaction
from .persistent import Repository
from .preferences import IndividualState
from platecoach_catalog.references import ServingReference, load_serving_food
from platecoach_domain.nutrition import FoodBasis, NUTRIENTS, scale_food

FIELDS=('calories','protein','carbohydrates','fat')
ACTIVITY={'sedentary':Decimal('1.2'),'lightly-active':Decimal('1.375'),
          'moderately-active':Decimal('1.55'),'very-active':Decimal('1.725'),
          'extremely-active':Decimal('1.9')}

def number(value):
    result=Decimal(str(value))
    if not result.is_finite():raise ValueError('Non-finite nutrition value')
    return result

class PersonalSessionStore:
    def __init__(self,pool,identity,token=lambda:None):self.pool=pool;self.identity=identity;self.token=token

    def _rest(self,table,method='GET',*,params=None,body=None):
        token=self.token();key=os.getenv('PLATECOACH_SUPABASE_PUBLISHABLE_KEY','')
        if not token or not key.startswith('sb_publishable_'):
            raise RuntimeError('Authenticated personal-data access is not configured')
        subject=str(self.identity().subject)
        url='https://ublmaovyouwryajqrnwx.supabase.co/rest/v1/'+table
        query={'user_id':'eq.'+subject,**(params or {})}
        try:
            response=requests.request(method,url,params=query,json=body,timeout=15,allow_redirects=False,
                headers={'apikey':key,'Authorization':'Bearer '+token,
                         'Prefer':'return=representation,resolution=merge-duplicates'})
            if response.status_code not in (200,201,204):raise RuntimeError('Owner-scoped personal-data request failed')
            return response.json() if response.content else []
        except requests.RequestException as error:
            raise RuntimeError('Personal-data service is unavailable') from None

    @contextmanager
    def _repository(self):
        identity=self.identity()
        if identity is None:raise PermissionError('Verified account required')
        with self.pool.connection() as connection:
            with recommendation_transaction(connection,identity):
                yield Repository(connection,identity.subject)

    def read(self,key,default=None):
        if key!='session':return default
        with self._repository() as repo:
            profile=repo.profile()
            if not profile:return default
            p=profile[0]
            goals=repo.rows('''select * from public.user_goal_versions where user_id=%s
                order by effective_from desc limit 1''',(repo.subject,))
            goal=goals[0] if goals else None
            custom=repo.rows('select id,name,calories,protein,carbs,fat from public.user_food where user_id=%s',(repo.subject,))
            meal_rows=repo.rows('''select id,name,local_meal_date,created_at from public.meals
                where user_id=%s order by created_at,id''',(repo.subject,))
            meals=[]
            for meal in meal_rows:
                items=repo.snapshots(meal['id'])
                meals.append({'id':str(meal['id']),'name':meal['name'],'title':meal['name'],
                    'localDate':str(meal['local_meal_date']),'createdAt':meal['created_at'].isoformat(),
                    'items':[self._item(row) for row in items]})
            targets=None if goal is None else dict(zip(
                ('bmr','tdee','calorieTarget','proteinG','carbohydrateG','fatG'),
                (float(goal[k]) for k in ('bmr_kcal','tdee_kcal','calorie_target_kcal',
                    'protein_target_g','carbohydrate_target_g','fat_target_g'))))
            state={'profile':{'name':p['display_name'] or 'Your account','age':str(p['age']),'sex':p['sex'],
                'heightCm':str(p['height_cm']),'weightKg':str(p['weight_kg'])},
                'activityId':p['activity_id'],'goalId':p['goal_id'],'targets':targets,
                'profileComplete':bool(goal),'meals':meals,'customFoods':[
                    {'id':str(f['id']),'name':f['name'],'unit':'g','basisAmount':100,
                     'nutrition':dict(zip(FIELDS,(float(f[k]) for k in ('calories','protein','carbs','fat')))),
                     'source':'Custom'} for f in custom],
                'weights':[],'workouts':[],'coachFeedback':{},'dietaryPattern':'non_vegetarian'}
        if self.token():
            preferences=self._rest('user_food_preferences',params={'preference_kind':'eq.dietary_pattern','select':'preference_code'})
            if preferences:state['dietaryPattern']=preferences[0]['preference_code']
            state['weights']=[{'id':str(row['id']),'date':row['logged_date'],'weightKg':float(row['weight_kg'])}
                for row in self._rest('weight_logs',params={'select':'id,logged_date,weight_kg'})]
            sessions=self._rest('workout_sessions',params={'select':'id,local_workout_date,notes'})
            exercises=self._rest('workout_exercises',params={'select':'id,session_id,name,position'})
            sets=self._rest('workout_sets',params={'select':'id,exercise_id,position,reps,weight_kg,is_drop_set'})
            for row in sessions:
                try:metadata=json.loads(row['notes'])
                except (TypeError,ValueError):continue
                if metadata.get('platecoach_session')!=1:continue
                members=sorted((e for e in exercises if e['session_id']==row['id']),key=lambda e:e['position'])
                state['workouts'].append({'id':row['id'],'name':metadata['name'],
                    'date':row['local_workout_date'],'durationMinutes':metadata.get('durationMinutes'),
                    'rpe':metadata.get('rpe'),'exercises':[{'id':e['id'],'name':e['name'],
                    'sets':[{'id':s['id'],'reps':s['reps'],'weightKg':float(s['weight_kg'])}
                            for s in sorted((s for s in sets if s['exercise_id']==e['id']),key=lambda s:s['position'])]}
                        for e in members]})
        return state

    @staticmethod
    def _item(row):
        grams=float(row['gram_weight'] or row['quantity'])
        # The persisted snapshot is authoritative, including for retired foods.
        basis=grams
        nutrition={field:float(row[key]) for field,key in zip(FIELDS,NUTRIENTS)}
        source_key=row.get('serving_source_key');food_id=row.get('serving_source_food_id')
        custom_id=row.get('custom_food_id')
        return {'id':str(row['id']),'foodId':f'{source_key}:{food_id}' if source_key else str(custom_id or 'historical-entry'),
            'foodName':row['food_name_snapshot'],'quantity':grams,'unit':'g','basisAmount':basis,
            'nutrition':nutrition,'source':'USDA' if source_key else 'historical snapshot'}

    def write(self,key,value):
        if key!='session':raise ValueError('Personal model state is disabled')
        if not isinstance(value,dict):raise ValueError('Invalid personal session')
        if not value.get('profileComplete'):return
        profile=value['profile'];targets=value.get('targets')
        if not targets:raise ValueError('Complete nutrition goals before saving')
        with self._repository() as repo:
            self._save_profile(repo,profile,value)
            self._save_goal(repo,profile,value,targets)
            self._save_custom(repo,value.get('customFoods',[]))
            self._save_meals(repo,value.get('meals',[]))
        if self.token():self._save_owner_rest(value)

    def _save_custom(self,repo,foods):
        if not isinstance(foods,list) or len(foods)>1000:raise ValueError('Invalid custom food list')
        existing={str(r['id']) for r in repo.rows('select id from public.user_food where user_id=%s',(repo.subject,))}
        wanted=set()
        for food in foods:
            food_id=str(UUID(str(food['id'])));wanted.add(food_id)
            if food.get('unit')!='g' or number(food.get('basisAmount'))!=100:
                raise ValueError('Personal custom foods must use nutrition per 100 g')
            values=[number(food['nutrition'][key]) for key in FIELDS]
            if any(v<0 for v in values):raise ValueError('Invalid custom food nutrition')
            repo.rows('''insert into public.user_food(id,user_id,name,calories,protein,carbs,fat)
                values(%s,%s,%s,%s,%s,%s,%s) on conflict(id) do update set
                name=excluded.name,calories=excluded.calories,protein=excluded.protein,
                carbs=excluded.carbs,fat=excluded.fat where user_food.user_id=excluded.user_id''',
                (food_id,repo.subject,str(food['name'])[:70],*values))
        for food_id in existing-wanted:
            repo.rows('delete from public.user_food where id=%s and user_id=%s',(food_id,repo.subject))

    def _save_owner_rest(self,value):
        subject=str(self.identity().subject)
        pattern=value.get('dietaryPattern','non_vegetarian')
        preferences=self._rest('user_food_preferences',params={'preference_kind':'eq.dietary_pattern','select':'id,preference_code'})
        if not any(row['preference_code']==pattern for row in preferences):
            self._rest('user_food_preferences','POST',body={'user_id':subject,'preference_kind':'dietary_pattern','preference_code':pattern})
        for row in preferences:
            if row['preference_code']!=pattern:self._rest('user_food_preferences','DELETE',params={'id':'eq.'+row['id']})
        weights=self._rest('weight_logs',params={'select':'id'})
        wanted=set()
        for entry in value.get('weights',[]):
            item_id=str(UUID(str(entry['id'])));wanted.add(item_id)
            self._rest('weight_logs','POST',params={'on_conflict':'user_id,logged_date'},body={'id':item_id,'user_id':subject,
                'logged_date':date.fromisoformat(entry['date']).isoformat(),
                'weight_kg':str(number(entry['weightKg'])),'time_zone':'UTC'})
        for row in weights:
            if row['id'] not in wanted:self._rest('weight_logs','DELETE',params={'id':'eq.'+row['id']})
        stored=self._rest('workout_sessions',params={'select':'id,notes'})
        owned=[]
        for row in stored:
            try:metadata=json.loads(row['notes'])
            except (TypeError,ValueError):continue
            if metadata.get('platecoach_session')==1:owned.append(row['id'])
        workout_ids=set()
        for workout in value.get('workouts',[]):
            session_id=str(UUID(str(workout['id'])));workout_ids.add(session_id)
            notes=json.dumps({'platecoach_session':1,'name':str(workout['name'])[:60],
                'durationMinutes':workout.get('durationMinutes'),'rpe':workout.get('rpe')})
            self._rest('workout_sessions','POST',params={'on_conflict':'id'},body={'id':session_id,
                'user_id':subject,'local_workout_date':date.fromisoformat(workout['date']).isoformat(),
                'performed_at':None,'time_zone':None,'notes':notes})
            existing_ex=self._rest('workout_exercises',params={'session_id':'eq.'+session_id,'select':'id'})
            ex_ids=set()
            for position,exercise in enumerate(workout['exercises']):
                exercise_id=str(UUID(str(exercise['id'])));ex_ids.add(exercise_id)
                self._rest('workout_exercises','POST',params={'on_conflict':'id'},body={'id':exercise_id,
                    'user_id':subject,'session_id':session_id,'name':exercise['name'],'position':position})
                stored_sets=self._rest('workout_sets',params={'exercise_id':'eq.'+exercise_id,'select':'id'})
                set_ids=set()
                for set_position,item in enumerate(exercise['sets']):
                    set_id=str(UUID(str(item['id'])));set_ids.add(set_id)
                    self._rest('workout_sets','POST',params={'on_conflict':'id'},body={'id':set_id,
                        'user_id':subject,'exercise_id':exercise_id,'position':set_position,
                        'reps':int(item['reps']),'weight_kg':str(number(item['weightKg']))})
                for row in stored_sets:
                    if row['id'] not in set_ids:self._rest('workout_sets','DELETE',params={'id':'eq.'+row['id']})
            for row in existing_ex:
                if row['id'] not in ex_ids:self._rest('workout_exercises','DELETE',params={'id':'eq.'+row['id']})
        for row_id in owned:
            if row_id not in workout_ids:self._rest('workout_sessions','DELETE',params={'id':'eq.'+row_id})

    def _save_profile(self,repo,profile,session):
        p=SimpleNamespace(name=str(profile.get('name') or 'Your account')[:100],age=int(profile['age']),height_cm=number(profile['heightCm']),
            weight_kg=number(profile['weightKg']),sex=profile['sex'],activity_id=session['activityId'],
            goal_id=session['goalId'],attestation_version='presentation-adult-v1',time_zone='UTC')
        repo.save_profile(p)

    def _save_goal(self,repo,profile,session,targets):
        values=tuple(number(targets[k]).quantize(Decimal('.01')) for k in
            ('bmr','tdee','calorieTarget','proteinG','carbohydrateG','fatG'))
        previous=repo.rows('''select * from public.user_goal_versions where user_id=%s
            order by effective_from desc limit 1''',(repo.subject,))
        columns=('bmr_kcal','tdee_kcal','calorie_target_kcal','protein_target_g',
            'carbohydrate_target_g','fat_target_g')
        if previous and previous[0]['goal_id']==session['goalId'] and all(previous[0][k]==v for k,v in zip(columns,values)):
            return
        p=SimpleNamespace(goal_id=session['goalId'],time_zone='UTC',bmr_kcal=values[0],
            tdee_kcal=values[1],calories_kcal=values[2],protein_g=values[3],
            carbohydrate_g=values[4],fat_g=values[5])
        saved=repo.save_goals(p)[0]
        repo.rows('''insert into public.goal_calculation_inputs(target_version_id,user_id,
            age_at_calculation,sex,height_cm,weight_kg,activity_factor,goal_id,formula_version)
            values(%s,%s,%s,%s,%s,%s,%s,%s,'explicit-targets-v1')''',
            (saved['id'],repo.subject,int(profile['age']),profile['sex'],number(profile['heightCm']),
             number(profile['weightKg']),ACTIVITY[session['activityId']],session['goalId']))

    def _save_meals(self,repo,meals):
        if not isinstance(meals,list) or len(meals)>10000:raise ValueError('Invalid meal list')
        existing={str(row['id']):row for row in repo.rows(
            'select id,name,local_meal_date from public.meals where user_id=%s',(repo.subject,))}
        wanted=set()
        for meal in meals:
            meal_id=str(UUID(str(meal['id'])))
            if meal_id in wanted:raise ValueError('Duplicate meal ID')
            wanted.add(meal_id)
            day=date.fromisoformat(meal['localDate']);name=str(meal.get('title') or meal['name'])[:200]
            items=meal['items']
            if not items or len(items)>100:raise ValueError('Meal must have 1–100 foods')
            prior=existing.get(meal_id)
            if prior:
                saved=repo.snapshots(UUID(meal_id))
                if prior['name']==name and prior['local_meal_date']==day and self._same_items(saved,items):continue
                repo.rows('delete from public.meal_items where meal_id=%s and user_id=%s',(meal_id,repo.subject))
                repo.rows('update public.meals set name=%s,local_meal_date=%s,updated_at=now() where id=%s and user_id=%s',
                    (name,day,meal_id,repo.subject))
            else:
                repo.rows('''insert into public.meals(id,user_id,local_meal_date,name,time_zone)
                    values(%s,%s,%s,%s,'UTC')''',(meal_id,repo.subject,day,name))
            for position,item in enumerate(items):self._insert_item(repo,meal_id,position,item)
        for meal_id in existing.keys()-wanted:
            repo.rows('delete from public.meals where id=%s and user_id=%s',(meal_id,repo.subject))

    @staticmethod
    def _same_items(saved,items):
        if len(saved)!=len(items):return False
        for row,item in zip(saved,items):
            key=f"{row['serving_source_key']}:{row['serving_source_food_id']}" if row['serving_source_key'] else str(row.get('custom_food_id') or 'historical-entry')
            if key!=item.get('foodId') or row['gram_weight'] is None or number(row['gram_weight'])!=number(item['quantity']):return False
        return True

    @staticmethod
    def _insert_item(repo,meal_id,position,item):
        source_key,separator,source_id=str(item['foodId']).partition(':')
        if not separator:
            custom_id=str(UUID(str(item['foodId'])))
            rows=repo.rows('select name,calories,protein,carbs,fat from public.user_food where id=%s and user_id=%s',
                (custom_id,repo.subject))
            if len(rows)!=1:raise ValueError('Custom food is unavailable')
            food=rows[0];grams=number(item['quantity'])
            if item.get('unit')!='g' or grams<=0 or grams>2000:raise ValueError('Invalid custom-food gram quantity')
            nutrients=[number(food[k])*grams/100 for k in ('calories','protein','carbs','fat')]
            repo.rows('''insert into public.meal_items(meal_id,user_id,position,food_name_snapshot,
                quantity,quantity_unit,gram_weight,nutrient_basis,calories_kcal,protein_g,
                carbohydrate_g,fat_g,custom_food_id)
                values(%s,%s,%s,%s,%s,'g',%s,'per_100g_edible_portion',%s,%s,%s,%s,%s)''',
                (meal_id,repo.subject,position,food['name'],grams,grams,*nutrients,custom_id))
            return
        if not source_id.isascii() or not source_id.isdigit():
            raise ValueError('USDA food identifier is invalid')
        rows=repo.rows('''select f.release_id from public.serving_foods f
            join public.serving_catalog_releases r on r.id=f.release_id
            where r.status='published' and f.source_key=%s and f.source_food_id=%s''',
            (source_key,source_id))
        if len(rows)!=1:raise ValueError('Published food identity is unavailable or ambiguous')
        release=rows[0]['release_id'];ref=ServingReference(str(release),source_key,source_id)
        food=load_serving_food(repo.db,ref)
        grams=number(item['quantity'])
        if item.get('unit')!='g' or grams<=0 or grams>Decimal('2000'):
            raise ValueError('Personal USDA food must use a valid gram quantity')
        scaled=scale_food(FoodBasis(source_id,food['name'],Decimal(100),'g',
            {k:food[k] for k in NUTRIENTS},source_key,str(release)),grams,'g')
        repo.rows('''insert into public.meal_items(meal_id,user_id,position,food_name_snapshot,
            quantity,quantity_unit,gram_weight,nutrient_basis,calories_kcal,protein_g,
            carbohydrate_g,fat_g,serving_release_id,serving_source_key,serving_source_food_id)
            values(%s,%s,%s,%s,%s,'g',%s,'per_100g_edible_portion',%s,%s,%s,%s,%s,%s,%s)''',
            (meal_id,repo.subject,position,food['name'],grams,grams,
             *(scaled[k] for k in NUTRIENTS),release,source_key,source_id))

    @contextmanager
    def transaction(self,subject):
        if self.identity() is None:raise PermissionError('Verified account required')
        yield
    def get(self,subject):return IndividualState()
