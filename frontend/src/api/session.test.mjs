import test from "node:test";
import assert from "node:assert/strict";
import { sessionProvider } from "./session.ts";
import { preferenceClient } from "./preferences.ts";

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
