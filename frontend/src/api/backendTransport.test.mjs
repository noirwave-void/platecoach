import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createBackendTransport,createAccountRequest} from './backendTransport.js';
test('concurrent hydration reads share only the same captured account request',async()=>{
  let calls=0,release;
  const pending=new Promise(resolve=>{release=resolve;});
  const request=createAccountRequest(async()=>{calls++;await pending;return {};},{getAccessToken:async()=> 'token'},'account-a');
  const first=request('session'),second=request('session');
  await new Promise(resolve=>setTimeout(resolve,0));assert.equal(calls,1);
  release();await Promise.all([first,second]);await request('session');assert.equal(calls,2);
});
test('cold startup is shared, bounded, then safe reads retry transient gateway failures',async()=>{
  let health=0,reads=0;const waits=[];
  const client=createBackendTransport('https://backend.example',{wait:async ms=>waits.push(ms),fetchImpl:async url=>{
    if(url.endsWith('/health/live'))return ++health===1?new Response('',{status:503}):new Response('{"status":"ok"}');
    return ++reads===1?new Response('',{status:502}):new Response('{}');
  }});
  const responses=await Promise.all([client.send('/catalogue'),client.send('/session')]);
  assert.equal(health,2);assert.equal(reads,3);assert.ok(responses.every(r=>r.ok));assert.equal(waits.length,2);
});
test('writes are never automatically replayed after an ambiguous failure',async()=>{
  let writes=0;const client=createBackendTransport('',{wait:async()=>{},fetchImpl:async()=>{writes++;throw new Error('connection lost');}});
  await assert.rejects(client.send('/feedback',{method:'POST'}));assert.equal(writes,1);
});
test('startup retries stop at six and a manual retry can recover',async()=>{
  let calls=0,up=false;const client=createBackendTransport('https://backend.example',{wait:async()=>{},fetchImpl:async()=>{calls++;return up?new Response('{"status":"ok"}'):new Response('',{status:503});}});
  await assert.rejects(client.warm(),/still starting/);assert.equal(calls,6);up=true;await client.warm();assert.equal(calls,7);
});
test('personal requests require the current token for the captured account; no demo fallback',async()=>{
  let current='a',calls=0;
  const request=createAccountRequest(async(_,options)=>{calls++;return options;},{getAccessToken:async id=>id===current?'verified-token':null},'a');
  const options=await request('session');assert.equal(options.headers.Authorization,'Bearer verified-token');assert.equal(options.headers['X-PlateCoach-Demo'],'personal-temporary');
  current='b';await assert.rejects(request('session'),/session ended/);assert.equal(calls,1);
});
