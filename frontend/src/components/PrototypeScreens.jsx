import { useState } from "react";
import { PRESENTATION } from "../api/demo.js";
import { calculateDailyTotals, calculateMealTotals } from "../lib/mealNutrition.js";
import { generateMealRecommendationAlternatives, localDateKey, mealsForDate, weightChartDomain, isValidDateKey } from "../lib/prototype.js";
import { DEMO_FOOD_CATALOG, DEMO_RECIPES } from "../data/demoCatalog.js";
import { FoodVisual } from "./FoodVisual.jsx";
import { CalorieRing, CoachMascot, DishArt, Icon, MacroTrack } from "./PrototypeShell.jsx";

const calories = value => `${Math.round(value||0).toLocaleString()} kcal`;
const grams = value => `${Math.round(value||0)} g`;
const friendlyDate = value => new Intl.DateTimeFormat(undefined,{weekday:"long",month:"long",day:"numeric"}).format(new Date(`${value}T12:00:00`));
const sortedMeals = meals => [...meals].sort((a,b)=>(a.createdAt||"").localeCompare(b.createdAt||""));

function SectionTitle({ eyebrow, title, action, onAction }) {
  return <div className="section-title"><div><p className="eyebrow">{eyebrow}</p><h2>{title}</h2></div>{action&&<button className="text-action" type="button" onClick={onAction}>{action}<Icon name="arrow" size={16}/></button>}</div>;
}

export function MealCard({ meal, onEdit, onDelete, compact = false }) {
  const totals=calculateMealTotals(meal.items??[]);
  return <article className={`meal-card${compact?" meal-card--compact":""}`}>
    <div className="meal-card-art"><FoodVisual name={meal.items?.[0]?.foodName||meal.title}/><span className="meal-card-occasion">{meal.name}</span></div>
    <div className="meal-card-content"><div className="meal-card-heading"><div><h3>{meal.title||meal.name}</h3><span>{meal.items?.length??0} {meal.items?.length===1?"food":"foods"} · {PRESENTATION ? "USDA / entered values" : "demo/entered values"}</span></div><strong>{calories(totals.calories)}</strong></div>
      {!compact&&<details className="meal-ingredients"><summary>View {meal.items?.length||0} ingredients & quantities</summary><ul className="meal-item-lines">{(meal.items??[]).map(item=><li key={item.id}><span>{item.foodName}</span><span>{item.quantity} {item.unit}</span></li>)}</ul></details>}
      <div className="meal-macros"><span>P <b>{grams(totals.protein)}</b></span><span>C <b>{grams(totals.carbohydrates)}</b></span><span>F <b>{grams(totals.fat)}</b></span></div>
      <div className="meal-card-actions"><button onClick={onEdit} type="button"><Icon name="edit" size={15}/> Edit</button><button onClick={onDelete} type="button"><Icon name="trash" size={15}/> Delete</button></div>
    </div>
  </article>;
}

function EmptyMeal({ onAdd, title="Your plate is still open", copy="Log a meal and your daily totals will update from its food items." }) {
  return <div className="empty-meal"><div className="empty-plate"><Icon name="plate" size={30}/></div><div><h3>{title}</h3><p>{copy}</p></div><button className="button button--outline" onClick={onAdd} type="button"><Icon name="plus"/> Add a meal</button></div>;
}

export function HomeView({ personal=false, profile, targets, meals, date, onAddMeal, onEditMeal, onDeleteMeal, onNavigate, onEditProfile }) {
  const today=mealsForDate(meals,date);
  const totals=calculateDailyTotals(today);
  const remaining=targets?Math.max(0,targets.calorieTarget-totals.calories):null;
  const shortName=profile.name?.trim()?.split(/\s+/)[0];
  const displayName=shortName?`, ${shortName}`:"";
  const macroTargets=targets??{};
  const mealOrder=["Breakfast","Lunch","Snack","Dinner"];
  const ordered=sortedMeals(today).sort((a,b)=>mealOrder.indexOf(a.name)-mealOrder.indexOf(b.name));
  return <div className="screen-stack home-screen">
    <section className="home-intro"><div><p className="eyebrow">{friendlyDate(date)}</p><h1>Make today count{displayName}.</h1><p>A steady plan, one meal and one session at a time.</p></div><button className="button button--primary desktop-add" onClick={onAddMeal} type="button"><Icon name="plus"/> Log a meal</button></section>
    <section className="daily-overview">
      <div className="daily-calories"><div className="overview-title"><div><p className="eyebrow">TODAY'S CALORIE BALANCE</p><h2>{targets?"Your daily target":"Your day, your pace"}</h2></div><span className="estimate-mark">EST.</span></div>
        <div className="calorie-display"><CalorieRing value={totals.calories} target={targets?.calorieTarget??0}/><div className="calorie-numbers"><span>Logged</span><strong>{calories(totals.calories)}</strong>{targets?<><span>Daily estimate</span><b>{calories(targets.calorieTarget)}</b><span className="remaining-copy">{remaining===0?`${calories(totals.calories-targets.calorieTarget)} over target`:`${calories(remaining)} remaining`}</span></>:<button className="text-action" onClick={onEditProfile} type="button">Set an optional target <Icon name="arrow" size={16}/></button>}</div></div>
        <div className="calorie-summary-row"><span><i className="summary-dot summary-dot--orange"/>Food logged <b>{calories(totals.calories)}</b></span><span><i className="summary-dot"/>Target <b>{targets?calories(targets.calorieTarget):"Not set"}</b></span></div>
      </div>
      <div className="daily-macros"><div className="overview-title"><div><p className="eyebrow">A CLOSER LOOK</p><h2>Your macros</h2></div><Icon name="sparkle" className="warm-icon"/></div>
        <div className="macro-list"><MacroTrack label="Protein" consumed={totals.protein} target={macroTargets.proteinG} tone="protein"/><MacroTrack label="Carbohydrates" consumed={totals.carbohydrates} target={macroTargets.carbohydrateG} tone="carbs"/><MacroTrack label="Fat" consumed={totals.fat} target={macroTargets.fatG} tone="fat"/></div>
        <p className="macro-footnote">Values are calculated from your saved meal entries.</p>
      </div>
    </section>
    <section className="coach-quick-insight"><Icon name="sparkle" size={22}/><div><strong>{targets?`${grams(Math.max(0,targets.proteinG-totals.protein))} protein left in your logged plan`:"Find your next meal"}</strong><p>{!targets?"No target is set. Meal ideas have no calorie or macro ceiling.":personal?"Coach prioritizes remaining protein and calories, with flexible macro targets. Personal preference collection is disabled.":"Coach prioritizes protein and calories, then uses saved taste preferences within comparable nutrition fits."}</p></div><button className="text-action" onClick={()=>onNavigate("coach")}>Find a meal <Icon name="arrow" size={15}/></button></section>
    <section className="today-section"><SectionTitle eyebrow="FROM YOUR FOOD LOG" title="Today's plate" action="Open diary" onAction={()=>onNavigate("diary")}/>
      {ordered.length?<div className="meal-stack">{ordered.slice(0,3).map(meal=><MealCard key={meal.id} meal={meal} onEdit={()=>onEditMeal(meal)} onDelete={()=>onDeleteMeal(meal)} compact/>)}</div>:<EmptyMeal onAdd={onAddMeal}/>}
    </section>
    <section className="coach-banner"><div className="coach-banner-copy"><p className="eyebrow">A NEXT STEP, NOT A PERFECT PLAN</p><h2>Find a meal for what’s left in your day.</h2><p>{personal?"Explore USDA-based meal ideas that fit your logged nutrition. Preference learning is available only in the isolated sample week.":PRESENTATION ? "Make a few food choices. Your individual model learns what you enjoy, while nutrition keeps the recommendations grounded." : "See transparent demo suggestions that use your selected meal and current log."}</p><button className="button button--cream" onClick={()=>onNavigate("coach")} type="button">Explore meal ideas <Icon name="arrow"/></button></div><CoachMascot/></section>
    <p className="prototype-disclaimer">{personal ? "Your personal account · temporary storage · USDA measurements · estimated targets. Experimental ML collection is disabled." : PRESENTATION ? "Synthetic presentation profile · USDA food measurements · estimated calorie targets. No clinical or real-world effectiveness claims." : "This local prototype uses illustrative demo food values where shown. Calorie targets are estimates, not professionally validated guidance."}</p>
  </div>;
}

export function DiaryView({ meals, date, setDate, onAddMeal, onEditMeal, onDeleteMeal }) {
  const shiftDate=offset=>{const next=new Date(`${date}T12:00:00`);next.setDate(next.getDate()+offset);setDate(localDateKey(next));};
  const dayMeals=sortedMeals(mealsForDate(meals,date));
  const totals=calculateDailyTotals(dayMeals);
  return <div className="screen-stack diary-screen">
    <section className="screen-heading"><div><p className="eyebrow">YOUR FOOD LOG</p><h1>Your food log.</h1><p>Meals, portions and nutrition, saved by date.</p></div><button className="button button--primary desktop-add" onClick={onAddMeal} type="button"><Icon name="plus"/> Log a meal</button></section>
    <section className="diary-date-card"><div><p className="eyebrow">DAY VIEW</p><h2>{friendlyDate(date)}</h2><span>{dayMeals.length} {dayMeals.length===1?"meal":"meals"} logged</span></div><div className="diary-date-navigation"><button className="icon-button" type="button" aria-label="Previous day" onClick={()=>shiftDate(-1)}><Icon name="back"/></button><label className="date-picker"><span>Choose a date</span><input aria-label="Choose diary date" onChange={e=>{if(isValidDateKey(e.target.value))setDate(e.target.value);}} type="date" value={date}/></label><button className="icon-button" type="button" aria-label="Next day" onClick={()=>shiftDate(1)}><Icon name="arrow"/></button></div></section>
    <section className="diary-total-strip"><div><span>Calories</span><strong>{calories(totals.calories)}</strong></div><div><span>Protein</span><strong>{grams(totals.protein)}</strong></div><div><span>Carbohydrates</span><strong>{grams(totals.carbohydrates)}</strong></div><div><span>Fat</span><strong>{grams(totals.fat)}</strong></div></section>
    <section className="today-section"><SectionTitle eyebrow="SAVED ENTRIES" title={date===localDateKey()?"Today’s meals":"Meals on this date"}/>{dayMeals.length?<div className="meal-stack meal-stack--full">{dayMeals.map(meal=><MealCard key={meal.id} meal={meal} onEdit={()=>onEditMeal(meal)} onDelete={()=>onDeleteMeal(meal)}/>)}</div>:<EmptyMeal onAdd={onAddMeal} title="No meals saved for this date" copy="Choose another date or add a meal to this one."/>}</section>
    <p className="prototype-disclaimer">{PRESENTATION ? "Food nutrition is from the validated USDA snapshot. Custom foods are user-supplied. Historical entries retain their nutrient basis." : "Demo catalogue values are illustrative. Foods you create are labelled as user supplied and are not externally verified."}</p>
  </div>;
}

export function CoachView({ targets, meals, date, onAddRecipe, feedback = {}, onFeedback }) {
  const alternatives = generateMealRecommendationAlternatives({ meals, date, targets, recipes: DEMO_RECIPES, catalog: DEMO_FOOD_CATALOG });
  const { context } = alternatives;
  const remainingLabel = context.remainingCalories == null
    ? "No calorie target is set"
    : context.remainingCalories > 0 ? `${calories(context.remainingCalories)} estimated remaining`
      : `${calories(Math.abs(context.remainingCalories))} over the daily estimate`;
  const noSuggestions = context.caloriesExhausted;
  function RecommendationCard({ recipe, occasion, remainingCalories }) {
    return <article className="recommendation-card"><div className="recommendation-art tone-0"><DishArt tone={occasion === "Dinner" ? "greens" : "citrus"}/><span className="demo-pill">DEMO VALUES</span></div><div className="recommendation-copy"><p className="eyebrow">{occasion.toUpperCase()} · FIXED PORTION</p><h3>{recipe.name}</h3><p>{recipe.note}</p><div className="recommendation-nutrition"><strong>{calories(recipe.nutrition.calories)}</strong><span>{grams(recipe.nutrition.protein)} protein</span><span>{grams(recipe.nutrition.carbohydrates)} carbs</span><span>{grams(recipe.nutrition.fat)} fat</span></div><div className="recommendation-reason"><Icon name="sparkle" size={16}/>{remainingCalories == null ? "No calorie ceiling is available." : `${calories(Math.max(0, remainingCalories))} remains in this alternative if selected.`}</div><div className="recommendation-actions"><button className="button button--primary" onClick={() => onAddRecipe(recipe, occasion)} type="button"><Icon name="plus" size={17}/> Add to diary</button><div className="feedback-actions" aria-label={`Feedback for ${recipe.name}`}><button aria-pressed={feedback[recipe.id] === "useful"} className={feedback[recipe.id] === "useful" ? "selected" : ""} onClick={() => onFeedback(recipe.id,"useful")} type="button">Useful</button><button aria-pressed={feedback[recipe.id] === "skip"} className={feedback[recipe.id] === "skip" ? "selected" : ""} onClick={() => onFeedback(recipe.id,"skip")} type="button">Skip</button></div></div></div></article>;
  }
  return <div className="screen-stack coach-screen">
    <section className="screen-heading"><div><p className="eyebrow">A TRANSPARENT STARTING POINT</p><h1>Meal ideas for what’s left.</h1><p>Explore alternative combinations and individual meals using the saved food entries and targets for {friendlyDate(date)}. Nothing is logged until you choose a recommendation and save it to your diary.</p></div></section>
    <div className="prototype-callout"><CoachMascot small/><div><strong>Prototype ranking · not trained ML</strong><p>Suggestions use demo food records and nutrition logs only. Workout and recovery data are not used here.</p></div></div>
    <section className="coach-controls recommendation-balance"><div><p className="eyebrow">DAILY ESTIMATE · {friendlyDate(date).toUpperCase()}</p><h2>{remainingLabel}</h2><p>Based on all saved meal entries for this date, counted once.</p></div><div className="recommendation-balance-macros">{[["Protein",context.remainingMacros.protein],["Carbohydrates",context.remainingMacros.carbohydrates],["Fat",context.remainingMacros.fat]].map(([label,value])=><span key={label}>{label}<strong>{value == null ? "No target" : value > 0 ? `${grams(value)} left` : `${grams(Math.abs(value))} over`}</strong></span>)}</div></section>
    <p className="scenario-explanation">{alternatives.status} {context.availableOccasions.length ? `Available occasion labels: ${context.availableOccasions.join(", ")}.` : "Every supported meal occasion is already logged for this date."} A card is one alternative; never add totals across cards. No meal time or schedule is inferred.</p>
    {noSuggestions && <section className="moment-state-panel"><h2>{context.remainingCalories <= 0 && !context.allTargetsReached ? "Calorie estimate reached" : "Daily targets reached"}</h2><p>{alternatives.status}</p></section>}
    {!noSuggestions && <>
      <section className="recommendation-alternative-section"><div className="section-title"><div><p className="eyebrow">COMPLETE ALTERNATIVES</p><h2>Meal combinations</h2></div></div><p className="recommendation-section-note">Each card is a complete alternative plan. Its combined nutrition fits the remaining calorie estimate where one is available.</p>
        {alternatives.combinations.length ? <div className="meal-combination-list">{alternatives.combinations.map(plan=><article className="meal-combination-card" key={plan.id}><div className="meal-combination-heading"><div><p className="eyebrow">ONE ALTERNATIVE PLAN</p><h3>{plan.occasions.join(" + ")}</h3></div><strong>{calories(plan.nutrition.calories)} combined</strong></div><div className="combination-meals">{plan.meals.map(meal=><div className="combination-meal" key={`${plan.id}-${meal.id}`}><div><p className="eyebrow">{meal.occasion}</p><h4>{meal.name}</h4><p>{meal.note}</p></div><div className="combination-meal-nutrition"><strong>{calories(meal.nutrition.calories)}</strong><span>{grams(meal.nutrition.protein)} protein · {grams(meal.nutrition.carbohydrates)} carbs · {grams(meal.nutrition.fat)} fat</span><button className="button button--outline button--small" onClick={()=>onAddRecipe(meal,meal.occasion)} type="button"><Icon name="plus" size={15}/> Add this meal</button></div></div>)}</div><div className="meal-combination-total"><span>Combined macros</span><strong>{grams(plan.nutrition.protein)} protein · {grams(plan.nutrition.carbohydrates)} carbs · {grams(plan.nutrition.fat)} fat</strong><span>{plan.unallocatedCalories == null ? "No daily calorie ceiling" : `${calories(plan.unallocatedCalories)} remains unallocated`}</span></div></article>)}</div> : <p className="plan-slot-message">No two-meal combination from the available fixed portions fits this date’s remaining calorie estimate.</p>}
      </section>
      <section className="recommendation-alternative-section"><div className="section-title"><div><p className="eyebrow">SINGLE-MEAL ALTERNATIVES</p><h2>Standalone suggestions</h2></div></div><p className="recommendation-section-note">These are alternatives to each other and to the combinations above, not extra meals to add on top.</p><div className="standalone-occasion-list">{alternatives.standalone.filter(group=>group.recommendations.length).map(group=><section className="standalone-occasion" key={group.occasion}><div className="plan-occasion-heading"><div><p className="eyebrow">ONE MEAL ALTERNATIVE</p><h3>{group.occasion}</h3></div></div><div className="recommendation-grid">{group.recommendations.map(recipe=><RecommendationCard key={recipe.id} recipe={recipe} occasion={group.occasion} remainingCalories={recipe.unallocatedCalories}/>)}</div></section>)}</div>{alternatives.standalone.every(group=>!group.recommendations.length)&&<p className="plan-slot-message">No eligible standalone suggestions remain for the available occasions.</p>}</section>
    </>}
    <p className="prototype-disclaimer">Nutrition values on these cards are synthetic examples for interaction testing, not verified food data or dietary advice. Dietary restriction and allergen metadata is not available in this prototype; check ingredients before choosing. Saving a recommended meal adds its fixed food items to your diary; the alternatives recalculate from the updated log.</p>
  </div>;
}
function WeightChart({ entries }) {
  if (!entries.length) return <div className="chart-empty"><Icon name="progress" size={26}/><p>Log a few weights to see your personal history here.</p></div>;
  const sorted=[...entries].sort((a,b)=>a.date.localeCompare(b.date));
  const domain=weightChartDomain(sorted),span=domain.max-domain.min;
  const start=new Date(sorted[0].date+'T12:00:00').getTime(),end=new Date(sorted.at(-1).date+'T12:00:00').getTime();
  const points=sorted.map(x=>({...x,x:end===start?188:54+(new Date(x.date+'T12:00:00').getTime()-start)/(end-start)*242,y:125-(Number(x.weightKg)-domain.min)/span*95}));
  const tickIndices=new Set([0,Math.floor((points.length-1)/2),points.length-1]);
  const delta=Number(sorted.at(-1).weightKg)-Number(sorted[0].weightKg);
  const days=Math.round((end-start)/86400000);
  const label=d=>new Intl.DateTimeFormat(undefined,{month:'short',day:'numeric'}).format(new Date(d+'T12:00:00'));
  return <div className="weight-chart-wrap"><div className="weight-trend"><strong>{Number(sorted.at(-1).weightKg).toFixed(2)} <small>kg latest</small></strong><span>{points.length>1?`${delta>0?'+':''}${delta.toFixed(2)} kg across ${days} days`:'First recorded measurement'}</span></div><svg className="weight-chart" viewBox="0 0 320 162" role="img" aria-label={`Logged weight from ${label(sorted[0].date)} to ${label(sorted.at(-1).date)}. Latest ${sorted.at(-1).weightKg} kilograms.`}>{[0,.5,1].map(t=><g key={t}><path className="chart-grid-line" d={`M54 ${125-t*95}H302`}/><text className="weight-axis" x="44" y={129-t*95} textAnchor="end">{(domain.min+t*span).toFixed(1)}</text></g>)}<polyline points={points.map(p=>`${p.x},${p.y}`).join(' ')} fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>{points.map((p,i)=><g key={p.id}><circle cx={p.x} cy={p.y} r="3.5"><title>{label(p.date)}: {Number(p.weightKg).toFixed(2)} kg</title></circle>{tickIndices.has(i)&&<text x={p.x} y="151" textAnchor={i===0?'start':i===points.length-1?'end':'middle'}>{label(p.date)}</text>}</g>)}</svg><p className="chart-caption">kg · Measurements only; short-term changes are not an effectiveness result.</p></div>;
}

export function ProgressView({ personal=false, meals, date, weights, workouts, onAddWeight, onEditWeight, onDeleteWeight, onAddWorkout, onEditWorkout, onDeleteWorkout }) {
  const [showAllWeights,setShowAllWeights]=useState(false);
  const lastSeven=Array.from({length:7},(_,i)=>{const d=new Date(`${date}T12:00:00`);d.setDate(d.getDate()-(6-i));const key=localDateKey(d);return {date:key,entries:mealsForDate(meals,key).length,total:calculateDailyTotals(mealsForDate(meals,key)).calories};});
  const maxCalories=Math.max(1,...lastSeven.map(x=>x.total));
  const loggedDays=lastSeven.filter(d=>d.entries>0);
  const averageLogged=loggedDays.length?loggedDays.reduce((n,d)=>n+d.total,0)/loggedDays.length:null;
  const sortedWeights=[...weights].sort((a,b)=>b.date.localeCompare(a.date));
  const sortedWorkouts=[...workouts].sort((a,b)=>b.date.localeCompare(a.date));
  return <div className="screen-stack progress-screen">
    <section className="screen-heading"><div><p className="eyebrow">YOUR PROGRESS</p><h1>Your progress.</h1><p>Your measurements and logged nutrition, over time.</p></div></section>
    <div className="progress-grid"><section className="progress-panel weight-panel"><div className="section-title"><div><p className="eyebrow">BODY WEIGHT</p><h2>Weight history</h2></div><button className="button button--outline button--small" onClick={()=>onAddWeight()} type="button"><Icon name="plus" size={16}/> Log weight</button></div><WeightChart entries={weights}/><div className="history-list">{(showAllWeights?sortedWeights:sortedWeights.slice(0,3)).map(entry=><div className="history-row" key={entry.id}><div><strong>{Number(entry.weightKg).toFixed(1)} kg</strong><span>{friendlyDate(entry.date)}</span></div><div className="history-actions"><button onClick={()=>onEditWeight(entry)} type="button">Edit</button><button onClick={()=>onDeleteWeight(entry)} type="button">Delete</button></div></div>)}</div>{sortedWeights.length>3&&<button className="text-action" onClick={()=>setShowAllWeights(v=>!v)}>{showAllWeights?"Show recent weights":`View all ${sortedWeights.length} entries`}</button>}</section>
    <section className="progress-panel nutrition-trend"><div className="section-title"><div><p className="eyebrow">LAST SEVEN DAYS</p><h2>Calories logged</h2></div><span className="estimate-mark">FROM YOUR LOG</span></div><div className="logged-summary"><strong>{averageLogged==null?"—":Math.round(averageLogged).toLocaleString()} <small>kcal / logged day</small></strong><span>{loggedDays.length} of 7 days with entries · completeness unverified</span></div><div className="week-bars">{lastSeven.map(day=><div className="week-bar-column" key={day.date}><strong>{day.total?Math.round(day.total):"—"}</strong><div className="week-bar-track"><span style={{height:`${day.total?Math.max(5,day.total/maxCalories*100):0}%`}}/></div><small>{new Intl.DateTimeFormat(undefined,{weekday:"short"}).format(new Date(`${day.date}T12:00:00`))}<em>{new Intl.DateTimeFormat(undefined,{month:"short",day:"numeric"}).format(new Date(`${day.date}T12:00:00`))}</em></small></div>)}</div><p className="macro-footnote">These bars show recorded food, not total daily intake. Partial logs can underestimate intake; empty days mean no entries, not fasting. Bar labels are kcal.</p></section></div>
    <section className="progress-panel workout-history"><div className="section-title"><div><p className="eyebrow">TRAINING NOTES</p><h2>Workout history</h2></div><button className="button button--primary button--small" onClick={()=>onAddWorkout()} type="button"><Icon name="plus" size={16}/> Log workout</button></div>{sortedWorkouts.length?<div className="workout-list">{sortedWorkouts.map(workout=><article className="workout-card" key={workout.id}><div className="workout-card-icon"><Icon name="dumbbell"/></div><div className="workout-card-main"><div className="workout-card-heading"><div><h3>{workout.name}</h3><span>{friendlyDate(workout.date)}{workout.durationMinutes?` · ${workout.durationMinutes} min`:""}{workout.rpe?` · effort ${workout.rpe}/10`:""}</span></div><div className="history-actions"><button onClick={()=>onEditWorkout(workout)} type="button">Edit</button><button onClick={()=>onDeleteWorkout(workout)} type="button">Delete</button></div></div><div className="exercise-summary">{workout.exercises.map(ex=><span key={ex.id}>{ex.name} · {ex.sets.length} {ex.sets.length===1?"set":"sets"}</span>)}</div></div></article>)}</div>:<div className="chart-empty"><Icon name="dumbbell" size={26}/><p>No workouts logged yet. Saved sessions stay independent from meal ranking.</p></div>}</section>
    <p className="prototype-disclaimer">{personal ? "Your logged activity · temporary server storage. Training is never used to rank food." : PRESENTATION ? "Synthetic sample activity · saved in the local demonstration database. Training data is never used to rank food." : "Weight and training entries are stored locally in this browser. This prototype does not provide clinical or recovery assessments."}</p>
  </div>;
}
