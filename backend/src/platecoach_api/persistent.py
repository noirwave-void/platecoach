"""Published-food and owner-scoped persistence; never queries workout context."""
from decimal import Decimal
from uuid import UUID
from psycopg.rows import dict_row
from platecoach_catalog.references import ServingReference,load_serving_food
from platecoach_domain.nutrition import FoodBasis,NUTRIENTS,scale_food,remaining_nutrients
from platecoach_domain.recommendations import Candidate,prepare_candidates,deterministic_fallback


class Repository:
    def __init__(self,connection,subject):self.db=connection;self.subject=subject
    def rows(self,query,params=()):
        with self.db.cursor(row_factory=dict_row) as cur:
            cur.execute(query,params);return cur.fetchall() if cur.description else []
    def profile(self):return self.rows('select * from public.profiles where user_id=%s',(self.subject,))
    def save_profile(self,p):
        return self.rows('''insert into public.profiles(user_id,age,height_cm,weight_kg,sex,activity_id,goal_id,display_name,
          adult_eligibility_attested_at,adult_eligibility_attestation_version,time_zone)
          values(%s,%s,%s,%s,%s,%s,%s,%s,now(),%s,%s) on conflict(user_id) do update set
          age=excluded.age,height_cm=excluded.height_cm,weight_kg=excluded.weight_kg,sex=excluded.sex,
          activity_id=excluded.activity_id,goal_id=excluded.goal_id,time_zone=excluded.time_zone,
          display_name=coalesce(excluded.display_name,profiles.display_name),
          adult_eligibility_attested_at=coalesce(profiles.adult_eligibility_attested_at,excluded.adult_eligibility_attested_at),
          adult_eligibility_attestation_version=coalesce(nullif(btrim(profiles.adult_eligibility_attestation_version),''),excluded.adult_eligibility_attestation_version),updated_at=now()
          returning *''',(self.subject,p.age,p.height_cm,p.weight_kg,p.sex,p.activity_id,p.goal_id,getattr(p,'name',None),p.attestation_version,p.time_zone))
    def goals(self,day):
        return self.rows('''select * from public.user_goal_versions where user_id=%s and effective_local_date<=%s
           order by effective_from desc limit 1''',(self.subject,day))
    def save_goals(self,p):
        return self.rows('''insert into public.user_goal_versions(user_id,effective_from,effective_time_zone,
          effective_local_date,goal_id,formula_version,bmr_kcal,tdee_kcal,calorie_target_kcal,
          protein_target_g,carbohydrate_target_g,fat_target_g)
          values(%s,now(),%s,(now() at time zone %s)::date,%s,'explicit-targets-v1',%s,%s,%s,%s,%s,%s) returning *''',
          (self.subject,p.time_zone,p.time_zone,p.goal_id,p.bmr_kcal,p.tdee_kcal,p.calories_kcal,p.protein_g,p.carbohydrate_g,p.fat_g))
    def foods(self,q,limit=30):
        return self.rows('''select f.release_id,f.source_key,f.source_food_id,f.name,f.calories_kcal,f.protein_g,
          f.carbohydrate_g,f.fat_g,f.portions,f.additional_nutrients,f.energy_nutrient_id
          from public.serving_foods f join public.serving_catalog_releases r on r.id=f.release_id
          where r.status='published' and (%s='' or f.search_document @@ plainto_tsquery('simple',%s))
          order by f.source_key,f.source_food_id limit %s''',(q,q,limit))
    def meals(self,day):
        return self.rows('''select id,local_meal_date,name,time_zone from public.meals
          where user_id=%s and local_meal_date=%s order by created_at''',(self.subject,day))
    def daily(self,day):
        rows=self.rows('''select coalesce(sum(i.calories_kcal),0) calories_kcal,coalesce(sum(i.protein_g),0) protein_g,
          coalesce(sum(i.carbohydrate_g),0) carbohydrate_g,coalesce(sum(i.fat_g),0) fat_g
          from public.meal_items i join public.meals m on m.id=i.meal_id and m.user_id=i.user_id
          where m.user_id=%s and m.local_meal_date=%s''',(self.subject,day))
        consumed=rows[0];goals=self.goals(day)
        targets=None if not goals else dict(zip(NUTRIENTS,[goals[0][k] for k in
          ('calorie_target_kcal','protein_target_g','carbohydrate_target_g','fat_target_g')]))
        return {'consumed':consumed,'targets':targets,'remaining':remaining_nutrients(targets,consumed)}
    def add_meal(self,p):
        meal=self.rows('''insert into public.meals(user_id,local_meal_date,name,time_zone)
          values(%s,%s,%s,%s) returning id''',(self.subject,p.local_date,p.name,p.time_zone))[0]['id']
        snapshots=[]
        for position,item in enumerate(p.items):
            ref=ServingReference(str(item.release_id),item.source_key,item.source_food_id)
            food=load_serving_food(self.db,ref)
            nutrients=scale_food(FoodBasis(item.source_food_id,food['name'],Decimal(100),'g',
                {k:food[k] for k in NUTRIENTS},item.source_key,str(item.release_id)),item.grams,'g')
            self.rows('''insert into public.meal_items(meal_id,user_id,position,food_name_snapshot,quantity,
              quantity_unit,gram_weight,nutrient_basis,calories_kcal,protein_g,carbohydrate_g,fat_g,
              serving_release_id,serving_source_key,serving_source_food_id)
              values(%s,%s,%s,%s,%s,'g',%s,'per_100g_edible_portion',%s,%s,%s,%s,%s,%s,%s)''',
              (meal,self.subject,position,food['name'],item.grams,item.grams,*(nutrients[k] for k in NUTRIENTS),
               item.release_id,item.source_key,item.source_food_id))
            snapshots.append({'name':food['name'],'grams':item.grams,'nutrients':nutrients})
        return {'id':meal,'items':snapshots}
    def snapshots(self,meal):
        return self.rows('select * from public.meal_items where meal_id=%s and user_id=%s order by position',(meal,self.subject))
    def preference_inputs(self,p):
        daily=self.daily(p.local_date);candidates=[];details={}
        preferences=self.rows('select preference_kind,preference_code from public.user_food_preferences where user_id=%s',(self.subject,))
        codes=lambda kind:[r['preference_code'] for r in preferences if r['preference_kind']==kind]
        for f in self.foods('',500):
            nutrients={k:f[k] for k in NUTRIENTS if f[k] is not None}
            identity=f"{f['release_id']}:{f['source_key']}:{f['source_food_id']}"
            details[identity]={k:f[k] for k in ('release_id','source_key','source_food_id','name','portions')}
            candidates.append(Candidate(FoodBasis(identity,f['name'],Decimal(100),'g',nutrients,
                f['source_key'],str(f['release_id'])),Decimal(100),'g',allergen_evidence_known=False,
                ingredient_evidence_known=False))
        context={'targets':daily['targets'],'consumed':daily['consumed'],
                 'required_dietary_tags':list(p.dietary_preferences)+codes('dietary_pattern'),
                 'excluded_allergens':codes('allergen_exclusion'),
                 'excluded_ingredients':codes('ingredient_exclusion')}
        return candidates,context,details

    def recommendations(self,p):
        candidates,context,details=self.preference_inputs(p)
        ranked=deterministic_fallback(prepare_candidates(candidates,**context,occasion=p.occasion))
        return {'ranking_mode':'deterministic_fallback','items':[{**r,'food':details[r['candidate_id']]} for r in ranked[:20]],
                'candidate_limit':500,'dietary_evidence':'Unknown USDA dietary/allergen labels are not inferred.'}
