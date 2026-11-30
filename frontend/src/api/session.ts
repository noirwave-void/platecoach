import { createClient, type SupabaseClient } from "@supabase/supabase-js";

export function authError(error: {code?:string;status?:number}|null|undefined) {
  const messages: Record<string,string> = {
    invalid_credentials:'Email or password is incorrect. Check your details, or use Google if that is how you registered.',
    email_not_confirmed:'Confirm your email before signing in. Check your inbox and spam folder.',
    user_already_exists:'An account with this email already exists. Choose Sign in instead.',
    email_exists:'An account with this email already exists. Choose Sign in instead.',
    over_email_send_rate_limit:'The email service limit was reached. Wait before retrying; repeated requests will not help.',
    over_request_rate_limit:'Too many attempts. Wait a few minutes before trying again.',
    weak_password:'Choose a stronger password with at least 12 characters.',
    signup_disabled:'New account registration is currently unavailable. Existing users can sign in.',
    email_address_invalid:'Enter a valid email address.',
    email_address_not_authorized:'The email service cannot send to this address yet. Contact the owner or try again after SMTP is configured.',
    provider_disabled:'Google sign-in is awaiting owner configuration. Please use email and password.',
  };
  return messages[error?.code||'']||(error?.status===429?messages.over_request_rate_limit:'Authentication could not be completed. Check your connection and try again.');
}
export function sessionProvider(auth: SupabaseClient["auth"], {googleEnabled=true}={}) {
  return {
    async getAccessToken(expectedUserId?: string) {
      const { data, error } = await auth.getSession();
      if (error || (expectedUserId && data.session?.user?.id !== expectedUserId)) return null;
      return data.session?.access_token ?? null;
    },
    async session() {
      const { data, error } = await auth.getSession();
      if (error) throw new Error("Session unavailable.");
      return data.session;
    },
    subscribe(callback: (session: { user: { id: string } } | null) => void) {
      const { data } = auth.onAuthStateChange((_event, session) => callback(session));
      return () => data.subscription.unsubscribe();
    },
    async signIn(email: string, password: string) {
      const { error } = await auth.signInWithPassword({ email, password });
      if (error) throw new Error(authError(error));
    },
    async signInWithGoogle(redirectTo: string) {
      if(!googleEnabled)throw new Error('Google sign-in is awaiting owner configuration. Please use email and password.');
      const target = new URL(redirectTo);
      if (target.search !== '?journey=personal' || target.pathname !== '/' || target.hash || target.username || target.password ||
          !(target.protocol === 'https:' || (target.protocol === 'http:' && ['localhost','127.0.0.1'].includes(target.hostname)))) {
        throw new Error('Invalid account callback URL.');
      }
      const {error} = await auth.signInWithOAuth({provider:'google',options:{redirectTo:target.href,scopes:'openid email profile'}});
      if(error)throw new Error(authError(error));
    },
    async signUp(email: string,password: string,redirectTo: string) {
      const {data,error}=await auth.signUp({email,password,options:{emailRedirectTo:redirectTo}});
      if(error)throw new Error(authError(error));
      if(data.user?.identities?.length===0)throw new Error('This email may already be registered. Choose Sign in, or check your confirmation email.');
      return {userId:data.session?.user.id??null,needsConfirmation:!data.session};
    },
    async signOut() {
      const { error } = await auth.signOut({ scope: "local" });
      if (error) throw new Error("Sign-out could not be completed.");
    },
  };
}

export function createBrowserSession(url: string, publishableKey: string,googleEnabled=false) {
  if (!url || !publishableKey || !publishableKey.startsWith("sb_publishable_")) return null;
  const client = createClient(url, publishableKey, {
    auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, flowType: "pkce" },
  });
  return sessionProvider(client.auth,{googleEnabled});
}
