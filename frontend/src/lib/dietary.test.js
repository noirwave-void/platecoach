import {test} from 'node:test';
import assert from 'node:assert/strict';
import {normalizeDietaryPattern,recipeFitsDiet,mealDietLabel} from './dietary.js';
import {buildMealPairs} from './coachPlans.js';
test('legacy unrestricted preference migrates and unknown compatibility fails closed',()=>{
  assert.equal(normalizeDietaryPattern('none'),'non_vegetarian');
  assert.equal(normalizeDietaryPattern('unrecognized'),null);
  for(const p of ['vegetarian','eggetarian','vegan'])assert.equal(recipeFitsDiet({},p),false);
  assert.equal(recipeFitsDiet({},'non_vegetarian'),true);
  assert.equal(recipeFitsDiet({},'unrecognized'),false);
});
test('the dietary lattice includes vegetarian options for non-vegetarians and excludes eggs for vegetarians',()=>{
  const plant={dietaryPatterns:['vegan','vegetarian','eggetarian','non_vegetarian']},dairy={dietaryPatterns:['vegetarian','eggetarian','non_vegetarian']},egg={dietaryPatterns:['eggetarian','non_vegetarian']},meat={dietaryPatterns:['non_vegetarian']};
  assert.equal(recipeFitsDiet(plant,'vegan'),true);assert.equal(recipeFitsDiet(dairy,'vegan'),false);
  assert.equal(recipeFitsDiet(egg,'vegetarian'),false);assert.equal(recipeFitsDiet(egg,'eggetarian'),true);
  assert.equal(recipeFitsDiet(meat,'eggetarian'),false);
  for(const food of [plant,dairy,egg,meat])assert.equal(recipeFitsDiet(food,'non_vegetarian'),true);
  assert.equal(mealDietLabel(plant),'Vegan');assert.equal(mealDietLabel(dairy),'Vegetarian · dairy');
});
test('multiple-meal portion planning preserves the same restricted eligibility and source metadata',()=>{
  const foods=[{id:'plant-a',dietaryPatterns:['vegan','vegetarian','eggetarian','non_vegetarian']},{id:'plant-b',dietaryPatterns:['vegan','vegetarian','eggetarian','non_vegetarian']},{id:'egg',dietaryPatterns:['eggetarian','non_vegetarian']},{id:'chicken',dietaryPatterns:['non_vegetarian']}];
  for(const diet of ['vegetarian','eggetarian','non_vegetarian','vegan']){
    const eligible=foods.filter(f=>recipeFitsDiet(f,diet)).map(food=>({candidate_id:food.id,food,quantity:200,nutrients:{calories_kcal:250,protein_g:20,carbohydrate_g:30,fat_g:8}}));
    for(const pair of buildMealPairs(eligible,{calories_kcal:800,protein_g:70,carbohydrate_g:100,fat_g:30})){
      assert.ok(recipeFitsDiet(pair.first.food,diet)&&recipeFitsDiet(pair.second.food,diet));
      assert.ok(pair.nutrients.calories_kcal<=800&&pair.nutrients.fat_g<=30);
      assert.equal(pair.first.food.portionScale,pair.scale);
    }
  }
});
