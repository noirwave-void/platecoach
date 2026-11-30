"""Opt-in REAL PostgreSQL test. Requires the guarded initializer, never hosted.

Synthetic fixture foods/users are test-only, not USDA additions or ML labels.
"""
import json
import os
from uuid import uuid4
import pytest
import psycopg
from psycopg.conninfo import conninfo_to_dict
from platecoach_catalog.postgres_validation import validate_target
from platecoach_catalog.serving import import_bundle, publish_release
from test_serving_catalog import bundle


def test_native_postgres_roles_publication_history_and_rollback(tmp_path):
    dsn=os.environ.get('PLATECOACH_VALIDATION_DSN')
    if not dsn:
        pytest.skip('PLATECOACH_VALIDATION_DSN unset; PostgreSQL runtime unavailable')
    validate_target(conninfo_to_dict(dsn))
    with psycopg.connect(dsn,autocommit=True) as db:
        validate_target(db.info.get_parameters())
        db.execute("update public.food_catalog_sources set rights_status='review_required' where source_key='fixture'")
        p1=tmp_path/'one'; r1=bundle(p1,first_name=str(uuid4()))
        p2=tmp_path/'two'; r2=bundle(p2,first_name=str(uuid4()))
        db.execute('set role platecoach_catalog_ingest')
        import_bundle(db,p1,batch_size=1); import_bundle(db,p1,batch_size=2)
        with pytest.raises(psycopg.Error):
            db.execute("update public.serving_catalog_releases set status='published' where id=%s",(r1,))
        db.execute('reset role'); db.execute('set role authenticated')
        assert db.execute('select count(*) from public.serving_foods where release_id=%s',(r1,)).fetchone()[0]==0
        db.execute('reset role'); db.execute('set role platecoach_catalog_publisher')
        with pytest.raises(psycopg.Error): publish_release(db,r1)
        db.execute('reset role')
        db.execute("update public.food_catalog_sources set rights_status='approved' where source_key='fixture'")
        db.execute('set role platecoach_catalog_publisher'); publish_release(db,r1); db.execute('reset role')
        user=str(uuid4()); meal=str(uuid4()); item=str(uuid4()); impression=str(uuid4())
        db.execute('insert into auth.users(id,email) values(%s,%s)',(user,user+'@example.invalid'))
        db.execute("""insert into public.profiles(user_id,age,height_cm,weight_kg,sex,activity_id,goal_id,
            adult_eligibility_attested_at,adult_eligibility_attestation_version,time_zone)
            values(%s,30,170,70,'male','fixture','maintenance',now(),'fixture','UTC')""",(user,))
        db.execute("insert into public.meals(id,user_id,local_meal_date,name,time_zone) values(%s,%s,current_date,'Fixture','UTC')",(meal,user))
        with db.transaction():
            db.execute('set local role platecoach_nutrition_writer')
            db.execute("select set_config('request.jwt.claims',%s,true)",(json.dumps({'sub':user}),))
            db.execute("""insert into public.meal_items(id,meal_id,user_id,position,food_name_snapshot,quantity,quantity_unit,
                nutrient_basis,calories_kcal,protein_g,carbohydrate_g,fat_g,serving_release_id,serving_source_key,serving_source_food_id)
                values(%s,%s,%s,0,'Fixture snapshot',100,'g','per_100g_edible_portion',50,0,10,0,%s,'fixture','0')""",(item,meal,user,r1))
        with db.transaction():
            db.execute('set local role platecoach_recommendation_reader')
            db.execute("select set_config('request.jwt.claims',%s,true)",(json.dumps({'sub':user}),))
            db.execute("""insert into public.recommendation_impressions(id,user_id,request_key,local_date,time_zone,meal_occasion,
                catalogue_manifest_version,feature_schema_version,ranking_mode,serving_release_id)
                values(%s,%s,%s,current_date,'UTC','lunch','fixture','fixture','deterministic_fallback',%s)""",(impression,user,str(uuid4()),r1))
            db.execute("""insert into public.recommendation_candidates(impression_id,user_id,rank_position,candidate_kind,
                serving_release_id,serving_source_key,serving_source_food_id)
                values(%s,%s,1,'serving_food',%s,'fixture','0')""",(impression,user,r1))
        db.execute('set role platecoach_catalog_ingest'); import_bundle(db,p2); db.execute('reset role')
        db.execute('set role platecoach_catalog_publisher'); publish_release(db,r2); db.execute('reset role')
        with pytest.raises(psycopg.Error):
            db.execute("""insert into public.recommendation_candidates(impression_id,user_id,rank_position,candidate_kind,
                serving_release_id,serving_source_key,serving_source_food_id)
                values(%s,%s,2,'serving_food',%s,'fixture','0')""",(impression,user,r2))
        with pytest.raises(psycopg.Error):
            db.execute("""insert into public.recommendation_candidates(impression_id,user_id,rank_position,candidate_kind,
                serving_release_id,serving_source_key,serving_source_food_id)
                values(%s,%s,2,'serving_food',%s,'fixture','0')""",(impression,user,r1))
        assert db.execute('select calories_kcal,serving_release_id from public.meal_items where id=%s',(item,)).fetchone()[0]==50
        with db.transaction():
            db.execute('set local role authenticated')
            db.execute("select set_config('request.jwt.claims',%s,true)",(json.dumps({'sub':user}),))
            assert db.execute("select count(*) from public.serving_foods where release_id=%s and source_food_id='0'",(r1,)).fetchone()[0]==1
        with db.transaction():
            db.execute('set local role authenticated')
            db.execute("select set_config('request.jwt.claims',%s,true)",(json.dumps({'sub':str(uuid4())}),))
            assert db.execute('select count(*) from public.serving_foods where release_id=%s',(r1,)).fetchone()[0]==0
        db.execute("update public.food_catalog_sources set rights_status='rejected' where source_key='fixture'")
        with db.transaction():
            db.execute('set local role authenticated')
            db.execute("select set_config('request.jwt.claims',%s,true)",(json.dumps({'sub':user}),))
            assert db.execute('select count(*) from public.serving_foods where release_id in (%s,%s)',(r1,r2)).fetchone()[0]==0
        db.execute("update public.food_catalog_sources set rights_status='approved' where source_key='fixture'")
        with pytest.raises(psycopg.Error):
            db.execute("delete from public.serving_foods where release_id=%s and source_food_id='0'",(r1,))
        db.execute('set role platecoach_catalog_publisher'); publish_release(db,r1); db.execute('reset role')
        db.execute('set role platecoach_catalog_ingest'); import_bundle(db,p1); db.execute('reset role')
        assert db.execute('select count(*) from public.serving_foods where release_id=%s',(r1,)).fetchone()[0]==2
        with db.transaction():
            db.execute('set local role platecoach_recommendation_reader')
            with pytest.raises(psycopg.Error): db.execute('select * from public.workout_sessions')
