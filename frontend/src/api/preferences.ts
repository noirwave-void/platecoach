import { createApiClient } from "./http.ts";

export type PreferenceOutcome = "prefer_a" | "prefer_b" | "neither" | "no_preference" | "skipped";
export function preferenceClient(getAccessToken: () => Promise<string | null>, baseUrl = "/api", fetchImpl = fetch) {
  const client = createApiClient({ baseUrl, getAccessToken, fetchImpl });
  return {
    status: async () => {
      try { return await client.request<any>("/v1/preferences/model"); }
      catch (error) {
        if ((error as {status?:number}).status === 503) return { mode:"disabled", authorized:false, directional_support:0, unavailable:true };
        throw error;
      }
    },
    initialize: () => client.request<any>("/v1/preferences/model", { method: "POST" }),
    recommendations: (date: string) => client.request<any>("/v1/recommendations", {
      method: "POST", body: JSON.stringify({ local_date: date, time_zone: Intl.DateTimeFormat().resolvedOptions().timeZone, occasion: "lunch" }),
    }).then(result => result.recommendations ? result : {
      ...result, mode:"disabled", fallback:"deterministic", presentation:null,
      recommendations:(result.items || []).map((row: any) => ({ ...row, display_name:row.food?.name || row.candidate_id })),
    }),
    feedback: (presentationId: string, outcome: PreferenceOutcome) => client.request<any>("/v1/preferences/feedback", {
      method: "POST", body: JSON.stringify({ presentation_id: presentationId, outcome }),
    }),
    reset: () => client.request<any>("/v1/preferences/model", { method: "DELETE" }),
    withdraw: () => client.request<any>("/v1/preferences/consent", { method: "DELETE" }),
  };
}
