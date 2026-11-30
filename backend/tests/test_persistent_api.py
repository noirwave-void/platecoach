from datetime import date
from decimal import Decimal
from uuid import uuid4
from fastapi.testclient import TestClient
import pytest
from platecoach_api.app import app,authenticated_identity
from platecoach_api.persistent_routes import repository,Meal
from platecoach_api.persistent import Repository


def test_owner_is_never_accepted_in_profile_request():
    with pytest.raises(ValueError):
        Meal.model_validate({'local_date':'2026-11-29','time_zone':'UTC','name':'Meal','items':[], 'user_id':str(uuid4())})


def test_persistent_routes_require_authentication():
    client=TestClient(app)
    for url in ('/v1/profile','/v1/foods','/v1/meals?local_date=2026-11-29','/v1/nutrition/daily?local_date=2026-11-29','/v1/weight-logs','/v1/workouts'):
        assert client.get(url).status_code==401


def test_routes_pass_only_verified_repository_context():
    class Fake:
        def foods(self,q,limit):return [{'name':'Published rice','source_food_id':'1','portions':[]}]
        def daily(self,day):return {'consumed':{'calories_kcal':Decimal(100)}}
    app.dependency_overrides[authenticated_identity]=lambda:object()
    app.dependency_overrides[repository]=lambda:Fake()
    try:
        client=TestClient(app)
        assert client.get('/v1/foods?q=rice').json()[0]['name']=='Published rice'
        assert client.get('/v1/nutrition/daily?local_date=2026-11-29').status_code==200
        assert client.get('/v1/foods?limit=1000').status_code==422
    finally:app.dependency_overrides.clear()


def test_recommender_queries_only_nutrition_catalogue_tables():
    import inspect
    source=inspect.getsource(Repository)
    assert 'workout_sessions' not in source and 'weight_logs' not in source
    assert "r.status='published'" in source
    assert 'meal_items' in source and 'scale_food' in source
