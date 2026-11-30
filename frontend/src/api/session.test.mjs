import test from "node:test";
import assert from "node:assert/strict";
import { sessionProvider,authError } from "./session.ts";
import {oauthCallbackError} from '../lib/accountOnboarding.js';
import { preferenceClient } from "./preferences.ts";

test('Google uses PKCE-compatible exact personal callback and minimum identity scopes',async()=>{
 let payload;const provider=sessionProvider({signInWithOAuth:async value=>{payload=value;return {error:null};}});
 await provider.signInWithGoogle('https://platecoach-43c2.vercel.app/?journey=personal');
 assert.deepEqual(payload,{provider:'google',options:{redirectTo:'https://platecoach-43c2.vercel.app/?journey=personal',scopes:'openid email profile'}});
 for(const url of ['javascript:alert(1)','https://a.example/?next=https://other.example','https://u:p@a.example/?journey=personal','http://a.example/?journey=personal'])await assert.rejects(provider.signInWithGoogle(url));
});
test('unconfigured Google gives actionable error without redirecting',async()=>{
 let called=false;const provider=sessionProvider({signInWithOAuth:async()=>{called=true;}},{googleEnabled:false});
 await assert.rejects(provider.signInWithGoogle('https://platecoach-43c2.vercel.app/?journey=personal'),/awaiting owner configuration/);assert.equal(called,false);
});
test('Auth errors are specific and raw server/callback text is never displayed',()=>{
 assert.match(authError({code:'email_not_confirmed'}),/Confirm your email/);
 assert.match(authError({code:'user_already_exists'}),/already exists/);
 assert.match(authError({code:'over_email_send_rate_limit'}),/email service limit/);
 assert.match(authError({code:'invalid_credentials'}),/incorrect/);
 assert.equal(oauthCallbackError('https://app.example/?error=access_denied&error_description=secret-token'),'Google sign-in was cancelled or access was denied. Try again or use email.');
 assert.ok(!oauthCallbackError('https://app.example/#error=unknown&error_description=secret-token').includes('secret-token'));
});
test('sign-out is local to this browser and surfaces failure',async()=>{
 let options;const provider=sessionProvider({signOut:async value=>{options=value;return {error:null};}});
 await provider.signOut();assert.deepEqual(options,{scope:'local'});
 await assert.rejects(sessionProvider({signOut:async()=>({error:new Error('private details')})}).signOut(),/could not be completed/);
});

test('account creation sends only explicit account credentials and redirect, never demo data',async()=>{
 let submitted;const provider=sessionProvider({signUp:async payload=>{submitted=payload;return {data:{session:null},error:null};}});
 assert.deepEqual(await provider.signUp('new@example.test','private-fixture-password','https://platecoach.example/?journey=personal'),{userId:null,needsConfirmation:true});
 assert.deepEqual(Object.keys(submitted).sort(),['email','options','password']);
 assert.deepEqual(submitted.options,{emailRedirectTo:'https://platecoach.example/?journey=personal'});
});

test("every preference call uses the current refreshed session token", async () => {
  let token = "before-refresh";
  const auth = { getSession: async () => ({data:{session:{access_token:token}},error:null}) };
  const provider = sessionProvider(auth);
  const seen = [];
  const api = preferenceClient(provider.getAccessToken, "/api", async (_,init) => {
    seen.push(init.headers.get("Authorization"));
    return new Response("{}", {status:200});
  });
  await api.status(); token="after-refresh"; await api.status();
  assert.deepEqual(seen,["Bearer before-refresh","Bearer after-refresh"]);
});
test("invalid refresh fails closed and session listeners unsubscribe", async () => {
  let stopped=false, listener;
  const provider=sessionProvider({
    getSession:async () => ({data:{session:null},error:new Error("invalid refresh")}),
    onAuthStateChange:callback => { listener=callback; return {data:{subscription:{unsubscribe:() => { stopped=true; }}}}; },
  });
  assert.equal(await provider.getAccessToken(),null);
  let observed="unchanged";
  const stop=provider.subscribe(value => {observed=value;});
  listener("SIGNED_OUT",null);
  assert.equal(observed,null); stop(); assert.equal(stopped,true);
});
test("missing preference storage keeps deterministic catalogue contract usable", async () => {
  const api=preferenceClient(async()=>"token","/api",async path => path.endsWith("/model")
    ? new Response("{}",{status:503})
    : new Response(JSON.stringify({items:[{candidate_id:"source-1",food:{name:"Source food"}}]})));
  assert.equal((await api.status()).mode,"disabled");
  assert.equal((await api.recommendations("2026-11-29")).recommendations[0].display_name,"Source food");
});
test("pending user-scoped actions cannot acquire another account token", async () => {
  let session={user:{id:"user-a"},access_token:"token-a"};
  const provider=sessionProvider({getSession:async()=>({data:{session},error:null})});
  const tokenForA=()=>provider.getAccessToken("user-a");
  assert.equal(await tokenForA(),"token-a");
  session={user:{id:"user-b"},access_token:"token-b"};
  assert.equal(await tokenForA(),null);
  assert.equal(await provider.getAccessToken("user-b"),"token-b");
});
