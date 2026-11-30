const KEY='platecoach.hosted-demo.capability.v1';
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
