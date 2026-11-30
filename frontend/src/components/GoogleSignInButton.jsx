import {useRef,useState} from 'react';
export default function GoogleSignInButton({provider,onError,disabled=false,onBusyChange=()=>{}}){
  const lock=useRef(false);const [busy,setBusy]=useState(false);
  return <button type="button" className="google-sign-in" disabled={disabled||busy} onClick={async()=>{
    if(lock.current||disabled)return;lock.current=true;setBusy(true);onBusyChange(true);onError('');
    try{if(!provider)throw new Error('Account sign-in is not configured. Try again later.');await provider.signInWithGoogle(`${location.origin}/?journey=personal`);}
    catch(error){onError(error.message);}finally{lock.current=false;setBusy(false);onBusyChange(false);}
  }}><svg aria-hidden="true" width="20" height="20" viewBox="0 0 48 48"><path fill="#4285F4" d="M43.6 24.5c0-1.5-.1-2.9-.4-4.3H24v8.2h11a9.4 9.4 0 0 1-4.1 6.2v5.2h6.7c3.9-3.6 6-8.9 6-15.3Z"/><path fill="#34A853" d="M24 44c5.5 0 10.1-1.8 13.5-4.9l-6.7-5.2c-1.8 1.2-4.1 1.9-6.8 1.9-5.3 0-9.8-3.6-11.4-8.5H5.7v5.3A20.4 20.4 0 0 0 24 44Z"/><path fill="#FBBC05" d="M12.6 27.3a12 12 0 0 1 0-7.5v-5.3H5.7a20.3 20.3 0 0 0 0 18.1l6.9-5.3Z"/><path fill="#EA4335" d="M24 11.3c3 0 5.7 1 7.8 3l5.8-5.8A19.6 19.6 0 0 0 24 3 20.4 20.4 0 0 0 5.7 14.5l6.9 5.3C14.2 14.9 18.7 11.3 24 11.3Z"/></svg>{busy?'Opening Google…':'Continue with Google'}</button>;
}
