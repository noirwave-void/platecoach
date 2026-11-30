import { useEffect, useState } from "react";
import { createBrowserSession } from "../api/session.ts";
import GoogleSignInButton from './GoogleSignInButton.jsx';
import {oauthCallbackError} from '../lib/accountOnboarding.js';

export const initialAuthCallbackError=oauthCallbackError(location.href);
const provider = createBrowserSession(import.meta.env.VITE_SUPABASE_URL, import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY,import.meta.env.VITE_SUPABASE_GOOGLE_ENABLED==='1');
export {provider as accountProvider};

export default function AccountSession({ children }) {
  const [session, setSession] = useState(null);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!provider) { setReady(true); return; }
    let live = true;
    let changed = false;
    const unsubscribe = provider.subscribe(value => {
      changed = true;
      if (live) { setSession(value); setReady(true); }
    });
    provider.session().then(value => {
      if (live && !changed) setSession(value);
    }).catch(() => { if (live) setError("Your session could not be restored."); })
      .finally(() => { if (live) setReady(true); });
    return () => { live = false; unsubscribe(); };
  }, []);
  if (!provider) return <section className="preference-panel"><h2>Food preferences</h2><p>Account configuration is required. Your usual recommendations are available below.</p></section>;
  if (!ready) return <p role="status">Restoring your account session…</p>;
  if (!session) return <section className="preference-panel"><h2>Sign in for food preferences</h2>
    <GoogleSignInButton provider={provider} onError={setError} disabled={busy} onBusyChange={setBusy}/><div className="auth-divider">or use email</div>
    <form onSubmit={async event => {
      event.preventDefault();
      if(busy)return;
      const form = event.currentTarget;
      const data = new FormData(form);
      setBusy(true); setError("");
      try { await provider.signIn(String(data.get("email")), String(data.get("password"))); }
      catch (error) { setError(error.message); }
      finally { form.elements.namedItem('password').value=''; setBusy(false); }
    }}>
      <label>Email<input type="email" name="email" required autoComplete="username" /></label>
      <label>Password<input type="password" name="password" required autoComplete="current-password" /></label>
      <button className="button" disabled={busy}>Sign in</button>
    </form>{error && <p role="alert">{error}</p>}
  </section>;
  return <div key={session.user.id}>
    {children({ ...provider, getAccessToken: () => provider.getAccessToken(session.user.id) })}
    <button className="button" disabled={busy} onClick={async () => {
      setBusy(true); setError("");
      try { await provider.signOut(); setSession(null); }
      catch { setError("Sign-out could not be completed. Try again."); }
      finally { setBusy(false); }
    }}>Sign out</button>
    {error && <p role="alert">{error}</p>}
  </div>;
}
