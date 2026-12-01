// Warm only on demand, not a paid keep-alive or background polling service.
export function createAccountRequest(send,provider,userId){
  const reads=new Map();
  return async(path,options={})=>{
    const token=await provider.getAccessToken(userId);
    if(!token)throw new Error('Your account session ended. Sign in again.');
    const perform=()=>send(path,{...options,headers:{...options.headers,'X-PlateCoach-Demo':'personal-temporary',Authorization:`Bearer ${token}`}});
    if(options.method&&options.method!=='GET')return perform();
    if(!reads.has(path))reads.set(path,Promise.resolve().then(perform).finally(()=>reads.delete(path)));
    return reads.get(path);
  };
}
export function createBackendTransport(origin,{fetchImpl=(...args)=>fetch(...args),wait=ms=>new Promise(resolve=>setTimeout(resolve,ms))}={}){
  let warming=null;
  async function warm(){
    if(!origin)return;
    if(!warming)warming=(async()=>{
      for(let attempt=0;attempt<6;attempt++){
        try{const response=await fetchImpl(`${origin}/health/live`,{signal:AbortSignal.timeout(15000)});
          if(response.ok&&(await response.json()).status==='ok')return;
          if(response.status>=400&&response.status<500)break;
        }catch{/* A sleeping free instance may not answer its first connection. */}
        if(attempt<5)await wait(Math.min(1000*2**attempt,5000));
      }
      throw new Error('The free backend is still starting or unavailable. Please retry in a moment. Your current page has been kept.');
    })().catch(error=>{warming=null;throw error;});
    return warming;
  }
  async function send(url,options={}){
    await warm();
    const safeRead=!options.method||options.method==='GET';
    for(let attempt=0;attempt<(safeRead?3:1);attempt++){
      try{const response=await fetchImpl(url,{...options,signal:options.signal||AbortSignal.timeout(45000)});
        if(!safeRead||![502,503,504].includes(response.status)||attempt===2)return response;
      }catch(error){if(!safeRead||attempt===2)throw error;}
      await wait(1000*(attempt+1));
    }
  }
  return {warm,send};
}
