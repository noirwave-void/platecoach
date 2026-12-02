import AccountLoading from './AccountLoading.jsx';
import {useEffect,useMemo,useRef,useState} from 'react';
import {accountProvider,initialAuthCallbackError} from './AccountSession.jsx';
import {BrandMark} from './PrototypeShell.jsx';
import GoogleSignInButton from './GoogleSignInButton.jsx';
import {accountRequest,warmBackend} from '../api/demo.js';
import {oauthCallbackError,clearAuthCallback} from '../lib/accountOnboarding.js';

export default function PersonalJourney({children}){
  const [session,setSession]=useState(null),[ready,setReady]=useState(false);
  const [register,setRegister]=useState(true),[busy,setBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState('');
  const locked=useRef(false);
  useEffect(()=>{
    warmBackend().catch(()=>{});
    let live=true,changed=false;
    const callbackError=initialAuthCallbackError||oauthCallbackError(location.href);
    if(callbackError)setError(callbackError);
    if(!accountProvider){setReady(true);return;}
    const unsubscribe=accountProvider.subscribe(value=>{changed=true;if(live){setSession(value);setReady(true);}});
    accountProvider.session().then(value=>{if(live&&!changed)setSession(value);}).catch(()=>{
      if(live)setError('Your sign-in link expired or the session could not be restored. Please sign in again.');
    }).finally(()=>{if(live){clearAuthCallback();setReady(true);}});
    return()=>{live=false;unsubscribe();};
  },[]);
  const userId=session?.user.id;
  const request=useMemo(()=>userId?accountRequest(accountProvider,userId):null,[userId]);
  async function signOut(){
    if(locked.current)return;locked.current=true;setBusy(true);setError('');
    try{await accountProvider.signOut();setSession(null);location.assign('/?journey=welcome');}
    catch{setError('Sign-out could not be completed. Try again.');}finally{locked.current=false;setBusy(false);}
  }
  if(!ready)return <AccountLoading/>;
  if(session)return <>{error&&<p className="demo-error" role="alert">{error}</p>}{children({userId,request,signOut,signingOut:busy})}</>;
  return <div className="prototype-app personal-entry"><main className="personal-entry-card"><a href="/?journey=welcome" className="journey-back">← Welcome & sample week</a><BrandMark/><p className="eyebrow">YOUR OWN JOURNEY</p><h1>{register?'Create your account.':'Welcome back.'}</h1><p>{register?'A fresh start with your own goals. Sample meals, workouts and learned preferences stay in the demo.':'Sign in to return to your own dashboard.'}</p>
    <GoogleSignInButton provider={accountProvider} onError={setError} disabled={busy} onBusyChange={setBusy}/><div className="auth-divider">or continue with email</div>
    <form onSubmit={async event=>{
      event.preventDefault();if(locked.current||busy)return;locked.current=true;setBusy(true);setError('');setNotice('');
      const form=event.currentTarget,values=new FormData(form);
      try{
        if(!accountProvider)throw new Error('Account sign-in is unavailable on this deployment. Please try again later.');
        const email=String(values.get('email')).trim(),password=String(values.get('password'));
        if(register){const result=await accountProvider.signUp(email,password,`${location.origin}/?journey=personal`);if(result.needsConfirmation)setNotice('Check your email to confirm your account, then return here to sign in.');}
        else await accountProvider.signIn(email,password);
      }catch(error){setError(error.message);}finally{form.elements.namedItem('password').value='';locked.current=false;setBusy(false);}
    }}><label className="field"><span>Email</span><input name="email" type="email" required autoComplete="email"/></label><label className="field"><span>Password</span><input name="password" type="password" minLength={register?12:undefined} required autoComplete={register?'new-password':'current-password'}/></label>{register&&<p className="panel-note">Use at least 12 characters. Email confirmation may be required.</p>}<button className="button button--primary" disabled={busy}>{busy?'Please wait…':register?'Create account & continue':'Sign in'}</button></form>
    {error&&<p className="form-error" role="alert">{error}</p>}{notice&&<p role="status">{notice}</p>}
    <button className="text-action" disabled={busy} onClick={()=>{setRegister(!register);setError('');setNotice('');}}>{register?'Already have an account? Sign in':'New to PlateCoach? Create account'}</button>
    <p className="personal-boundary">Supabase secures your identity. Your account is separate from the temporary sample week. Your first sign-in opens fresh onboarding. Personal ML collection is disabled; try learning with synthetic data in the sample week.</p>
  </main></div>;
}
