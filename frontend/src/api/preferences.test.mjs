import test from "node:test";
import assert from "node:assert/strict";
import { preferenceClient } from "./preferences.ts";
test("preference contract authenticates each operation and sends explicit outcomes", async () => {
  const calls = [];
  const api = preferenceClient(async () => "synthetic-token", "/api", async (url, init) => {
    calls.push({ url, method: init.method || "GET", body: init.body, authorization: init.headers.get("Authorization") });
    return new Response("{}", { status: 200 });
  });
  await api.status(); await api.initialize(); await api.recommendations("2026-11-29");
  for (const outcome of ["prefer_a","prefer_b","neither","no_preference","skipped"]) await api.feedback("presentation", outcome);
  await api.reset(); await api.withdraw();
  assert.equal(calls.length, 10);
  assert.ok(calls.every(c => c.authorization === "Bearer synthetic-token"));
  assert.deepEqual(JSON.parse(calls[2].body), { local_date: "2026-11-29", time_zone: Intl.DateTimeFormat().resolvedOptions().timeZone, occasion: "lunch" });
  assert.ok(calls.every(c => !c.body?.includes("user_id")));
  assert.equal(calls.at(-1).method, "DELETE");
});
test("missing authentication prevents preference network calls", async () => {
  const api = preferenceClient(async () => null, "/api", async () => { throw new Error("unexpected"); });
  await assert.rejects(api.status(), e => e.status === 401);
});
