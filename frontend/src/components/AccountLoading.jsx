import {useEffect,useState} from 'react';
import {BrandMark} from './PrototypeShell.jsx';

export default function AccountLoading({error='',onRetry,onSignOut}){
  const [slow,setSlow]=useState(false);
  useEffect(()=>{const timer=setTimeout(()=>setSlow(true),12000);return()=>clearTimeout(timer);},[]);
  return <div className="prototype-app account-loading" aria-busy={!error}>
    <header><BrandMark/><a className="journey-back" href="/?journey=welcome">Welcome</a></header>
    <main><p className="eyebrow">YOUR DAILY OVERVIEW</p><h1>Making room for your day.</h1>
      <p role={error?'alert':'status'}>{error||(slow?'The server is waking up. Your saved account will appear here shortly.':'Restoring your goals and daily progress…')}</p>
      {!error&&<div className="account-loading-grid" aria-hidden="true"><div className="account-placeholder account-placeholder--wide"/><div className="account-placeholder"/><div className="account-placeholder"/><div className="account-placeholder account-placeholder--wide"/></div>}
      {error&&onRetry&&<button className="button button--primary" onClick={onRetry}>Try again</button>}
      {(error||slow)&&onSignOut&&<button className="button button--outline" onClick={onSignOut}>Sign out</button>}
    </main>
  </div>;
}
