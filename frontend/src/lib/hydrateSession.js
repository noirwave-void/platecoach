export function hydrateSession(saved,defaults){
  if(!saved||typeof saved!=='object'||Array.isArray(saved))return defaults;
  const result={...defaults,...saved,profile:{...defaults.profile,...saved.profile}};
  for(const key of ['meals','weights','workouts','customFoods'])result[key]=Array.isArray(saved[key])?saved[key]:[];
  result.coachFeedback=saved.coachFeedback&&typeof saved.coachFeedback==='object'?saved.coachFeedback:{};
  result.profileComplete=Boolean(saved.profileComplete&&saved.profile&&saved.targets);
  return result;
}
