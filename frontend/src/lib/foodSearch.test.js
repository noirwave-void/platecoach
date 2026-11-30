import {test} from 'node:test';
import assert from 'node:assert/strict';
import {searchFoods} from './foodSearch.js';
test('natural multiword USDA queries ignore punctuation and word order',()=>{
  const banana={id:'sr:173944',name:'Bananas, raw'},chips={id:'b',name:'Banana chips'},rice={id:'c',name:'Rice, white, cooked'};
  assert.deepEqual(searchFoods([banana,chips,rice],' RAW bananas '),[banana]);
  assert.deepEqual(searchFoods([banana,chips,rice],'white rice'),[rice]);
  assert.deepEqual(searchFoods([banana,chips,rice],' , '),[]);
});
test('search includes full descriptions, limits results and never changes source records',()=>{
  const foods=[{id:'a',name:'Truncated…',description:'Lentils, mature seeds, cooked, boiled, without salt'},{id:'b',name:'Lentils, cooked'}];
  assert.deepEqual(searchFoods(foods,'without salt'),[foods[0]]);
  assert.deepEqual(searchFoods(foods,'cooked',1),[foods[0]]);
  assert.equal(foods[0].name,'Truncated…');
});
