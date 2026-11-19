# PlateCoach Risk Register

| ID | Risk | Likelihood | Impact | Mitigation | Owner | Status |
|---|---|---:|---:|---|---|---|
| R-01 | Product scope and target audience are not yet approved for this blueprint | Medium | High | Resolve at G1 before requirements and architecture are treated as committed | Project owner | Open |
| R-02 | Real Food.com dataset files and ML pipeline are absent from this checkout | High | High | Obtain the actual source files and pipeline; report no metrics until executed on real data | Project owner / developer | Open |
| R-03 | Nutrition percentage daily value may be misinterpreted as grams | Medium | High | Verify against the exact dataset card before nutrition conversion or user-facing claims | Developer | Open |
| R-04 | Untracked deployment, status, and Supabase paths may contain user work | Medium | Medium | Preserve them; inspect and record before any cleanup or restructuring | Developer | Open |
| R-05 | Phase 1 frontend stores data in browser session storage, so cross-device persistence is not available | High | Medium | Treat persistence as an unbuilt requirement until backend integration is designed and implemented | Developer | Open |
