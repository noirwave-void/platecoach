import { calculateDailyTargets } from "../lib/calculator.js";
import { createFoodItem } from "../lib/mealNutrition.js";
import { localDateKey } from "../lib/prototype.js";
import { demoSessionToken, demoApiOrigin } from './demoSession.js';
import {createBackendTransport,createAccountRequest} from './backendTransport.js';

export const PRESENTATION = import.meta.env.VITE_PRESENTATION_MODE === "1";
const API_ORIGIN=demoApiOrigin(import.meta.env.VITE_DEMO_API_ORIGIN||'');
const backend=createBackendTransport(API_ORIGIN);
export const warmBackend=backend.warm;
export const HOSTED_PRESENTATION=Boolean(API_ORIGIN);
export const DEMO_STORAGE_LABEL=HOSTED_PRESENTATION?'Saved · temporary demo':'Saved to local database';
export function accountRequest(provider,userId){
  return createAccountRequest(demoRequest,provider,userId);
}
export async function demoRequest(path, options = {}) {
  let response;
  try {
    response = await backend.send(`${API_ORIGIN||'/api'}/demo/${path}`, {
      ...options, headers: { "Content-Type": "application/json", "X-PlateCoach-Demo": "synthetic-presentation", ...(HOSTED_PRESENTATION&&options.headers?.['X-PlateCoach-Demo']!=='personal-temporary'?{'X-PlateCoach-Session':demoSessionToken()}:{}), ...options.headers },
    });
  } catch {
    throw new Error(HOSTED_PRESENTATION?'The free demonstration backend is waking up or did not respond. Wait a moment, then retry; demo data may reset after a server restart.':"The local backend did not respond. Keep the presentation terminal open, wait for its ready message, then try again.");
  }
  if (!response.ok) {
    let detail;try{detail=(await response.json()).detail;}catch{/* proxy failures may not be JSON */}
    const error=new Error(response.status===401?'Your account or demo session ended. Sign in again, or reopen the sample week.':response.status===409 ? (detail?.message || "That question changed. Load the current question to continue.") : response.status>=500?'The server is temporarily unavailable. Your current page has been kept; retry shortly.':"The request could not be saved. Review your entries and try again.");
    error.status=response.status;error.code=detail?.code;throw error;
  }
  return response.json();
}

export function sampleWeek(catalog) {
  const find = id => catalog.find(food => food.sourceFoodId === id);
  const item = (id, grams) => { const food=find(id); if (!food) throw new Error("Required USDA sample food is missing."); return createFoodItem(food, grams); };
  const profile={ name:"Alex Morgan", age:"28", sex:"female", heightCm:"168", weightKg:"68" };
  const targets=calculateDailyTargets({...profile,activityFactor:1.55,goal:"maintenance"});
  const meals=[],weights=[];
  for (let i=6;i>=0;i--) {
    const d=new Date();d.setDate(d.getDate()-i);const day=localDateKey(d);
    meals.push({id:crypto.randomUUID(),name:"Breakfast",title:"Yogurt & banana",localDate:day,createdAt:`${day}T08:00:00`,items:[item("2259793",180),item("173944",110)]});
    meals.push({id:crypto.randomUUID(),name:"Lunch",title:"Chicken & rice plate",localDate:day,createdAt:`${day}T13:00:00`,items:[item("171477",100+i*4),item("168878",130)]});
    if (i>0) meals.push({id:crypto.randomUUID(),name:"Dinner",title:"Lentils & rice",localDate:day,createdAt:`${day}T19:00:00`,items:[item("172421",180),item("168878",140)]});
    weights.push({id:crypto.randomUUID(),date:day,weightKg:Number((68.5-i*.04).toFixed(2))});
  }
  return {profile,targets,activityId:"moderately-active",goalId:"maintenance",dietaryPattern:"non_vegetarian",profileComplete:true,
    meals,weights,customFoods:[],coachFeedback:{},synthetic:true,
    workouts:[{id:crypto.randomUUID(),name:"Sample · full body strength",date:localDateKey(),durationMinutes:45,rpe:6,
      exercises:[{id:crypto.randomUUID(),name:"Goblet squat",sets:[{reps:10,weightKg:12},{reps:10,weightKg:12},{reps:8,weightKg:12}]}]}]};
}
