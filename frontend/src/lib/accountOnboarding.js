// Genuine onboarding starts from explicit empty fields, never from demo state.
export function freshOnboarding(){return {profile:{name:'',age:'',sex:'',heightCm:'',weightKg:''},activityId:'',goalId:'',dietaryPattern:'non_vegetarian',targets:null};}
export function validateOnboardingDetails(profile){
  if(!['female','male'].includes(profile.sex))throw new Error('Select the sex used for your calorie estimate.');
  for(const [key,min,max,label] of [['age',18,110,'Age'],['heightCm',100,250,'Height in cm'],['weightKg',25,350,'Weight in kg']]){
    const value=Number(profile[key]);
    if(!Number.isFinite(value)||value<min||value>max)throw new Error(`${label} must be between ${min} and ${max}.`);
  }
}
export function oauthCallbackError(url){
  const parsed=new URL(url),hash=new URLSearchParams(parsed.hash.slice(1));
  const code=parsed.searchParams.get('error')||hash.get('error');
  if(!code)return '';
  return code==='access_denied'?'Google sign-in was cancelled or access was denied. Try again or use email.':'Sign-in could not be completed. Please try again or use email.';
}
export function clearAuthCallback(){
  const url=new URL(location.href);
  if(url.searchParams.has('code')||url.searchParams.has('error')||url.hash)history.replaceState(null,'','/?journey=personal');
}
