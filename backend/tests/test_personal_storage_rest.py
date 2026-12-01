from uuid import UUID
from platecoach_api.auth import VerifiedIdentity
from platecoach_api.personal_storage import PersonalSessionStore

def test_authenticated_owner_rest_mapping_is_idempotent():
    user=UUID('00000000-0000-0000-0000-000000000001')
    store=PersonalSessionStore(None,lambda:VerifiedIdentity(user),lambda:'verified-token')
    data={name:[] for name in ('user_food_preferences','weight_logs','workout_sessions','workout_exercises','workout_sets')}
    def rest(table,method='GET',*,params=None,body=None):
        rows=data[table]
        filters={key:value[3:] for key,value in (params or {}).items() if key not in ('select','on_conflict') and value.startswith('eq.')}
        matching=[row for row in rows if all(str(row.get(key))==value for key,value in filters.items())]
        if method=='GET':return [dict(row) for row in matching]
        if method=='DELETE':
            for row in matching:rows.remove(row)
            return []
        assert body['user_id']==str(user)
        conflict=(params or {}).get('on_conflict','id').split(',')
        old=next((row for row in rows if all(row.get(key)==body.get(key) for key in conflict)),None)
        if old:old.update(body)
        else:rows.append({'id':str(UUID(int=len(rows)+1)),**body})
        return [body]
    store._rest=rest
    workout_id='00000000-0000-0000-0000-000000000010'
    exercise_id='00000000-0000-0000-0000-000000000011'
    set_id='00000000-0000-0000-0000-000000000012'
    state={'dietaryPattern':'vegan','weights':[{'id':'00000000-0000-0000-0000-000000000013','date':'2026-12-01','weightKg':70}],
        'workouts':[{'id':workout_id,'name':'Strength','date':'2026-12-01','durationMinutes':45,'rpe':7,
            'exercises':[{'id':exercise_id,'name':'Squat','sets':[{'id':set_id,'reps':8,'weightKg':20}]}]}]}
    store._save_owner_rest(state);store._save_owner_rest(state)
    assert all(len(rows)==1 for rows in data.values())
    assert data['user_food_preferences'][0]['preference_code']=='vegan'
    assert data['workout_sets'][0]['reps']==8
    state['dietaryPattern']='vegetarian';state['weights']=[];state['workouts']=[]
    store._save_owner_rest(state)
    assert data['user_food_preferences'][0]['preference_code']=='vegetarian'
    assert not data['weight_logs'] and not data['workout_sessions']
