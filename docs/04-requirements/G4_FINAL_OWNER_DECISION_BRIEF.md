# PlateCoach — G4 Final Owner Decision Brief

> **Historical brief — superseded.** This was prepared before the owner-approved downstream-gate governance revision. Consult `OPEN_DECISIONS.md` and `RELEASE_GATE_REGISTER.md` for current G4 criteria and gate status.

**Status:** Historical advisory brief. On 2026-11-20, the owner approved the recommended product directions for OD-05/13/14/15 and provisionally approved OD-21; the source-of-truth status is now in `OPEN_DECISIONS.md` and `DECISION_LOG.md`. The option questions below are preserved as the pre-decision record and are superseded by that approval. External reviews remain pending; this brief is not professional legal, privacy, nutrition, or medical approval.

**Prepared:** 2026-11-20  
**Source decisions:** `OPEN_DECISIONS.md` OD-05, OD-13, OD-14, OD-15, OD-21.  
**Relevant requirements:** `FUNCTIONAL_REQUIREMENTS.md`, `NON_FUNCTIONAL_REQUIREMENTS.md`, `SECURITY_PRIVACY_SAFETY_REQUIREMENTS.md`, `DATA_REQUIREMENTS.md`, `ML_REQUIREMENTS.md`, `API_CONTRACT_DRAFT.md`, `PRELIMINARY_DOMAIN_MODEL.md`, and AC-04, AC-18, AC-24, AC-35, AC-42, AC-45, AC-46, AC-48, AC-49, AC-51.

## Guardrails that remain in force

- First release includes a genuinely trained nutrition-focused food recommender. Workout tracking remains a separate P0 capability; workout/recovery data must not enter first-release recommendation queries, features, training, inference, or ranking. Recovery check-in collection remains deferred.
- Age eligibility 18+, required P0 weight tracking without a daily/recent-entry gate, ₹0 initial development spend, and balanced development priority remain approved.
- No calorie estimate is clinically precise. Do not invent thresholds, retention periods, consent records, legal conclusions, or reviewed safety copy to close a decision.
- Any choices below require explicit owner decision; where noted, they also require qualified review before the related safety acceptance or real-user release.

## OD-05 — Nutrition and meal-size guardrails

**Exact unresolved question:** “Finalize meal distribution and safe meal-size policy.” The approved direction is user-configurable per-occasion kcal budgets, with no universal schedule or percentages. Numeric nutrition guardrails and meal-size limits still require qualified review and owner approval before safety acceptance.

**Why G4 needs it:** FR-018 and FR-031 define meal occasion, daily remaining budget, optional allocations and meal-size context. SAFE-003/SAFE-007 and AC-18/AC-49 require safe behavior when goals, budgets, meal preferences and restrictions conflict. Without reviewed bounds and conflict rules, the product cannot substantiate that a suggested portion or target is safe.

| Option | Consequence |
|---|---|
| A. Keep the approved user-set kcal allocation direction; defer numeric portion/meal-size bands until reviewed. | Preserves personalization and avoids invented thresholds. Safety acceptance for portion-sensitive recommendations remains blocked; the affected recommendation behavior must not be represented as safety-approved. |
| B. Have a qualified nutrition professional review the use cases and propose meal-occasion/portion guardrails; owner then accepts or revises them. | Enables testable deterministic rules after review. Requires reviewer availability and evidence appropriate to the intended population; no threshold is assumed in advance. |
| C. Revise first-release scope to withhold meal-size guidance until guardrails are approved, while retaining the trained nutrition ranker and user-configured daily/occasion budgets only where safely supported. | Reduces risk but changes the approved recommendation behavior and may reduce useful ranking. Requires an explicit owner scope change and revised acceptance criteria. |

**Recommended default:** Option A as the interim state, followed by Option B before safety acceptance. Keep user-controlled allocations as deterministic context, but do not invent meal bands or imply a recommendation is safe where the reviewed policy cannot determine eligibility. This does **not** close OD-05 or AC-49.

**Impacts if selected:** FR-018/031 and DATA-003 can retain the user-controlled allocation semantics. Any reviewed bounds/conflict precedence would be added to SAFE-003/007, the recommendation API's deterministic suitability/eligibility contract, the meal-allocation policy in the domain model, and AC-18/49 fixtures. Option C would also require revising the first-release scope, user journey and model/API response behavior.

**Decision authority:** Product owner decides the product behavior and scope. **Qualified nutrition review is required** for numeric nutrition/portion guardrails; owner approval alone does not make clinical or nutrition thresholds qualified.

**Can specify now:** No universal schedule or percentage; allocations are optional, user-configured kcal budgets, do not change the daily target, and cannot exceed it in aggregate. Keep hard restrictions dominant and do not fabricate nutrition facts. **Blocked:** numerical safe limits and passing safety acceptance for meal-size behavior until qualified review and owner approval.

## OD-13 — Retention/deletion and model-data lifecycle

**Exact unresolved question:** Select retention, deletion SLA, backup window, data region and support access; no policies or vendor region are approved.

**Why G4 needs it:** SPS-007, NFR-004/015, AC-24/35/42/48/51 and the domain model require user access/export/deletion, live-record removal, backup-retention disclosure, restore behavior and lifecycle treatment for recommendation exposures, feedback, derived features and model lineage. A deletion promise cannot be tested or accurately described until those lifecycle boundaries are defined.

| Option | Consequence |
|---|---|
| A. Specify a field-level lifecycle policy now, but leave periods/region/support access unset until legal/privacy and provider review; prohibit real-user data meanwhile. | Makes purposes and required lifecycle events testable without inventing durations. G4 or real-user readiness remains blocked wherever required values are unresolved. |
| B. Propose explicit retention/deletion/backup periods, region and support-access rules for qualified privacy/legal review, then obtain owner approval. | Produces concrete acceptance targets and API notices, but proposed durations/regions are not valid until reviewed against law, vendor terms and operational capability. |
| C. Keep data local and synthetic for development; do not operate a real-user service until a selected provider and reviewed lifecycle policy satisfy deletion, backup and access controls. | Fits the ₹0/no-real-user-data constraint and avoids unsupported promises. It blocks pilot/production and does not by itself finish the policy required for a real-user release. |

**Recommended default:** Combine A and C now; use synthetic/local data only until the owner has reviewed provider-specific terms and a qualified privacy/legal reviewer has considered the lifecycle. Do not promise an SLA or deletion-from-backups date yet.

**Impacts if selected:** SPS-001/007 and NFR-004/015 need concrete lifecycle fields and approved targets. The API must describe export/deletion request status and accurate backup caveats. Data entities should retain purpose, source/consent linkage and deletion lineage where necessary. Model/data manifests must support tracing personal training events to derived features/artifacts; AC-24/35/42/48/51 need corresponding live-store, backup, lineage and restore evidence. Data region and support access affect provider selection at G6, but do not select a provider now.

**Decision authority:** Product owner sets product retention and support-access policy. **Privacy/legal review is required** for applicable obligations, notices, region, processors, deletion and backup handling; provider/operations review is required to confirm what can actually be performed.

**Can specify now:** Lifecycle categories and operations—access, correction, export, deletion request, live deletion, backup expiry disclosure and model-lineage handling—plus a rule that user data is not collected in a real-user setting pending approval. **Blocked:** numeric SLAs/retention periods, region, support privileges and a production deletion guarantee until qualified review and provider capability are known.

## OD-14 — Consent

**Exact unresolved question:** Approve the account, research and model-training consent model. First-party recommendation feedback is future data; separate owner authorization is required before collection.

**Why G4 needs it:** SPS-002, ML-006, DATA-004 and AC-48 distinguish service operation, recommendations, analytics, optional model training and research; they require purpose-specific permission, withdrawal, and downstream treatment of source events, derived features and artifacts. Consent also affects whether feedback can be collected for service use, evaluation or training.

| Option | Consequence |
|---|---|
| A. Separate required service notices/processing from optional analytics and separate affirmative model-training consent; keep research consent distinct. | Best matches purpose limitation and existing requirements. Adds consent state/version, withdrawal UX and downstream lineage controls. Exact legal basis and notices still need review. |
| B. Do not use first-party personal feedback for model training in the first release; train only on separately rights-cleared permitted data, while separately deciding what feedback is collected for product service. | Narrows consent and deletion complexity for model training, but limits learning from product users. Does not waive service-processing notices or other applicable consent obligations. |
| C. Bundle model training and analytics into a single required account consent. | Simplifies interface but conflicts with the current purpose-specific/optional-consent requirement and risks coercive or invalid consent. Requires requirements revision and legal/privacy review; not recommended. |

**Recommended default:** Option A, with Option B as the conservative fallback if consent, rights or lineage cannot be implemented and reviewed in time. No first-party event is used for training without separate affirmative permission and the required owner authorization. This brief does not authorize feedback collection or research.

**Impacts if selected:** Signup/onboarding and settings need purpose-separated notices and consent status/version; API contracts need consent read/update/withdraw operations and must reject model-training export when consent is absent/revoked; the data model needs purpose, notice version, timestamp and revocation event; the ML pipeline needs consent filtering and lineage. AC-48 and data inventory AC-51 must test withdrawal and downstream effects. Choosing B means model jobs exclude first-party personal events; choosing C would require explicit changes to SPS-002/ML-006/AC-48 and professional review.

**Decision authority:** Product owner chooses purposes and product defaults. **Privacy/legal review is required** for lawful bases, notice wording, consent validity, withdrawal, analytics/research separation and applicable jurisdiction. Security/ML owners must verify technical enforcement; they cannot approve legal sufficiency.

**Can specify now:** Training is off unless purpose-specific consent and rights are established; consent withdrawal must stop subsequent use; feedback collection needs separate authorization. **Blocked:** production consent copy/flow and any first-party feedback collection or training until owner authorization and privacy/legal review.

## OD-15 — Qualified-reviewed escalation language

**Exact unresolved question:** Approve exact safety boundaries and escalation copy. The existing boundary excludes clinical, diagnostic and injury advice; wording requires qualified human review.

**Why G4 needs it:** SAFE-003/004/007 and AC-49 require the app to withhold unsafe goals/recommendations, avoid diagnosis/treatment/injury clearance, handle medical or injury concerns, and apply human-reviewed conflict policy. The system needs an approved response state and wording before tests can assert safe behavior.

| Option | Consequence |
|---|---|
| A. Do not generate a clinical/injury recommendation; return a neutral scope-limit state and direct the user to appropriate qualified help using copy reviewed for intended jurisdiction/population. | Clear, conservative product behavior. Still requires a qualified reviewer to approve final wording and its escalation level. |
| B. Use a clinician-reviewed decision table for defined high-risk request categories, with reviewed messages and a conservative no-recommendation fallback for unclassified cases. | More actionable and testable, but requires suitable qualified review, clear scope and maintenance; it must not imply diagnosis or triage capability. |
| C. Allow model-generated health/injury explanations with a generic disclaimer. | Unpredictable and may still give prohibited advice; does not meet SAFE-004/AC-49. Not recommended and would require scope reconsideration plus substantive safety review. |

**Recommended default:** Option A as the interim product rule, with no generated clinical or injury advice. Keep the user-facing text as a clearly marked copy placeholder until a qualified reviewer approves the final language. Do not treat an LLM/model-generated phrase or this recommendation as professional approval.

**Impacts if selected:** SAFE-004 and SAFE-007 need approved categories, precedence and fallback behavior; the API should return a bounded safety state/reason code rather than improvised medical text; the domain model need not store medical details unless an independently approved purpose requires them. AC-49 should test the approved decision table and exact reviewed copy. Do not collect recovery check-ins as part of this change.

**Decision authority:** Product owner decides scope and fallback behavior. **Qualified medical/clinical review is required** for escalation categories and exact health/injury wording. Legal/privacy review may also be needed for jurisdiction-specific notices.

**Can specify now:** No diagnosis, treatment, injury clearance or medical advice; no unsafe recommendation; unclassified high-risk inputs fall back without a recommendation. **Blocked:** exact message text, clinical category definitions and passing AC-49 until qualified review and owner approval.

## OD-21 — Formula semantics and safe alternative path

**Exact unresolved question:** Confirm deterministic calorie-formula input semantics and supported sex-formula parameters. The inspected Phase 1 calculator uses Mifflin–St Jeor male/female constants, age in years, height in cm, weight in kg, listed activity factors, goal adjustments and a 30/40/30 macro split. The requirements say not to equate the formula parameter with gender identity or claim clinical precision, and require a safe alternative when neither variant is appropriate.

**Why G4 needs it:** FR-004, SAFE-001 and AC-04 require a disclosed and testable calculation path, provenance, caveats and a no-silent-substitution behavior. Goals and remaining calorie/macro context can inform the recommender; an unsupported target or hidden formula assumption would propagate into nutrition recommendations.

| Option | Consequence |
|---|---|
| A. Retain the current two Mifflin–St Jeor formula variants with explicit neutral “formula parameter” wording; let the user select one or decline. If declined/not appropriate, do not calculate a personalized target; allow non-target-dependent tracking where feasible. | Preserves the existing deterministic calculator for users selecting a supported variant, avoids inferring a parameter, and is consistent with current FR-004. Some target-based features may be unavailable without a target. Requires qualified review of suitability and language. |
| B. Replace or supplement the formula with another professionally reviewed method/input pathway, with clear validation and provenance. | Could better serve users for whom current variants are unsuitable, but requires evidence, additional requirements, testing and possibly new inputs. Do not choose a replacement formula without review. |
| C. Require every user to choose one of the two current variants and always provide a target. | Simplifies implementation but removes the no-substitution/safe alternative path and may misrepresent applicability. Conflicts with current FR-004 and is not recommended. |

**Recommended default:** Option A provisionally, subject to qualified nutrition/product review. Preserve the exact current equations only as estimates, label inputs and formula version, distinguish formula parameter from identity, offer a decline/no-target route, and do not silently substitute. Do not describe the result as clinically precise.

**Impacts if selected:** The profile/goal UI must explain the parameter and allow a user to decline; API goal input must represent the selected variant or an explicit unavailable/no-target state; GoalVersion should retain formula/version and input provenance; the recommender must handle a missing target honestly and avoid inventing a budget. AC-04 should test both variants, no intermediate rounding, decline/no-target and no silent substitution. Option B requires new FR/API/domain/AC work after review; Option C requires relaxing FR-004 and explicit owner approval.

**Decision authority:** Product owner chooses the available product path and whether a target is optional. **Qualified nutrition review is required** for formula suitability, limitations and alternatives. Privacy review may be needed if new sensitive inputs are proposed.

**Can specify now:** Existing equations and units as a documented implementation baseline; estimate caveat; formula version/input provenance; no inference from gender identity; no silent substitute. **Blocked:** final supported-parameter semantics, suitability claim, safe alternative and passing AC-04 until qualified review and owner decision.

**Gate note:** These are recommendations for owner consideration. No OD status has changed. Do not close G4 or proceed on the assumption that professional reviews have occurred.

## Owner questions requiring answers

### Product-owner decisions

1. **OD-05:** Will you retain the already-recorded user-configurable per-occasion kcal direction and keep numeric guardrails/safety acceptance blocked until qualified nutrition review, or explicitly revise the meal-size recommendation scope?
2. **OD-13:** Approve the field-level lifecycle policy direction (local/synthetic-only until reviewed, or a proposal to take to privacy/legal review). Which user-record, feedback, feature and model-lineage deletion outcomes must the product guarantee? Periods, region and access roles await review/provider facts.
3. **OD-14:** Choose separate optional consent for analytics and personal-event model training, with research separately authorized, or prohibit first-party personal-event training in the first release. Confirm that no feedback/research collection is authorized by this choice alone.
4. **OD-15:** Choose the no-recommendation/scope-limit product behavior for medical/injury issues and whether to seek a qualified reviewer for option A or B. The owner can choose scope but cannot approve the clinical wording on a reviewer's behalf.
5. **OD-21:** Confirm whether to retain the current two formula variants with an explicit decline/no-target route, or defer targets for users who cannot use them until a reviewed alternative is available.

### Decisions requiring professional review before finalization

- **Nutrition:** What meal-size/nutrition guardrails and conflict policy are supportable for the intended users? Qualified nutrition review is required before numeric values or safety acceptance are finalized.
- **Privacy/legal:** Is the proposed 18+ attestation and proposed consent/retention/deletion/backup/region/support-access approach appropriate for the actual launch jurisdiction and selected provider? Qualified review is required; no legal conclusion is made here.
- **Medical/clinical:** Which escalation categories and exact messages are appropriate for health/injury concerns? Qualified medical/clinical review is required before final copy or AC-49 approval.
- **Formula/nutrition:** Are the current formula parameters and proposed no-target path suitable, and what alternative should be offered if not? Qualified nutrition review is required; no formula is described as clinically precise.

