import {test} from 'node:test';
import assert from 'node:assert/strict';
import {buildMealPairs} from './coachPlans.js';
const row = (id, kcal, p, c, f) => ({candidate_id:id, quantity:300, nutrients:{calories_kcal:kcal, protein_g:p, carbohydrate_g:c, fat_g:f}, food:{id}});
test('pair portions grow within every remaining limit and scale logged ingredients consistently', () => {
  const plans = buildMealPairs([row('a',300,20,40,5),row('b',300,20,40,5)], {calories_kcal:1000,protein_g:70,carbohydrate_g:160,fat_g:30});
  assert.equal(plans.length,1);assert.equal(plans[0].nutrients.calories_kcal,900);
  assert.equal(plans[0].first.food.portionScale,1.5);assert.equal(plans[0].first.quantity,450);
});
test('exhausted macros are flexible while calories remain a guardrail', () => {
  const rows=[row('a',300,20,40,10),row('b',300,20,40,10)];
  for(const carbs of [5,0,-20])for(const fat of [12,0,-9]) {
    const remaining={calories_kcal:1100,protein_g:115,carbohydrate_g:carbs,fat_g:fat};
    const pair=buildMealPairs(rows,remaining)[0];assert.ok(pair);
    assert.ok(pair.nutrients.calories_kcal<=1100);
    assert.ok(pair.nutrients.carbohydrate_g>Math.max(0,carbs));
  }
  for(const calories of [0,-100,1])assert.deepEqual(buildMealPairs(rows,{calories_kcal:calories}),[]);
});

test('unknown targets do not force eating and all generated portions stay bounded at different selected scales', () => {
  for(const scale of [.5,.75,1,1.25,1.5]) {
    const plans=buildMealPairs([row('a',150,10,20,5),row('b',150,10,20,5)],{},scale);
    assert.ok(plans[0].scale>=.25&&plans[0].scale<=1.5);
    assert.equal(plans[0].coverage,0);
  }
});

test('independent adaptive portions retain correct quantities and deviations',async()=>{
  const {macroDeviationText}=await import('./coachPlans.js');
  const rows=[{...row('a',150,20,10,5),quantity:150,food:{portionScale:.5}}, {...row('b',300,10,50,5),quantity:600,food:{portionScale:1.5}}];
  const r={calories_kcal:1100,protein_g:115,carbohydrate_g:5,fat_g:68};
  const pair=buildMealPairs(rows,r)[0];
  assert.ok(pair.nutrients.calories_kcal<=1100);
  assert.equal(pair.first.quantity,300*pair.first.food.portionScale);
  assert.equal(pair.second.quantity,400*pair.second.food.portionScale);
  assert.match(macroDeviationText(pair.nutrients,r),/carbs over target after this option/);
});

test('protein and calories lead cold-start plans; hard calorie cap holds under conflicting targets',()=>{
  const r={calories_kcal:1100,protein_g:115,carbohydrate_g:5,fat_g:68};
  const plans=buildMealPairs([row('low',300,5,40,5),row('high',300,40,40,5),row('other',300,30,40,5)],r);
  assert.deepEqual(new Set([plans[0].first.candidate_id,plans[0].second.candidate_id]),new Set(['high','other']));
  assert.ok(plans.every(p=>p.nutrients.calories_kcal<=1100));
});

test('deviations include an already exceeded daily target',async()=>{
  const {macroDeviationText}=await import('./coachPlans.js');
  assert.equal(macroDeviationText({protein_g:10,carbohydrate_g:20,fat_g:5},{protein_g:-5,carbohydrate_g:-50,fat_g:-10}),
    '15.0g protein over target after this option; 70.0g carbs over target after this option; 15.0g fat over target after this option');
});
