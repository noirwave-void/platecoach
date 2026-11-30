// Genuine onboarding starts from explicit empty fields, never from demo state.
export function freshOnboarding(){return {profile:{name:'',age:'',sex:'',heightCm:'',weightKg:''},activityId:'',goalId:'',dietaryPattern:'non_vegetarian',targets:null};}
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
