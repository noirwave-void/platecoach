import { useEffect, useState } from "react";
import { demoRequest } from "../api/demo.js";
import { Icon, DishArt } from "./PrototypeShell.jsx";

export default function DemoCoach({date,revision,onLogFood,flush}) {
  const [result,setResult]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState("");
  const [previous,setPrevious]=useState([]);
  async function refresh() {
    await flush();
    const next=await demoRequest("coach",{method:"POST",body:JSON.stringify({local_date:date})});
    setResult(next);return next;
  }
  async function act(operation) {setBusy(true);setError("");try{await operation();}catch(e){setError(e.message);}finally{setBusy(false);}}
  useEffect(()=>{act(refresh);},[date,revision]);
  async function choose(outcome) {
    setPrevious((result?.recommendations||[]).map(r=>r.candidate_id));
    await demoRequest("feedback",{method:"POST",body:JSON.stringify({presentation_id:result.presentation.id,outcome})});
    await refresh();
  }
  const learning=result?.learning,learned=learning?.choices>=3;
  return <div className="screen-stack demo-coach">
    <section className="screen-heading"><div><p className="eyebrow">YOUR PERSONAL FOOD SIGNAL</p><h1>A coach that learns your taste.</h1><p>Nutrition sets the boundaries. Your choices teach the model what you enjoy.</p></div><span className="demo-pill">SYNTHETIC DEMO SESSION</span></section>
    <section className="learning-summary">
      <div><span className="learning-orb"><Icon name="sparkle" size={30}/></span><div><p className="eyebrow">{learned?"INDIVIDUAL MODEL ACTIVE":"LEARNING YOUR PREFERENCES"}</p><h2>{learned?"Your taste is shaping the order.":"A few choices make it personal."}</h2><p>{learned?"Ranking now uses real learned preference scores after nutrition filtering.":"Make at least 3 choices to move from the nutrition baseline to learned ranking."}</p></div></div>
      <div className="learning-stats"><span><strong>{learning?.choices||0}</strong>choices learned</span><span><strong>v{learning?.version||0}</strong>saved model</span><span><strong>{learned?"ML":"Start"}</strong>{learned?"personal ranking":"nutrition baseline"}</span></div>
    </section>
    {error&&<div className="demo-error" role="alert">{error}<button className="text-action" onClick={()=>act(refresh)}>Try again</button></div>}
    {!result&&busy&&<div className="coach-loading" role="status">Preparing your food choices…</div>}
    {result?.presentation&&<section className="choice-lab" aria-busy={busy}>
      <div className="section-title"><div><p className="eyebrow">TELL YOUR COACH</p><h2>Which sounds better right now?</h2></div><span className="choice-step">{Math.min(learning?.choices||0,3)} / 3 to personalize</span></div>
      <div className="taste-pair">{["a","b"].map((side,i)=>{const card=result.presentation[side];return <button disabled={busy} className="taste-card" key={side} onClick={()=>act(()=>choose("prefer_"+side))}><div className={`taste-art taste-art--${side}`}><DishArt tone={i?"greens":"terracotta"}/><span>{card.quantity} g · USDA ingredients</span></div><div className="taste-copy"><span className="eyebrow">OPTION {side.toUpperCase()}</span><h3>{card.name}</h3><p>{Math.round(card.nutrients.calories_kcal)} kcal <span>·</span> {Number(card.nutrients.protein_g).toFixed(1)} g protein</p><span className="taste-select">I’d choose this <Icon name="arrow" size={18}/></span></div></button>;})}</div>
      <div className="choice-footer"><span>Choose what you prefer. There’s no correct answer.</span><button disabled={busy} className="text-action" onClick={()=>act(()=>choose("skipped"))}>Skip this pair <Icon name="arrow" size={14}/></button></div>
    </section>}
    {result&&<section><div className="section-title"><div><p className="eyebrow">SUITABLE FOR WHAT’S LEFT TODAY</p><h2>{learned?"Ranked for your taste":"Your nutrition starting point"}</h2></div><button disabled={busy} className="text-action" onClick={()=>act(refresh)}>Refresh <Icon name="arrow" size={15}/></button></div>
      {!result.recommendations.length&&<div className="empty-meal"><Icon name="plate"/><p>No meal portions fit all remaining calorie and macro limits. Review today’s log or choose another day.</p></div>}
      <div className="learned-grid">{result.recommendations.slice(0,6).map((row,i)=>{const old=previous.indexOf(row.candidate_id);return <article className="learned-card" key={row.candidate_id}><div className="learned-card-top"><span className="rank-number">{String(i+1).padStart(2,"0")}</span>{old>i&&<span className="rank-change">↑ {old-i} places</span>}<span className="source-chip">USDA</span></div><h3>{row.display_name}</h3><div className="recommendation-nutrition"><strong>{Math.round(row.nutrients.calories_kcal)} kcal</strong><span>{Number(row.nutrients.protein_g).toFixed(1)} g protein</span></div><p className="model-reason">{learned?`Learned taste score ${Number(row.preference_score||0).toFixed(4)} · within remaining calorie and macro limits.`:"Cold start: lower calories, then protein density. Within remaining daily limits."}</p><button className="button button--outline button--small" onClick={()=>onLogFood(row.food)}>Log this meal <Icon name="plus" size={15}/></button></article>;})}</div>
    </section>}
    <details className="model-details"><summary>Inside this recommendation</summary><p>A regularized logistic model learns pairwise choices from 64 hashed description features and 4 nutrition features. Training uses only the choices in this synthetic session. The same 68 learned weights score eligible foods; nutrition limits are checked before ranking.</p><div className="model-metrics"><span>Weight norm <b>{Number(learning?.weight_norm||0).toFixed(5)}</b></span><span>Solver <b>{learning?.converged?"converged":"awaiting choices"}</b></span><span>Storage <b>local SQLite</b></span></div><p>Meals are local demo recipes calculated from real USDA ingredient measurements; participant and activity are synthetic. This demonstration does not establish real-world effectiveness. Ingredient and allergen metadata is incomplete; suitability for a medical diet is not claimed. Workout and weight data are excluded from model features.</p><button disabled={busy} className="text-action" onClick={()=>{if(confirm("Reset only this synthetic demo preference model?"))act(async()=>{await demoRequest("model",{method:"DELETE"});setPrevious([]);await refresh();});}}>Reset demonstration learning</button></details>
  </div>;
}
