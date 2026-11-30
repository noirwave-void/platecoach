import test from "node:test";
import assert from "node:assert/strict";
import { ApiError, createApiClient } from "./http.ts";

test("API client obtains a current bearer token and sends no client identity", async () => {
  let captured;
  const client = createApiClient({
    baseUrl: "http://localhost:8000/",
    getAccessToken: async () => "verified-session-token",
    fetchImpl: async (url, init) => {
      captured = { url, init };
      return new Response(JSON.stringify({ status: "no_target", modelVersion: null, recommendations: [] }), { status: 200 });
    },
  });

  const result = await client.request("v1/recommendations", { method: "POST", body: JSON.stringify({ localDate: "2026-11-20" }) });
  assert.equal(captured.url, "http://localhost:8000/v1/recommendations");
  assert.equal(captured.init.headers.get("Authorization"), "Bearer verified-session-token");
  assert.equal(captured.init.credentials, "omit");
  assert.equal(JSON.stringify(result).includes("user_id"), false);
});

test("API client fails closed when there is no authenticated session", async () => {
  let fetched = false;
  const client = createApiClient({ baseUrl: "http://localhost:8000", getAccessToken: async () => null, fetchImpl: async () => { fetched = true; throw new Error("unexpected fetch"); } });
  await assert.rejects(client.request("v1/recommendations"), (error) => error instanceof ApiError && error.status === 401);
  assert.equal(fetched, false);
});

test("API client maps safe error fields without exposing raw response content", async () => {
  const client = createApiClient({
    baseUrl: "http://localhost:8000",
    getAccessToken: async () => "token",
    fetchImpl: async () => new Response(JSON.stringify({ error: { code: "invalid_request", message: "Check the date.", request_id: "req-1" }, internal: "secret detail" }), { status: 422 }),
  });
  await assert.rejects(client.request("v1/recommendations"), (error) => {
    assert.equal(error.status, 422);
    assert.equal(error.code, "invalid_request");
    assert.equal(error.message, "Check the date.");
    assert.equal(error.requestId, "req-1");
    assert.equal(error.message.includes("secret detail"), false);
    return true;
  });
});
