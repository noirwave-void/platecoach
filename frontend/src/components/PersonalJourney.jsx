import {useState} from 'react';
import {accountProvider} from './AccountSession.jsx';
import {SetupFlow,BrandMark} from './PrototypeShell.jsx';
import {calculateDailyTargets} from '../lib/calculator.js';
import {ACTIVITY_OPTIONS} from '../data/options.js';
import {freshOnboarding} from '../lib/accountOnboarding.js';

export default function PersonalJourney(){
  const [draft,setDraft]=useState(freshOnboarding);
  const [stage,setStage]=useState('account');
  const [step,setStep]=useState(1);
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState('');
  const [receipt,setReceipt]=useState(null);
  function update(field,value){setError('');setDraft(current=>Object.hasOwn(current.profile,field)?{...current,profile:{...current.profile,[field]:value}}:{...current,[field]:value});}
  function finish(withTarget){
    try{
      const targets=withTarget?calculateDailyTargets({...draft.profile,activityFactor:ACTIVITY_OPTIONS.find(a=>a.id===draft.activityId)?.factor,goal:draft.goalId}):null;
      setDraft(current=>({...current,targets}));setStage(receipt?'complete':'account');setError('');
    }catch(e){setError(e.message);}
  }
  if(stage==='onboarding')return <div className="prototype-app personal-journey"><header className="journey-topbar"><a href="/?journey=welcome">← Welcome</a><span>Your fresh onboarding · no sample data</span></header><SetupFlow personal step={step} draft={{...draft.profile,...draft}} onChange={update} onStep={value=>{setStep(value);setError('');}} onFinish={()=>finish(true)} onSkip={()=>finish(false)} onCancel={()=>setStage('account')} error={error}/></div>;
  return <div className="prototype-app personal-entry"><main className="personal-entry-card"><a href="/?journey=welcome" className="journey-back">← Welcome</a><BrandMark/><p className="eyebrow">YOUR OWN JOURNEY</p><h1>{receipt?'A fresh start.':'Create your account.'}</h1><p>Start with your own goals. Sample meals, workouts and learned preferences stay out of your account.</p>
    {receipt?<><p role="status">{receipt.needsConfirmation?'Check your email to confirm your account.':'Your account was created.'}</p><button className="button button--primary" onClick={()=>{setStage('onboarding');setStep(1);}}>Set up my goals</button></>:<form onSubmit={async e=>{
      e.preventDefault();if(busy)return;setBusy(true);setError('');const form=e.currentTarget;const values=new FormData(form);
      try{if(!accountProvider)throw new Error('Account registration is unavailable on this deployment. You can prepare a fresh onboarding draft below.');
        const result=await accountProvider.signUp(String(values.get('email')).trim(),String(values.get('password')),`${location.origin}/?journey=personal`);
        setReceipt(result);setStage('onboarding');setStep(1);
      }catch(e){setError(e.message);}finally{form.reset();setBusy(false);}
    }}><label className="field"><span>Email</span><input name="email" type="email" required autoComplete="email"/></label><label className="field"><span>Password</span><input name="password" type="password" minLength={12} required autoComplete="new-password"/></label><p className="panel-note">Use at least 12 characters. Email confirmation may be required.</p><button className="button button--primary" disabled={busy}>{busy?'Creating account…':'Create account & continue'}</button></form>}
    {error&&<p className="form-error" role="alert">{error}</p>}
    {!receipt&&<button className="button button--outline" onClick={()=>{setStage('onboarding');setStep(1);setError('');}}>Set up my goals first</button>}
    {draft.targets&&<section className="personal-targets" aria-label="Fresh onboarding targets"><strong>{Math.round(draft.targets.calorieTarget).toLocaleString()} kcal / day</strong><p>Protein {Math.round(draft.targets.proteinG)}g · Carbs {Math.round(draft.targets.carbohydrateG)}g · Fat {Math.round(draft.targets.fatG)}g</p><span>Calculated from your fresh draft. No sample history or ML preferences.</span></section>}
    <p className="personal-boundary">Account identity uses Supabase Auth. Personal tracking is not connected to this presentation backend; onboarding details remain an unsaved draft in this page. Nothing is sent to the demo session or imported into an account.</p>
  </main></div>;
}
