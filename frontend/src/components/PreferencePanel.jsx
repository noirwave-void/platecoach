import { useEffect, useRef, useState } from "react";
import { preferenceClient } from "../api/preferences.ts";

export default function PreferencePanel({ date, sessionProvider }) {
  const api = useRef(preferenceClient(sessionProvider.getAccessToken, import.meta.env.VITE_DEMO_API_ORIGIN || import.meta.env.VITE_API_BASE_URL || "/api"));
  const [status, setStatus] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [consent, setConsent] = useState(false);
  const [initialized, setInitialized] = useState(false);
  const [continued,setContinued]=useState(false);
  const locked=useRef(false);
  useEffect(() => { act(refresh); }, [date]);

  async function act(operation) {
    if(locked.current)return;
    locked.current=true;
    setBusy(true); setError("");
    try { await operation(); }
    catch (e) {
      setError(e.status === 401 ? "Your session could not be verified. Sign out and sign in again." :
        e.status === 403 ? "Experimental access requires approved consent and enrollment." :
        e.status === 409 ? "This choice expired or changed. Refresh choices." :
        "Preferences are unavailable. Your usual recommendations are available below.");
      if (e.status === 401) { setStatus(null); setResult(null); }
    } finally { locked.current=false;setBusy(false); }
  }
  async function refresh() {
    setResult(null);
    const nextStatus = await api.current.status();
    const next = await api.current.recommendations(date);
    setStatus(nextStatus); setInitialized(Boolean(nextStatus.consent_accepted));setConsent(Boolean(nextStatus.consent_accepted)); setResult(next);
  }
  async function answer(outcome) {
    await api.current.feedback(result.presentation.id, outcome);
    setResult(null);
    await refresh();
  }
  const presentation = result?.presentation;
  return <section className="preference-panel" aria-labelledby="preferences-heading">
    <h2 id="preferences-heading">Food preferences</h2>
    <p>Optional experimental personalization learns from your own choices.</p>
    <>
      <p role="status">{result?.mode === "experimental_beta" && !result?.fallback ? "Experimental personalized ranking" :
        result?.mode === "shadow" ? "Experimental scoring · usual ranking displayed" :
        "Usual deterministic recommendations"} · {status?.directional_support || 0} preference choices learned</p>
      <details><summary>How your choices are used</summary><p>Your choices update only your individual food preference model. You can skip, reset learning, or withdraw consent. Nutrition and dietary eligibility are checked before learned ranking. Synthetic test-account choices do not establish real-world effectiveness.</p></details>
      <label><input type="checkbox" checked={consent} onChange={e => setConsent(e.target.checked)} /> I agree to save my choices for individual food personalization. I can skip, reset or withdraw.</label>
      <div className="preference-actions">
        <button className="button" disabled={busy || !consent || !status?.authorized} onClick={() => act(async () => { await api.current.initialize(); await refresh(); })}>Initialize preferences</button>
        <button className="button" disabled={busy} onClick={() => act(refresh)}>Refresh choices</button>
        <button className="button" disabled={busy} onClick={() => act(async () => { await api.current.reset(); setResult(null); await refresh(); })}>Reset preferences</button>
        <button className="button" disabled={busy} onClick={() => act(async () => { await api.current.withdraw(); setConsent(false); setResult(null); await refresh(); })}>Withdraw consent</button>

      </div>
      {initialized&&<p role="status">{Math.min(status?.responses||0,3)} of 3 initial questions completed</p>}
      {initialized&&(status?.responses||0)>=3&&!continued&&<button className="button" onClick={()=>setContinued(true)}>Continue personalizing (optional)</button>}
      {consent && initialized && presentation && ((status?.responses||0)<3||continued) && <fieldset disabled={busy}>
        <legend>Which would you prefer for lunch?</legend>
        <div className="preference-options">
          {["a", "b"].map(side => <button className="preference-option" key={side} onClick={() => act(() => answer("prefer_" + side))}>
            <strong>{presentation[side].name}</strong>
            <span>{presentation[side].quantity} {presentation[side].unit}</span>
            <span>{Object.entries(presentation[side].nutrients).map(([key, value]) => key.replaceAll("_", " ") + " " + Number(value).toFixed(1)).join(" · ")}</span>
            <span>Prefer {side.toUpperCase()}</span>
          </button>)}
        </div>
        <div className="preference-actions">
          {[["neither", "Neither"], ["no_preference", "No preference"], ["skipped", "Skip"]].map(([value, label]) => <button className="button" key={value} onClick={() => act(() => answer(value))}>{label}</button>)}
        </div>
      </fieldset>}
      {result?.recommendations?.length > 0 && <ol>{result.recommendations.slice(0, 5).map(row => <li key={row.candidate_id}>{row.display_name || row.candidate_id}</li>)}</ol>}
    </>
    {error && <p role="alert">{error}</p>}
  </section>;
}
