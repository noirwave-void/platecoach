const KEY='platecoach.hosted-demo.capability.v1';
export function leaveDemo(destination,storage=globalThis.localStorage,navigate=url=>globalThis.location.assign(url)){
  // Only synthetic keys are discarded. Genuine account storage is never read or changed.
  for(const key of [KEY,'platecoach.presentation.v1'])storage.removeItem(key);
  navigate(destination==='personal'?'/?journey=personal':'/?journey=welcome');
}
export function demoSessionToken(storage=globalThis.localStorage,crypto=globalThis.crypto){
  const saved=storage.getItem(KEY);
  if(saved&&/^[A-Za-z0-9_-]{43}$/.test(saved))return saved;
  const bytes=new Uint8Array(32);crypto.getRandomValues(bytes);
  const token=btoa(String.fromCharCode(...bytes)).replaceAll('+','-').replaceAll('/','_').replace(/=+$/,'');
  storage.setItem(KEY,token);return token;
}
export function demoApiOrigin(value=''){
  if(!value)return '';
  const parsed=new URL(value);
  if(parsed.protocol!=='https:'||parsed.username||parsed.password||parsed.pathname!=='/'||parsed.search||parsed.hash)throw new Error('Hosted demo API must use an explicit HTTPS origin.');
  return parsed.origin;
}
