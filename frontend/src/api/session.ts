import { createClient, type SupabaseClient } from "@supabase/supabase-js";

export function sessionProvider(auth: SupabaseClient["auth"]) {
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
      if (error) throw new Error("Sign-in failed. Check your details and try again.");
    },
    async signUp(email: string,password: string,redirectTo: string) {
      const {data,error}=await auth.signUp({email,password,options:{emailRedirectTo:redirectTo}});
      if(error)throw new Error('Account creation could not be completed. Check your details or try signing in.');
      return {userId:data.session?.user.id??null,needsConfirmation:!data.session};
    },
    async signOut() {
      const { error } = await auth.signOut({ scope: "local" });
      if (error) throw new Error("Sign-out could not be completed.");
    },
  };
}

export function createBrowserSession(url: string, publishableKey: string) {
  if (!url || !publishableKey || !publishableKey.startsWith("sb_publishable_")) return null;
  const client = createClient(url, publishableKey, {
    auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, flowType: "pkce" },
  });
  return sessionProvider(client.auth);
}
