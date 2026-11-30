import { PRESENTATION } from "../api/demo.js";
import { ACTIVITY_OPTIONS, GOAL_OPTIONS } from "../data/options.js";
import DietaryPreferenceCards from './DietaryPreferenceCards.jsx';

const ICON_PATHS = {
  vegan: <><path d="M12 21V10M12 14C4 14 2 8 3 3c7 0 10 4 9 11ZM12 11c1-5 4-8 9-8 1 6-2 10-9 11"/></>,
  egg: <path d="M19 14c0 5-3 8-7 8s-7-3-7-8S9 2 12 2s7 7 7 12Z"/>,
  food: <><path d="M4 3v7m3-7v7m-5-3h6m-3 3v11M17 3c-4 5-4 9 1 9V3v18"/></>,
  fruit: <><path d="M12 7c-9-5-12 6-5 13 2 2 4 0 5 0s4 2 6 0c7-7 4-18-6-13ZM12 7c-1-4 1-5 4-5M12 7c-4 0-5-2-5-4 3-1 5 0 5 4"/></>,
  grain: <><path d="M6 21 18 3M8 17c-5 0-6-4-5-6 4 0 6 2 5 6ZM11 12c-4-1-4-5-3-7 4 1 5 4 3 7ZM12 12c4-3 7-2 8 0-2 4-5 4-8 0ZM8 17c4-3 7-1 8 1-2 3-6 3-8-1"/></>,
  dairy: <><path d="M8 3h8v4l3 4v10H5V11l3-4V3ZM5 12h14M8 7h8"/></>,
  plant: <><path d="M5 21C5 11 10 5 20 3c1 10-3 17-12 16M5 21 16 9"/></>,
  home: <><path d="m3 10 9-7 9 7"/><path d="M5 9v11h14V9M9 20v-6h6v6"/></>,
  diary: <><rect x="4" y="4" width="16" height="17" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/></>,
  coach: <><path d="M12 3v3M5.6 5.6l2.1 2.1M3 12h3m10.3-4.3 2.1-2.1M18 12h3"/><path d="M12 8a4 4 0 0 0-2 7.5V18h4v-2.5A4 4 0 0 0 12 8Zm-2 13h4"/></>,
  progress: <><path d="M4 19V5m0 14h16"/><path d="m7 15 4-4 3 2 5-6"/></>,
  plus: <path d="M12 5v14M5 12h14"/>,
  user: <><circle cx="12" cy="8" r="3.5"/><path d="M5 20a7 7 0 0 1 14 0"/></>,
  arrow: <><path d="M5 12h14M13 6l6 6-6 6"/></>,
  back: <><path d="M19 12H5m6-6-6 6 6 6"/></>,
  close: <><path d="m6 6 12 12M18 6 6 18"/></>,
  chevron: <path d="m8 10 4 4 4-4"/>,
  edit: <><path d="M12 20H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h8"/><path d="m15 5 4 4-8.5 8.5-4 1 1-4L16 6a2 2 0 0 1 3 3"/></>,
  trash: <><path d="M4 7h16M10 11v6m4-6v6M6 7l1 13h10l1-13M9 7V4h6v3"/></>,
  dumbbell: <><path d="M6 9v6m12-6v6M3 10v4m18-4v4M6 12h12"/></>,
  plate: <><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4.5"/><path d="M3 6v5m2-5v5m-1-5v13m16-13v13m2-13v5m-2-5v5"/></>,
  heart: <path d="M20.8 8.7c0 5.2-8.8 10-8.8 10s-8.8-4.8-8.8-10a4.4 4.4 0 0 1 8.8-1.5 4.4 4.4 0 0 1 8.8 1.5Z"/>,
  sparkle: <><path d="m12 3 1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7L12 3Z"/><path d="m19 16 .8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8L19 16Z"/></>,
};

export function Icon({ name, size = 20, strokeWidth = 1.8, ...props }) {
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={strokeWidth} strokeLinecap="round" strokeLinejoin="round" {...props}>{ICON_PATHS[name] ?? ICON_PATHS.sparkle}</svg>;
}

export function BrandMark() {
  return <span className="brand-lockup"><span className="brand-mark"><svg aria-hidden="true" viewBox="0 0 42 42"><circle cx="21" cy="21" r="18"/><circle cx="21" cy="21" r="11"/><path d="M21 10v11h11A11 11 0 0 0 21 10Z"/><path d="M17 3v5M25 3v5"/></svg></span><span className="brand-name">plate<span>coach</span></span></span>;
}

export function AppHeader({ date, profileName, onEditProfile, storageLabel, currentPage }) {
  return <header className="app-header">
    <BrandMark /><div className="header-page-title"><span>PlateCoach</span><i>/</i>{currentPage}</div>
    <div className="header-center"><span className="header-date">{date}</span><span className="sync-status"><i /> {storageLabel || "Saved on this device"}</span></div>
    <button className="profile-button" type="button" onClick={onEditProfile} aria-label="View your profile"><span className="profile-initial">{profileName?.trim()?.charAt(0)?.toUpperCase() || "P"}</span><span className="profile-button-label">Your profile</span><Icon name="chevron" size={15}/></button>
  </header>;
}

const NAV = [
  {id:"home",label:"Overview",icon:"home"}, {id:"diary",label:"Nutrition",icon:"diary"},
  {id:"coach",label:"Coach",icon:"sparkle"}, {id:"training",label:"Training",icon:"dumbbell"},
  {id:"progress",label:"Progress",icon:"progress"}, {id:"profile",label:"Profile",icon:"user"},
];
export function BottomNav({active,onNavigate,onAdd,personal=false}) {
 return <aside className="app-sidebar"><div className="sidebar-brand"><BrandMark/><span className="workspace-label">YOUR DAILY ADVANTAGE</span></div><nav className="primary-navigation" aria-label="Main navigation">{NAV.map(item=><button key={item.id} aria-label={item.label} title={item.label} className={`nav-item${active===item.id?" is-active":""}`} aria-current={active===item.id?"page":undefined} onClick={()=>onNavigate(item.id)}><Icon name={item.icon}/><span>{item.label}</span>{item.id==='coach'&&!personal&&<small>AI</small>}</button>)}</nav><div className="sidebar-bottom"><button className="button button--primary" onClick={onAdd}><Icon name="plus" size={17}/> Log food</button><div className="sidebar-demo"><span className="status-dot"/><div><strong>{personal?'Personal workspace':'Presentation workspace'}</strong><small>{personal?'Your account · temporary storage':'Synthetic participant · isolated session'}</small></div></div></div></aside>;
}

export function CalorieRing({ value, target, compact = false }) {
  const size = compact ? 132 : 196;
  const radius = compact ? 51 : 76;
  const stroke = compact ? 9 : 11;
  const circumference = Math.PI * 2 * radius;
  const ratio = target > 0 ? Math.min(1, Math.max(0, value / target)) : 0;
  return <div className={`calorie-ring${compact ? " calorie-ring--compact" : ""}`} role="img" aria-label={target > 0 ? `${Math.round(ratio * 100)} percent of estimated calorie target logged` : "No calorie target set"} style={{ width: size, height: size }}>
    <svg viewBox="0 0 180 180" className="calorie-ring-svg"><circle className="calorie-ring-track" cx="90" cy="90" r={radius} strokeWidth={stroke}/><circle className="calorie-ring-fill" cx="90" cy="90" r={radius} strokeWidth={stroke} strokeDasharray={circumference} strokeDashoffset={circumference * (1 - ratio)} transform="rotate(-90 90 90)"/><circle className="calorie-ring-cap" cx={90 + radius * Math.cos((ratio * 2 * Math.PI) - Math.PI / 2)} cy={90 + radius * Math.sin((ratio * 2 * Math.PI) - Math.PI / 2)} r={compact ? 4 : 5}/></svg>
    <span className="calorie-ring-copy"><strong>{target > 0 ? Math.max(0, Math.round(target - value)).toLocaleString() : "—"}</strong><small>{target > 0 ? "kcal left" : "set a goal"}</small></span>
  </div>;
}

export function MacroTrack({ label, consumed, target, tone, unit = "g" }) {
  const ratio = target > 0 ? Math.min(1, Math.max(0, consumed / target)) : 0;
  const remaining = target > 0 ? Math.max(0, target - consumed) : null;
  return <div className="macro-track-row">
    <div className="macro-track-label"><span>{label}</span><strong>{Math.round(consumed)}{unit}</strong></div>
    <div className={`macro-track macro-track--${tone}`} role="progressbar" aria-label={`${label} consumed`} aria-valuemin="0" aria-valuemax={target || 0} aria-valuenow={consumed}><span style={{ width: `${ratio * 100}%` }}/></div>
    <small>{remaining == null ? "Goal not set" : `${Math.round(remaining)}${unit} left`}</small>
  </div>;
}

export function DishArt({ tone = "citrus", size = "large" }) {
  return <div className={`dish-art dish-art--${tone} dish-art--${size}`} aria-hidden="true">
    <svg viewBox="0 0 220 170">
      <ellipse cx="110" cy="139" rx="81" ry="15" fill="rgba(20,8,4,.18)"/>
      <ellipse cx="110" cy="104" rx="86" ry="49" fill="#28150f"/>
      <ellipse cx="110" cy="97" rx="80" ry="45" fill="#f3d6a3"/>
      <ellipse cx="110" cy="94" rx="66" ry="34" fill={tone === "greens" ? "#718342" : tone === "berry" ? "#8d4937" : "#df7b35"}/>
      <path d="M60 97c17-19 32-15 48 0s32 19 52-2" fill="none" stroke="#f5bd68" strokeWidth="8" strokeLinecap="round"/>
      <circle cx="78" cy="83" r="10" fill="#f0c95d"/><circle cx="111" cy="80" r="11" fill={tone === "greens" ? "#c3b866" : "#f2e2c1"}/><circle cx="145" cy="93" r="11" fill={tone === "berry" ? "#e8b271" : "#87944e"}/>
      <path d="M93 66c8-11 14-14 22-12-2 10-8 15-18 17M147 70c8-8 14-9 20-6-4 8-10 11-18 10" fill="#82924d"/>
      <circle cx="80" cy="105" r="5" fill="#d65c36"/><circle cx="127" cy="111" r="4" fill="#dd633d"/><circle cx="104" cy="92" r="3" fill="#f6e8bf"/>
      <path d="M46 117c16 23 115 31 137-1" fill="none" stroke="#e8c896" strokeWidth="4" strokeLinecap="round" opacity=".7"/>
    </svg>
  </div>;
}

export function CoachMascot({ small = false }) {
  return <div className={`coach-mascot${small ? " coach-mascot--small" : ""}`} aria-hidden="true"><svg viewBox="0 0 100 100"><path d="M50 14c-7-9-4-15 3-13 6 2 6 7 5 12 11-7 18-3 11 5-4 4-11 6-18 5-9 3-14 0-18-5-5-7-1-12 6-9 5 2 7 4 11 5Z" fill="#7f9951"/><path d="M26 31c8-9 39-12 50 0l10 44c-13 13-56 14-71 0l6-44Z" fill="#ed6635"/><path d="M34 39c6-7 29-8 36 0l6 28c-11 8-37 8-47 0l5-28Z" fill="#381a12"/><circle cx="45" cy="51" r="3" fill="#f8d99e"/><circle cx="61" cy="51" r="3" fill="#f8d99e"/><path d="M45 60c5 5 11 5 16 0" fill="none" stroke="#f8d99e" strokeWidth="3" strokeLinecap="round"/><path d="M20 38c-4 6-6 13-6 20m66-26c5 5 7 11 8 17" fill="none" stroke="#f19a51" strokeWidth="4" strokeLinecap="round"/></svg></div>;
}

export function SetupFlow({ step, draft, onChange, onStep, onFinish, onSkip, onCancel, error, editing, personal=false }) {
  return <main className="setup-screen">
    <div className="setup-visual"><div className="setup-orbit setup-orbit--one"/><div className="setup-orbit setup-orbit--two"/><DishArt tone="citrus"/><div className="setup-visual-copy"><BrandMark/><h1>Build a plan that fits <em>your</em> day.</h1><p>Simple nutrition tracking, steady training, and one next step at a time.</p><span className="prototype-tag">{personal ? "Fresh personal onboarding" : PRESENTATION ? "Synthetic presentation · real USDA nutrition" : "Local prototype · demo values clearly marked"}</span></div></div>
    <section className="setup-form-panel" aria-live="polite">
      <div className="setup-progress"><span style={{ width: `${step * 33.333}%` }}/></div>
      <p className="setup-step">{step === 1 ? "A little about you" : step === 2 ? "Your usual movement" : "Choose your direction"}</p>
      {step === 1 && <>
        <h2>{editing ? "Update your details" : "Let’s make it yours."}</h2><p className="setup-description">{personal ? "Start with your own details. No sample data is imported." : PRESENTATION ? "Use a synthetic profile for this isolated local presentation." : "Your profile stays in this browser for the prototype."}</p>
        <div className="form-grid">
          <label className="field field--full"><span>What should we call you?</span><input autoComplete="name" maxLength={48} onChange={e=>onChange("name",e.target.value)} placeholder="Your name (optional)" value={draft.name??""}/></label>
          <label className="field"><span>Age</span><span className="input-unit"><input inputMode="numeric" min="18" max="110" onChange={e=>onChange("age",e.target.value)} required type="number" value={draft.age}/><b>years</b></span></label>
          <label className="field"><span>Sex for this estimate</span><select onChange={e=>onChange("sex",e.target.value)} value={draft.sex}>{personal&&<option value="">Select…</option>}<option value="female">Female</option><option value="male">Male</option></select></label>
          <label className="field"><span>Height</span><span className="input-unit"><input min="1" onChange={e=>onChange("heightCm",e.target.value)} required step="0.1" type="number" value={draft.heightCm}/><b>cm</b></span></label>
          <label className="field"><span>Current weight</span><span className="input-unit"><input min="1" onChange={e=>onChange("weightKg",e.target.value)} required step="0.1" type="number" value={draft.weightKg}/><b>kg</b></span></label>
        </div>
      </>}
      {step === 2 && <>
        <h2>How active are you?</h2><p className="setup-description">Pick a typical week. You can change this later.</p>
        <div className="choice-list">{ACTIVITY_OPTIONS.map((option,index)=><button className={`choice-option${draft.activityId===option.id?" is-selected":""}`} key={option.id} onClick={()=>onChange("activityId",option.id)} type="button" aria-pressed={draft.activityId===option.id}><span className="choice-number">{index+1}</span><span><strong>{option.label}</strong><small>{option.description}</small></span><i>{draft.activityId===option.id?"✓":""}</i></button>)}</div>
      </>}
      {step === 3 && <>
        <h2>What’s your focus?</h2><p className="setup-description">Your calorie target is an estimate for planning, not a clinical prescription.</p>
        <div className="goal-options">{GOAL_OPTIONS.map((option)=><button className={`goal-option${draft.goalId===option.id?" is-selected":""}`} key={option.id} onClick={()=>onChange("goalId",option.id)} type="button" aria-pressed={draft.goalId===option.id}><span className="goal-glyph">{option.id==="loss"?"−":option.id==="gain"?"+":"="}</span><strong>{option.label}</strong><small>{option.description}</small></button>)}</div>
        <DietaryPreferenceCards compact value={draft.dietaryPattern} onChange={value=>onChange("dietaryPattern",value)}/>
        <p className="estimate-note">We’ll use the existing deterministic PlateCoach calculator. You can continue without a calorie target.</p>
      </>}
      {error&&<p className="form-error" role="alert">{error}</p>}
      <div className="setup-actions">
        {step>1?<button className="button button--quiet" onClick={()=>onStep(step-1)} type="button"><Icon name="back"/> Back</button>:editing?<button className="button button--quiet" onClick={onCancel} type="button">Cancel</button>:<span/>}
        {step<3?<button className="button button--primary" onClick={()=>onStep(step+1)} type="button">Continue <Icon name="arrow"/></button>:<div className="setup-final-actions"><button className="button button--text" onClick={onSkip} type="button">Continue without target</button><button className="button button--primary" onClick={onFinish} type="button">Calculate my target <Icon name="arrow"/></button></div>}
      </div>
      <p className="setup-footnote">{personal ? "Your profile is saved to your isolated account space in temporary server storage. Data may reset after a server restart." : PRESENTATION ? "Synthetic session saved in the local demonstration database. Calorie estimates use Mifflin-St Jeor and an activity multiplier, with goal adjustments." : "Prototype data is stored only in this browser. Nutrition estimates and demo food values are not professionally validated."}</p>
    </section>
  </main>;
}
