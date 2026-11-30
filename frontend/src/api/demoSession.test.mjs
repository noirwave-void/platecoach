import {test} from 'node:test';
import assert from 'node:assert/strict';
import {demoSessionToken,demoApiOrigin} from './demoSession.js';
function storage(){const data=new Map();return {getItem:k=>data.get(k),setItem:(k,v)=>data.set(k,v)};}
test('isolated 256-bit demo capabilities persist across repeated calls and differ between browser stores',()=>{
  const a=storage(),b=storage(),token=demoSessionToken(a);
  assert.match(token,/^[A-Za-z0-9_-]{43}$/);assert.equal(demoSessionToken(a),token);
  assert.notEqual(demoSessionToken(b),token);
});
test('API origin allows only a public HTTPS origin without credentials or paths',()=>{
  assert.equal(demoApiOrigin(''),'');assert.equal(demoApiOrigin('https://platecoach-api.onrender.com/'),'https://platecoach-api.onrender.com');
  for(const value of ['http://example.com','https://u:secret@example.com','https://example.com/private','https://example.com/?secret=x'])assert.throws(()=>demoApiOrigin(value));
});
