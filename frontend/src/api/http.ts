import type { ApiErrorBody } from "./contracts.ts";

export type AccessTokenProvider = () => Promise<string | null>;

export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly requestId: string | null;

  constructor(status: number, body?: Partial<ApiErrorBody>) {
    super(body?.message || "PlateCoach could not complete that request.");
    this.name = "ApiError";
    this.status = status;
    this.code = body?.code || "request_failed";
    this.requestId = body?.request_id || null;
  }
}

export interface ApiClientOptions {
  baseUrl: string;
  getAccessToken: AccessTokenProvider;
  fetchImpl?: typeof fetch;
}

/** Centralized bearer-token API access. Tokens are requested per call and never persisted here. */
export function createApiClient({ baseUrl, getAccessToken, fetchImpl = fetch }: ApiClientOptions) {
  const normalizedBase = baseUrl.replace(/\/+$/, "");

  return {
    async request<T>(path: string, init: RequestInit = {}): Promise<T> {
      const token = await getAccessToken();
      if (!token) throw new ApiError(401, { code: "unauthenticated", message: "Sign in to continue." });

      const headers = new Headers(init.headers);
      headers.set("Authorization", `Bearer ${token}`);
      if (init.body != null && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");

      const response = await fetchImpl(`${normalizedBase}${path.startsWith("/") ? path : `/${path}`}`, {
        ...init,
        headers,
        credentials: "omit",
      });

      if (!response.ok) {
        let body: Partial<ApiErrorBody> | undefined;
        try {
          const payload: unknown = await response.json();
          if (payload && typeof payload === "object" && "error" in payload) {
            const error = (payload as { error?: unknown }).error;
            if (error && typeof error === "object") body = error as Partial<ApiErrorBody>;
          }
        } catch { /* Do not leak raw upstream response bodies into UI errors. */ }
        throw new ApiError(response.status, body);
      }

      if (response.status === 204) return undefined as T;
      return await response.json() as T;
    },
  };
}



