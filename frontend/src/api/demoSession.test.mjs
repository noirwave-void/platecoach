import {test} from 'node:test';
import assert from 'node:assert/strict';
import {demoSessionToken,demoApiOrigin,leaveDemo} from './demoSession.js';
import {freshOnboarding,validateOnboardingDetails} from '../lib/accountOnboarding.js';
function storage(){const data=new Map();return {getItem:k=>data.get(k),setItem:(k,v)=>data.set(k,v),removeItem:k=>data.delete(k)};}
test('isolated 256-bit demo capabilities persist across repeated calls and differ between browser stores',()=>{
  const a=storage(),b=storage(),token=demoSessionToken(a);
  assert.match(token,/^[A-Za-z0-9_-]{43}$/);assert.equal(demoSessionToken(a),token);
  assert.notEqual(demoSessionToken(b),token);
});
test('API origin allows only a public HTTPS origin without credentials or paths',()=>{
  assert.equal(demoApiOrigin(''),'');assert.equal(demoApiOrigin('https://platecoach-api.onrender.com/'),'https://platecoach-api.onrender.com');
  for(const value of ['http://example.com','https://u:secret@example.com','https://example.com/private','https://example.com/?secret=x'])assert.throws(()=>demoApiOrigin(value));
});
for(const destination of ['welcome','personal'])test(`leaving demo for ${destination} discards sample capability without touching genuine account data`,()=>{
 const data=storage();const old=demoSessionToken(data);
 data.setItem('platecoach.presentation.v1',JSON.stringify({meals:['sample'],weights:['sample'],workouts:['sample'],targets:{calorieTarget:999},model:['sample']}));
 data.setItem('sb-genuine-auth','preserve');data.setItem('platecoach.account.profile.user-a','preserve');
 let target;leaveDemo(destination,data,url=>{target=url;assert.equal(data.getItem('platecoach.presentation.v1'),undefined);});
 assert.equal(target,destination==='personal'?'/?journey=personal':'/?journey=welcome');
 assert.notEqual(demoSessionToken(data),old);
 assert.equal(data.getItem('sb-genuine-auth'),'preserve');assert.equal(data.getItem('platecoach.account.profile.user-a'),'preserve');
});
test('new personal onboarding has no inherited sample profile, goals, logs or learned preferences',()=>{
 const first=freshOnboarding();first.profile.name='Sample Alex';first.targets={calorieTarget:999};
 const next=freshOnboarding();assert.equal(next.profile.name,'');assert.equal(next.profile.age,'');assert.equal(next.profile.weightKg,'');
 assert.equal(next.goalId,'');assert.equal(next.activityId,'');assert.equal(next.targets,null);
 for(const key of ['meals','weights','workouts','coachFeedback','model','synthetic'])assert.equal(Object.hasOwn(next,key),false);
});
test('onboarding rejects missing measurements and out-of-range adult values before advancing',()=>{
 assert.throws(()=>validateOnboardingDetails(freshOnboarding().profile),/Select the sex/);
 const valid={sex:'female',age:'28',heightCm:'168',weightKg:'68'};
 assert.doesNotThrow(()=>validateOnboardingDetails(valid));
 for(const overrides of [{age:''},{age:17},{heightCm:0},{weightKg:'Infinity'},{sex:'unknown'}])assert.throws(()=>validateOnboardingDetails({...valid,...overrides}));
});
