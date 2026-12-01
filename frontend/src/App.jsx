import { useEffect, useMemo, useState, useRef } from "react";
import DemoCoach from "./components/PremiumCoach.jsx";
import { ProfileOverview, ProfileEditor, TrainingView } from "./components/PremiumPages.jsx";
import { PRESENTATION, HOSTED_PRESENTATION, DEMO_STORAGE_LABEL, demoRequest, sampleWeek } from "./api/demo.js";
import AccountSession,{accountProvider} from "./components/AccountSession.jsx";
import {leaveDemo} from './api/demoSession.js';
import DemoModeBanner from './components/DemoModeBanner.jsx';
import {freshOnboarding,validateOnboardingDetails} from "./lib/accountOnboarding.js";
import PersonalJourney from './components/PersonalJourney.jsx';
import PreferencePanel from "./components/PreferencePanel.jsx";
import MealEditor from "./components/MealEditor.jsx";
import { AddActionSheet, WeightDialog, WorkoutDialog } from "./components/PrototypeForms.jsx";
import { CoachView, DiaryView, HomeView, ProgressView } from "./components/PrototypeScreens.jsx";
import { AppHeader, BottomNav, SetupFlow } from "./components/PrototypeShell.jsx";
import { ACTIVITY_OPTIONS, DEFAULT_ACTIVITY_ID, DEFAULT_GOAL_ID, DEFAULT_PROFILE, GOAL_OPTIONS } from "./data/options.js";
import { DEMO_FOOD_CATALOG } from "./data/demoCatalog.js";
import { calculateDailyTargets } from "./lib/calculator.js";
import { createFoodItem, normalizeSavedMeal, validateFoodDefinition } from "./lib/mealNutrition.js";
import { isValidDateKey, isValidWeightKg, localDateKey, validateMealRecord, validateWorkout, validateWeightKg } from "./lib/prototype.js";

import {normalizeDietaryPattern} from "./lib/dietary.js";
import {hydrateSession} from './lib/hydrateSession.js';

const STORAGE_KEY = PRESENTATION ? "platecoach.presentation.v1" : "platecoach.local.prototype.v2";
const LEGACY_KEY = "platecoach.phase1.session.v1";
const uid = () => globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random()}`;

function emptySession(personal=false) {
  return { profile: { ...DEFAULT_PROFILE }, activityId: DEFAULT_ACTIVITY_ID, goalId: DEFAULT_GOAL_ID, targets: null, meals: [], customFoods: [], weights: [], workouts: [], coachFeedback: {}, dietaryPattern:"non_vegetarian", profileComplete: false, ...(personal?freshOnboarding():{}) };
}

function readSession() {
  try {
    let saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
    if (!saved && !PRESENTATION) {
      const old = JSON.parse(sessionStorage.getItem(LEGACY_KEY) || "null");
      if (old) saved = { ...old, profileComplete: Boolean(old.targets) };
    }
    if (!saved || typeof saved !== "object") return emptySession();
    return {
      ...emptySession(), ...saved,
      dietaryPattern: normalizeDietaryPattern(saved.dietaryPattern),
      profile: { ...DEFAULT_PROFILE, ...(saved.profile || {}) },
      meals: Array.isArray(saved.meals) ? saved.meals.map(normalizeSavedMeal).filter(Boolean).map(meal => ({ ...meal, localDate: meal.localDate || localDateKey(), createdAt: meal.createdAt || new Date().toISOString() })).filter(meal => isValidDateKey(meal.localDate) && validateMealRecord(meal).valid) : [],
      customFoods: Array.isArray(saved.customFoods) ? saved.customFoods.filter(food => validateFoodDefinition(food).valid) : [],
      weights: Array.isArray(saved.weights) ? saved.weights.filter(entry => isValidDateKey(entry.date) && entry.date <= localDateKey() && isValidWeightKg(entry.weightKg)) : [],
      workouts: (Array.isArray(saved.workouts) ? saved.workouts : Array.isArray(saved.training) ? saved.training : []).filter(entry => validateWorkout(entry).valid),
      coachFeedback: saved.coachFeedback && typeof saved.coachFeedback === "object" ? saved.coachFeedback : {},
      targets: saved.targets && typeof saved.targets === "object" ? saved.targets : null,
    };
  } catch { return emptySession(); }
}

function DemoApp({personal=false,request=demoRequest,signOut,signingOut=false}) {
  const [showWelcome,setShowWelcome]=useState(new URLSearchParams(location.search).get('journey')==='welcome');
  const [session, setSession] = useState(()=>personal?emptySession(true):readSession());
  const [demoFoods,setDemoFoods]=useState([]);
  const [demoReady,setDemoReady]=useState(!PRESENTATION);
  const [sync,setSync]=useState("Connecting to local backend…");
  const [personalDurable,setPersonalDurable]=useState(false);
  const [connectionError,setConnectionError]=useState("");
  const writes=useRef(Promise.resolve());
  useEffect(()=>{
    if (!PRESENTATION) return;
    let active=true;
    Promise.all([request("catalogue"),request("session"),request("storage").catch(()=>({personal_storage:'temporary'}))]).then(([catalogue,saved,storage])=>{
      if(!active)return;
      setPersonalDurable(storage.personal_storage==="postgres");setDemoFoods(catalogue.foods);setSession(!showWelcome&&saved?{...hydrateSession(saved,emptySession(personal)),dietaryPattern:normalizeDietaryPattern(saved.dietaryPattern)}:emptySession(personal));setDemoReady(true);setSync(personal?(storage.personal_storage==="postgres"?"Saved to account":"Saved · temporary account"):DEMO_STORAGE_LABEL);
    }).catch(e=>{if(active)setConnectionError(e.message);});
    return ()=>{active=false;};
  },[]);
  useEffect(()=>{
    if(!PRESENTATION||!demoReady)return;
    setSync("Saving…");
    writes.current=writes.current.catch(()=>{}).then(()=>request("session",{method:"PUT",body:JSON.stringify(session)})).then(()=>{setSync(personal?(personalDurable?"Saved to account":"Saved · temporary account"):DEMO_STORAGE_LABEL);setConnectionError("");});
    writes.current.catch(e=>{setConnectionError(e.message);setSync("Save pending · retry a change");});
  },[session,demoReady,personalDurable]);

  const [view, setView] = useState("home");
  const [profileEditor,setProfileEditor]=useState(null);
  const [coachTab,setCoachTab]=useState("recommendations");
  const [date, setDate] = useState(localDateKey());
  const [setup, setSetup] = useState(null);
  const [mealDraft, setMealDraft] = useState(null);
  const [showActions, setShowActions] = useState(false);
  const [weightDraft, setWeightDraft] = useState(null);
  const [workoutDraft, setWorkoutDraft] = useState(null);
  async function exitAccount(){
    try{await writes.current;await signOut();}
    catch{setConnectionError('Your latest changes have not saved. Retry a change before signing out, or refresh after checking your connection.');}
  }
  useEffect(() => { window.scrollTo({ top: 0, behavior: "instant" }); }, [view, setup?.step]);

  useEffect(() => {
    try { if(!personal)localStorage.setItem(STORAGE_KEY, JSON.stringify(session)); } catch { /* Keep the in-memory prototype usable if storage is blocked. */ }
  }, [session]);

  const catalog = useMemo(() => [...(PRESENTATION ? demoFoods : DEMO_FOOD_CATALOG), ...session.customFoods], [session.customFoods,demoFoods]);
  const startSetup = (editing = false) => setSetup({ step: 1, editing, draft: { profile: { ...session.profile }, activityId: session.activityId, goalId: session.goalId, dietaryPattern:normalizeDietaryPattern(session.dietaryPattern) } });
  function updateSetup(field, value) {
    setSetup(current => {
      const base = current || { step: 1, editing: false, draft: { profile: { ...session.profile }, activityId: session.activityId, goalId: session.goalId, dietaryPattern:normalizeDietaryPattern(session.dietaryPattern) } };
      return field === "name" || field === "age" || field === "sex" || field === "heightCm" || field === "weightKg"
        ? { ...base, draft: { ...base.draft, profile: { ...base.draft.profile, [field]: value } } }
        : { ...base, draft: { ...base.draft, [field]: value } };
    });
  }
  function finishSetup(withTarget) {
    const draft = (setup || { draft: { profile: { ...session.profile }, activityId: session.activityId, goalId: session.goalId, dietaryPattern:normalizeDietaryPattern(session.dietaryPattern) } }).draft;
    let targets = null;
    if (withTarget) {
      const activity = ACTIVITY_OPTIONS.find(item => item.id === draft.activityId);
      try { validateOnboardingDetails(draft.profile);targets = calculateDailyTargets({ ...draft.profile, activityFactor: activity?.factor, goal: draft.goalId });if(targets.calorieTarget<=0)throw new Error('These details and goal produce a non-positive target. Review your measurements or continue without a calorie target.'); }
      catch (error) { setSetup(current => ({ ...current, error: error.message })); return; }
    }
    setSession(current => ({ ...current, profile: draft.profile, activityId: draft.activityId, goalId: draft.goalId, dietaryPattern:normalizeDietaryPattern(draft.dietaryPattern), targets, profileComplete: true }));
    setSetup(null);
  }
  function saveMeal(meal) {
    if (!validateMealRecord(meal).valid || !isValidDateKey(meal.localDate || date)) return;
    const normalized = { ...meal, localDate: meal.localDate || date, createdAt: mealDraft?.meal?.createdAt || new Date().toISOString() };
    setSession(current => ({ ...current, meals: current.meals.some(item => item.id === normalized.id) ? current.meals.map(item => item.id === normalized.id ? normalized : item) : [...current.meals, normalized] }));
    setMealDraft(null);
  }
  function addMeal() { setShowActions(false); setMealDraft({ meal: null }); }
  function saveCustomFood(food) { if (!validateFoodDefinition(food).valid) return; setSession(current => ({ ...current, customFoods: [...current.customFoods.filter(item => item.id !== food.id), food] })); }
  function removeMeal(meal) { if (window.confirm(`Delete “${meal.title || meal.name}” from your log?`)) setSession(current => ({ ...current, meals: current.meals.filter(item => item.id !== meal.id) })); }
  function addRecommendedRecipe(recipe, occasion) {
    const items = recipe.items.map(item => { const food = catalog.find(record => record.id === item.foodId); return createFoodItem(food, item.quantity); });
    setView("diary"); setMealDraft({ meal: { id: uid(), name: occasion, title: recipe.name, localDate: date, items } });
  }
  function saveWeight(entry) {
    if (!validateWeightKg(entry.weightKg).valid || !isValidDateKey(entry.date) || entry.date > localDateKey()) return;
    setSession(current => ({ ...current, weights: [...current.weights.filter(item => item.id !== entry.id && item.date !== entry.date), entry] }));
    setWeightDraft(null);
  }
  function deleteWeight(entry) { if (window.confirm(`Delete the ${entry.weightKg} kg entry for ${entry.date}?`)) setSession(current => ({ ...current, weights: current.weights.filter(item => item.id !== entry.id) })); }
  function saveWorkout(entry) {
    if (!validateWorkout(entry).valid) return;
    setSession(current => ({ ...current, workouts: current.workouts.some(item => item.id === entry.id) ? current.workouts.map(item => item.id === entry.id ? entry : item) : [...current.workouts, entry] }));
    setWorkoutDraft(null);
  }
  function deleteWorkout(entry) { if (window.confirm(`Delete “${entry.name}” from workout history?`)) setSession(current => ({ ...current, workouts: current.workouts.filter(item => item.id !== entry.id) })); }
  function addWeight() { setShowActions(false); setWeightDraft({ entry: null }); }
  function addWorkout() { setShowActions(false); setWorkoutDraft({ entry: null }); }

  if(PRESENTATION&&!demoReady&&!showWelcome)return <div className="prototype-app demo-welcome"><a className="journey-back" href="/?journey=welcome">← Welcome & sample week</a>{personal&&<button className="button button--outline" onClick={signOut} disabled={signingOut}>Sign out</button>}<p className="eyebrow">{personal?"YOUR ACCOUNT":"PLATECOACH PRESENTATION"}</p><h1>{connectionError?"Let’s reconnect.":"Preparing your plate…"}</h1><p role={connectionError?"alert":"status"}>{connectionError||"Preparing the server and real USDA catalogue. The free backend may take up to two minutes to wake; please keep this page open."}</p>{connectionError&&<button className="button button--primary" onClick={()=>location.reload()}>Reconnect</button>}</div>;
  if(PRESENTATION&&!personal&&(showWelcome||!session.profileComplete)&&!setup)return <div className="prototype-app demo-welcome"><span className="demo-pill">ISOLATED DEMONSTRATION · USE SYNTHETIC DATA</span><h1>Eat with intention.<br/><em>Get better with every choice.</em></h1><p>Your nutrition, your training, a coach that learns your taste. Explore a populated sample week, or start fresh with your own account.</p><div className="demo-welcome-actions"><button className="button button--primary" disabled={!demoReady} onClick={()=>{history.replaceState(null,"","/?journey=demo");setShowWelcome(false);setSession(sampleWeek(demoFoods));}}>Explore the sample week →</button><button className="button button--outline" onClick={()=>leaveDemo("personal")}>Start my own journey</button></div><div className="demo-welcome-facts"><span><b>{demoReady?demoFoods.length.toLocaleString():"Loading catalogue…"}</b> {demoReady?"real USDA foods":"Demo backend may be waking up"}</span><span><b>Individual ML</b> learns from your choices</span><span><b>{HOSTED_PRESENTATION?"Isolated demo":"Local & durable"}</b> {HOSTED_PRESENTATION?"temporary · resets on restart":"no hosted setup required"}</span></div>{connectionError&&<div className="request-error" role="alert"><p>{connectionError}</p><button className="button button--outline" onClick={()=>location.reload()}>Retry connection</button></div>}<small>Alex is a synthetic participant. Sample logs demonstrate the interface; nutritional values come from the validated USDA catalogue.</small></div>;
  if (!session.profileComplete || setup) {
    const flow = setup || { step: 1, editing: false, draft: { profile: { ...session.profile }, activityId: session.activityId, goalId: session.goalId, dietaryPattern:normalizeDietaryPattern(session.dietaryPattern) } };
    const draft = { ...flow.draft.profile, ...flow.draft };
    return <div className="prototype-app prototype-app--setup">{PRESENTATION&&(personal?<aside className="demo-mode-banner" aria-label="Personal account"><span>Your account · temporary storage · may reset after restart</span><button className="button button--outline button--small" disabled={signingOut} onClick={exitAccount}>Sign out</button></aside>:<DemoModeBanner/>)}<SetupFlow personal={personal} step={flow.step} draft={draft} editing={flow.editing} error={flow.error} onChange={updateSetup} onStep={step => {try{if(step>flow.step&&flow.step===1)validateOnboardingDetails(flow.draft.profile);setSetup(current => ({ ...(current || flow), step, error: "" }));}catch(error){setSetup(current=>({...current||flow,error:error.message}));}}} onFinish={() => finishSetup(true)} onSkip={() => finishSetup(false)} onCancel={() => setSetup(null)}/></div>;
  }

  return <div className="prototype-app">
    {PRESENTATION&&(personal?<aside className="demo-mode-banner" aria-label="Personal account"><span>Your account · temporary storage · may reset after restart</span><button className="button button--outline button--small" disabled={signingOut} onClick={exitAccount}>Sign out</button></aside>:<DemoModeBanner/>)}
    <div className="app-backdrop" aria-hidden="true"/>
    {connectionError&&<div className="demo-error" role="alert">{connectionError} <button className="button button--small button--outline" onClick={()=>{writes.current=request("session",{method:"PUT",body:JSON.stringify(session)}).then(()=>{setSync(personal?"Saved · temporary account":DEMO_STORAGE_LABEL);setConnectionError("");}).catch(error=>{setConnectionError(error.message);throw error;});writes.current.catch(()=>{});}}>Retry save</button></div>}
    <AppHeader currentPage={({home:"Overview",diary:"Nutrition",coach:"Coach",training:"Training",progress:"Progress",profile:"Profile"})[view]} storageLabel={PRESENTATION?sync:undefined} date={new Intl.DateTimeFormat(undefined, { weekday: "short", month: "short", day: "numeric" }).format(new Date(`${date}T12:00:00`))} profileName={session.profile.name} onEditProfile={() => setView("profile")}/>
    <main className="app-main" key={view}>
      {view === "home" && <HomeView personal={personal} profile={session.profile} targets={session.targets} meals={session.meals} date={date} onAddMeal={addMeal} onEditMeal={meal => setMealDraft({ meal })} onDeleteMeal={removeMeal} onNavigate={setView} onEditProfile={() => setView("profile")}/>}
      {view === "diary" && <DiaryView meals={session.meals} date={date} setDate={setDate} onAddMeal={addMeal} onEditMeal={meal => setMealDraft({ meal })} onDeleteMeal={removeMeal}/>}
      {view === "coach" && !PRESENTATION && <AccountSession>{provider => <PreferencePanel date={date} sessionProvider={provider} />}</AccountSession>}
      {view === "coach" && !PRESENTATION && <CoachView targets={session.targets} meals={session.meals} date={date} onAddRecipe={addRecommendedRecipe} feedback={session.coachFeedback} onFeedback={(id, value) => setSession(current => ({ ...current, coachFeedback: { ...current.coachFeedback, [id]: current.coachFeedback[id] === value ? "" : value } }))}/>}
      {view === "coach" && PRESENTATION && <DemoCoach request={request} personal={personal} key={session.dietaryPattern} dietaryPattern={session.dietaryPattern} date={date} targets={session.targets} initialTab={coachTab} revision={session.meals} flush={()=>{const pending=writes.current.catch(()=>{}).then(()=>request("session",{method:"PUT",body:JSON.stringify(session)}));writes.current=pending;return pending;}} onLogFood={food=>{setMealDraft({meal:{id:uid(),name:"Lunch",title:food.name,localDate:date,items:food.recipeIngredients ? food.recipeIngredients.map(part=>createFoodItem(part.food,part.grams*(food.portionScale||1))) : [createFoodItem(food,100*(food.portionScale||1))]}});}}/>}
      {view === "coach" && personal && <AccountSession>{provider=><PreferencePanel key={session.dietaryPattern} date={date} sessionProvider={provider}/>}</AccountSession>}
      {view === "profile" && <ProfileOverview personal={personal} onSignOut={exitAccount} session={session} onEdit={()=>setProfileEditor("profile")} onGoals={()=>setProfileEditor("goals")} onPersonalize={()=>{setCoachTab("personalize");setView("coach");}} onDietChange={dietaryPattern=>setSession(current=>({...current,dietaryPattern}))}/>}
      {view === "training" && <TrainingView personal={personal} workouts={session.workouts} onAdd={addWorkout} onEdit={entry=>setWorkoutDraft({entry})} onDelete={deleteWorkout}/>}
      {view === "progress" && <ProgressView personal={personal} meals={session.meals} date={date} weights={session.weights} workouts={session.workouts} onAddWeight={addWeight} onEditWeight={entry => setWeightDraft({ entry })} onDeleteWeight={deleteWeight} onAddWorkout={addWorkout} onEditWorkout={entry => setWorkoutDraft({ entry })} onDeleteWorkout={deleteWorkout}/>}
    </main>
    <BottomNav personal={personal} active={view} onNavigate={setView} onAdd={() => setShowActions(true)}/>
    {profileEditor&&<ProfileEditor kind={profileEditor} session={session} onClose={()=>setProfileEditor(null)} onSave={next=>{setSession(next);setProfileEditor(null);}}/>}
    {mealDraft && <MealEditor isNew={!session.meals.some(m=>m.id===mealDraft.meal?.id)} catalog={catalog} initialMeal={mealDraft.meal} onCancel={() => setMealDraft(null)} onSave={saveMeal} onSaveCustomFood={saveCustomFood}/>}
    {showActions && <AddActionSheet onClose={() => setShowActions(false)} onAddMeal={addMeal} onAddWeight={addWeight} onAddWorkout={addWorkout}/>}
    {weightDraft && <WeightDialog initialWeight={weightDraft.entry} onClose={() => setWeightDraft(null)} onSave={saveWeight}/>}
    {workoutDraft && <WorkoutDialog initialWorkout={workoutDraft.entry} onClose={() => setWorkoutDraft(null)} onSave={saveWorkout}/>}
  </div>;
}

export default function App(){
  const params=new URLSearchParams(location.search);
  const requested=params.get('journey');
  const [route,setRoute]=useState(requested||((params.has('code')||params.has('error')||location.hash.includes('error='))?'personal':null));
  useEffect(()=>{
    if(route)return;
    let live=true;
    (accountProvider?accountProvider.session():Promise.resolve(null)).then(session=>{if(live)setRoute(session?'personal':'welcome');}).catch(()=>{if(live)setRoute('welcome');});
    return()=>{live=false;};
  },[route]);
  if(!route)return <div className="personal-entry"><p role="status">Opening PlateCoach…</p></div>;
  return route==='personal'?<PersonalJourney>{account=><DemoApp key={account.userId} personal {...account}/>}</PersonalJourney>:<DemoApp/>;
}
