import {test} from 'node:test';
import assert from 'node:assert/strict';
import {buildMealPairs} from './coachPlans.js';
const row = (id, kcal, p, c, f) => ({candidate_id:id, quantity:300, nutrients:{calories_kcal:kcal, protein_g:p, carbohydrate_g:c, fat_g:f}, food:{id}});
test('pair portions grow within every remaining limit and scale logged ingredients consistently', () => {
  const plans = buildMealPairs([row('a',300,20,40,5),row('b',300,20,40,5)], {calories_kcal:1000,protein_g:70,carbohydrate_g:160,fat_g:30});
  assert.equal(plans.length,1);assert.equal(plans[0].nutrients.calories_kcal,900);
  assert.equal(plans[0].first.food.portionScale,1.5);assert.equal(plans[0].first.quantity,450);
});
test('fat ceiling shrinks both portions; impossible pairs are excluded rather than breaking limits', () => {
  const rows=[row('a',300,20,40,10),row('b',300,20,40,10)];
  const remaining={calories_kcal:1000,protein_g:70,carbohydrate_g:160,fat_g:12};
  const pair=buildMealPairs(rows,remaining)[0];assert.equal(pair.scale,.6);assert.equal(pair.nutrients.fat_g,12);
  assert.deepEqual(buildMealPairs(rows,{...remaining,fat_g:9}),[]);
});
test('unknown targets do not force eating and all generated portions stay bounded at different selected scales', () => {
  for(const scale of [.5,.75,1,1.25,1.5]) {
    const plans=buildMealPairs([row('a',150,10,20,5),row('b',150,10,20,5)],{},scale);
    assert.ok(plans[0].scale>=.5&&plans[0].scale<=1.5);
    assert.equal(plans[0].coverage,0);
  }
});
