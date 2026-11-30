import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
import { resolve } from "node:path";
const wait = ms => new Promise(r => setTimeout(r, ms));
const vite = spawn(process.execPath, ["node_modules/vite/bin/vite.js","--host","127.0.0.1","--port","5187","--strictPort"],{cwd:resolve("frontend"),windowsHide:true,stdio:"ignore",env:{...process.env,PLATECOACH_PROXY_TARGET:"http://127.0.0.1:8087",VITE_API_BASE_URL:"/api",VITE_SUPABASE_URL:"http://127.0.0.1:8087",VITE_SUPABASE_PUBLISHABLE_KEY:"sb_publishable_synthetic_fixture"}});
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe",["--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=9337","--user-data-dir="+resolve("data/ml13/browser-"+Date.now()),"about:blank"],{windowsHide:true,stdio:"ignore"});
let ws;
try {
  for(let j=0;j<300;j++){try{await fetch("http://127.0.0.1:5187");await fetch("http://127.0.0.1:9337/json/version");break;}catch{await wait(100);}}
  const tab=await (await fetch("http://127.0.0.1:9337/json/new?http://127.0.0.1:5187",{method:"PUT"})).json();
  ws=new WebSocket(tab.webSocketDebuggerUrl);
  await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j;});
  let id=0;const pending=new Map();
  ws.onmessage=e=>{const r=JSON.parse(e.data);if(r.id){const p=pending.get(r.id);pending.delete(r.id);r.error?p.reject(Error(JSON.stringify(r.error))):p.resolve(r.result);}};
  const send=(method,params={})=>new Promise((resolve,reject)=>{const key=++id;pending.set(key,{resolve,reject});ws.send(JSON.stringify({id:key,method,params}));});
  const evaluate=async expression=>{const r=await send("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.text);return r.result.value;};
  const until=async expression=>{for(let j=0;j<150;j++){if(await evaluate(expression))return;await wait(100);}throw Error("Browser assertion timed out: "+expression);};
  await until("!!document.querySelector('#root')");
  await evaluate("localStorage.setItem('platecoach.local.prototype.v2',JSON.stringify({profileComplete:true}));location.reload()");
  await until("[...document.querySelectorAll('button')].some(b=>b.textContent.trim()==='Coach')");
  await evaluate("[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Coach').click()");
  await until("!!document.querySelector('input[name=email]')");
  await evaluate("document.querySelector('input[name=email]').value='fixture@example.test';document.querySelector('input[name=password]').value='synthetic-password';document.querySelector('.preference-panel form').requestSubmit()");
  await until("document.querySelector('.preference-panel').textContent.includes('4 preference choices learned')");
  await evaluate("const key=Object.keys(localStorage).find(k=>k.endsWith('-auth-token'));const stored=JSON.parse(localStorage.getItem(key));stored.expires_at=1;localStorage.setItem(key,JSON.stringify(stored));location.reload()");
  await until("[...document.querySelectorAll('button')].some(b=>b.textContent.trim()==='Coach')");
  await evaluate("[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Coach').click()");
  await until("document.querySelector('.preference-panel')?.textContent.includes('4 preference choices learned')");
  await evaluate("document.querySelector('.preference-panel input[type=checkbox]').click()");
  const click=async label=>{await evaluate("[...document.querySelectorAll('.preference-panel button')].find(b=>b.textContent.trim()==="+JSON.stringify(label)+").click()");await until("![...document.querySelectorAll('.preference-panel button')].some(b=>b.disabled && b.textContent.trim()==='Refresh choices')");};
  await click("Initialize preferences");
  await until("!!document.querySelector('.preference-option')");
  await evaluate("[...document.querySelectorAll('.preference-option')].find(b=>b.textContent.includes('Synthetic rice')).click()");
  await until("document.querySelector('.preference-panel').textContent.includes('5 preference choices learned')");
  for(const label of ["Neither","No preference","Skip"])await click(label);
  await click("Reset preferences");
  await until("document.querySelector('.preference-panel').textContent.includes('0 preference choices learned')");
  await click("Withdraw consent");
  await until("document.querySelector('.preference-panel').textContent.includes('Usual deterministic recommendations')");
  await send("Emulation.setDeviceMetricsOverride",{width:390,height:844,deviceScaleFactor:1,mobile:true});
  await evaluate("document.querySelector('.preference-panel').scrollIntoView()");
  if(!await evaluate("document.documentElement.scrollWidth<=window.innerWidth"))throw Error("Mobile overflow");
  writeFileSync((process.env.PLATECOACH_INTEGRATION_EVIDENCE || "data/ml13")+"/mobile.png",Buffer.from((await send("Page.captureScreenshot",{format:"png"})).data,"base64"));
  await evaluate("[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Sign out').click()");
  await until("!!document.querySelector('input[name=email]')");
  console.log("BROWSER_UI_AUTH_LEARNING_RESET_WITHDRAW_MOBILE_PASSED");
} finally {
  ws?.close();chrome.kill();vite.kill();
}

process.exit(0);
