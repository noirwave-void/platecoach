import { useDialogFocus } from "../lib/useDialogFocus.js";
import { useState } from "react";
import { Icon } from "./PrototypeShell.jsx";
import { isValidDateKey, localDateKey, validateWeightKg, validateWorkout, WEIGHT_LIMITS, WORKOUT_LIMITS } from "../lib/prototype.js";

function DialogFrame({ title, description, onClose, children, wide = false }) {
  const dialog=useDialogFocus(onClose);
  return <div className="modal-backdrop" role="presentation" onMouseDown={event=>{if(event.target===event.currentTarget)onClose();}}><section ref={dialog} className={`modal-panel${wide?" modal-panel--wide":""}`} role="dialog" aria-modal="true" aria-labelledby="dialog-title"><header className="modal-heading"><div><p className="eyebrow">PLATECOACH · LOCAL PROTOTYPE</p><h2 id="dialog-title">{title}</h2><p>{description}</p></div><button className="icon-button" aria-label="Close dialog" onClick={onClose} type="button"><Icon name="close"/></button></header>{children}</section></div>;
}

export function WeightDialog({ initialWeight, onSave, onClose }) {
  const [value,setValue]=useState(initialWeight?.weightKg??"");
  const [date,setDate]=useState(initialWeight?.date??localDateKey());
  const [error,setError]=useState("");
  function submit(event){event.preventDefault();const result=validateWeightKg(value);if(!result.valid){setError(result.error);return;}if(!isValidDateKey(date)){setError("Choose a valid calendar date.");return;}if(date>localDateKey()){setError("Choose today or an earlier date.");return;}onSave({id:initialWeight?.id??globalThis.crypto?.randomUUID?.()??String(Date.now()),date,weightKg:result.weightKg});}
  return <DialogFrame title={initialWeight?"Edit weight":"Log your weight"} description="Weight entries are optional. Missing or older entries never restrict other features." onClose={onClose}>
    <form className="prototype-form" noValidate onSubmit={submit}><label className="field"><span>Weight</span><span className="input-unit"><input autoFocus inputMode="decimal" max={WEIGHT_LIMITS.maxKg} min={WEIGHT_LIMITS.minKg} onChange={e=>{setValue(e.target.value);setError(e.target.value ? validateWeightKg(e.target.value).error || "" : "");}} required step="0.1" type="number" value={value}/><b>kg</b></span><small className="field-hint">Enter {WEIGHT_LIMITS.minKg}–{WEIGHT_LIMITS.maxKg} kg. The same range applies when editing.</small></label><label className="field"><span>Date</span><input max={localDateKey()} onChange={e=>setDate(e.target.value)} required type="date" value={date}/></label>{error&&<p className="form-error" role="alert">{error}</p>}<div className="dialog-actions"><button className="button button--quiet" onClick={onClose} type="button">Cancel</button><button className="button button--primary" type="submit">Save weight</button></div></form>
  </DialogFrame>;
}

const newSet = () => ({ id:globalThis.crypto?.randomUUID?.()??String(Math.random()), reps:"", weightKg:"0" });
const newExercise = () => ({ id:globalThis.crypto?.randomUUID?.()??String(Math.random()), name:"", sets:[newSet()] });

export function WorkoutDialog({ initialWorkout, onSave, onClose }) {
  const [name,setName]=useState(initialWorkout?.name??"");
  const [date,setDate]=useState(initialWorkout?.date??localDateKey());
  const [duration,setDuration]=useState(initialWorkout?.durationMinutes??"");
  const [rpe,setRpe]=useState(initialWorkout?.rpe??"");
  const [exercises,setExercises]=useState(()=>initialWorkout?.exercises?.length?initialWorkout.exercises.map(ex=>({...ex,sets:ex.sets?.length?ex.sets.map(s=>({...s})): [newSet()]})):[newExercise()]);
  const [error,setError]=useState("");
  function changeExercise(id,field,value){setExercises(current=>current.map(ex=>ex.id===id?{...ex,[field]:value}:ex));}
  function changeSet(exerciseId,setId,field,value){setExercises(current=>current.map(ex=>ex.id===exerciseId?{...ex,sets:ex.sets.map(set=>set.id===setId?{...set,[field]:value}:set)}:ex));}
  function submit(event){event.preventDefault();const entry={id:initialWorkout?.id??globalThis.crypto?.randomUUID?.()??String(Date.now()),name:name.trim(),date,durationMinutes:duration===""?null:Number(duration),rpe:rpe===""?null:Number(rpe),exercises:exercises.map(ex=>({...ex,name:ex.name.trim(),sets:ex.sets.map(set=>({...set,reps:set.reps===""?"":Number(set.reps),weightKg:set.weightKg===""?"":Number(set.weightKg)}))}))};const result=validateWorkout(entry);if(!result.valid){setError(result.error);return;}onSave(entry);}
  return <DialogFrame title={initialWorkout?"Edit workout":"Log a workout"} description="Record the session you completed. Nothing here feeds the food recommendation prototype." onClose={onClose} wide>
    <form className="prototype-form workout-form" noValidate onSubmit={submit}>
      <div className="form-grid"><label className="field field--full"><span>Session name</span><input autoFocus maxLength={60} onChange={e=>setName(e.target.value)} placeholder="Strength session" required value={name}/></label><label className="field"><span>Date</span><input max={localDateKey()} onChange={e=>setDate(e.target.value)} required type="date" value={date}/></label><label className="field"><span>Duration (optional)</span><span className="input-unit"><input min="1" onChange={e=>setDuration(e.target.value)} placeholder="45" type="number" value={duration}/><b>min</b></span></label><label className="field"><span>Effort (optional)</span><span className="input-unit"><input max="10" min="1" onChange={e=>setRpe(e.target.value)} placeholder="7" step="1" type="number" value={rpe}/><b>/ 10</b></span></label></div>
      <div className="exercise-editor-heading"><div><h3>Exercises and sets</h3><p>Reps and load reflect your entry; no workout data is used for meal ranking.</p></div><button className="button button--quiet button--small" onClick={()=>setExercises(current=>[...current,newExercise()])} type="button"><Icon name="plus" size={16}/> Add exercise</button></div>
      <div className="exercise-editor-list">{exercises.map((exercise,index)=><section className="exercise-editor" key={exercise.id}><div className="exercise-editor-top"><label className="field"><span>Exercise {index+1}</span><input onChange={e=>changeExercise(exercise.id,"name",e.target.value)} placeholder="e.g. Goblet squat" required value={exercise.name}/></label><button className="icon-button icon-button--quiet" aria-label={`Remove exercise ${index+1}`} onClick={()=>setExercises(current=>current.filter(ex=>ex.id!==exercise.id))} type="button"><Icon name="trash" size={17}/></button></div><div className="set-header"><span>Set</span><span>Reps</span><span>Weight (kg)</span><span/></div>{exercise.sets.map((set,setIndex)=><div className="set-row" key={set.id}><span>{setIndex+1}</span><input aria-label={`Exercise ${index+1} set ${setIndex+1} reps`} min="1" onChange={e=>changeSet(exercise.id,set.id,"reps",e.target.value)} placeholder="8" required type="number" value={set.reps}/><input aria-label={`Exercise ${index+1} set ${setIndex+1} weight in kilograms`} min="0" onChange={e=>changeSet(exercise.id,set.id,"weightKg",e.target.value)} placeholder="0" required step="0.5" type="number" value={set.weightKg}/><button className="icon-button icon-button--quiet" aria-label={`Remove set ${setIndex+1}`} disabled={exercise.sets.length===1} onClick={()=>changeExercise(exercise.id,"sets",exercise.sets.filter(s=>s.id!==set.id))} type="button"><Icon name="close" size={16}/></button></div>)}<button className="text-action" onClick={()=>changeExercise(exercise.id,"sets",[...exercise.sets,newSet()])} type="button"><Icon name="plus" size={15}/> Add set</button></section>)}</div>
      {error&&<p className="form-error" role="alert">{error}</p>}<div className="dialog-actions"><button className="button button--quiet" onClick={onClose} type="button">Cancel</button><button className="button button--primary" type="submit">Save workout</button></div>
    </form>
  </DialogFrame>;
}

export function AddActionSheet({ onClose, onAddMeal, onAddWeight, onAddWorkout }) {
  return <DialogFrame title="What are we adding?" description="Choose a log to update your local progress." onClose={onClose}><div className="action-sheet-list"><button onClick={onAddMeal} type="button"><span className="action-sheet-icon"><Icon name="plate"/></span><span><strong>Log a meal</strong><small>Search foods and add a portion</small></span><Icon name="arrow" size={18}/></button><button onClick={onAddWeight} type="button"><span className="action-sheet-icon"><Icon name="progress"/></span><span><strong>Log weight</strong><small>Optional entry for your own history</small></span><Icon name="arrow" size={18}/></button><button onClick={onAddWorkout} type="button"><span className="action-sheet-icon"><Icon name="dumbbell"/></span><span><strong>Log a workout</strong><small>Exercises, sets, reps and load</small></span><Icon name="arrow" size={18}/></button></div></DialogFrame>;
}
