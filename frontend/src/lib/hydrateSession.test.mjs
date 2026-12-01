import {test} from 'node:test';
import assert from 'node:assert/strict';
import {hydrateSession} from './hydrateSession.js';
test('partial persisted records hydrate without discarding onboarding or logs',()=>{
  const saved={profile:{name:'Owner'},targets:{calorieTarget:2000},profileComplete:true,meals:[{id:'meal'}]};
  const result=hydrateSession(saved,{profile:{age:''},meals:[],weights:[],workouts:[],customFoods:[]});
  assert.equal(result.profileComplete,true);assert.equal(result.meals[0].id,'meal');
  assert.deepEqual(result.workouts,[]);assert.deepEqual(result.customFoods,[]);
});
