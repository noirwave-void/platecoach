# ML-10 local pairwise pilot

The implementation is ready for owner and privacy/consent review. Genuine recruitment and collection await those approvals. The prepared catalogue contains 11 source-linked USDA cards, including idli, dosa, sambar, biryani and naan. Descriptions validate exact source identities and a 100 g edible-portion basis. They require review for participant interpretation and recipe variation. Allergen and ingredient evidence is unknown and applicable exclusions therefore fail closed. Use this as a displayed preference survey without food consumption.

## Local procedure

Use the existing Python 3.11 environment and set PYTHONPATH=backend/src. Commands start with backend/.venv/Scripts/python.exe.

1. Run -m platecoach_ml.pairwise_catalog to prepare data/ml10/catalog.json.
2. Obtain actual owner and applicable privacy/consent approval before recruitment. Review cards, consent wording, storage access, retention, withdrawal and deletion. Set owner_approved, privacy_consent_approved and local_storage_reviewed true in data/ml10/approval.json only after approval. Include approval_reference and positive retention_days.
3. Obtain informed voluntary adult consent. Explain the task, individual learning, stored choices, ability to skip/stop, retention and withdrawal contact/process. Record adult_18_or_over and voluntary_consent true in data/ml10/consent.json, together with the approved consent text/version. Keep contact details outside session files.
4. Set context in data/ml10/context.json. Include an occasion and an explicit remaining budget keyed by calories_kcal, protein_g, carbohydrate_g and fat_g, plus any excluded_allergens, excluded_ingredients, required_tags and preferred_tokens. Budgets apply to the displayed 100 g portion. Missing evidence excludes foods under the relevant restriction. Avoid sensitive free text. At least ten foods must pass to supply 40 distinct pairs.
5. Run -m platecoach_ml.pairwise init --session data/ml10/p01.json --catalog data/ml10/catalog.json --approval data/ml10/approval.json --consent data/ml10/consent.json --context data/ml10/context.json.
6. Run -m platecoach_ml.pairwise collect --session data/ml10/p01.json. Enter prefer_a, prefer_b, neither, no_preference or skipped. Enter q to pause. Resume the same command and file. Use a new session for each participant.
7. Run -m platecoach_ml.pairwise evaluate --session data/ml10/p01.json after 40 presentations. Aggregate completed participant metrics using -m platecoach_ml.pairwise_summary followed by the session paths.

The pilot proposes 12 consenting adults, 20 support choices and 20 later evaluation choices each. Keep the occasion and portion basis consistent. Allow a break after support before later evaluation. Pair assignment and A/B order are randomized. The same unordered pair cannot appear in both phases. Evaluation predictions are saved before responses. The model freezes at the phase boundary. Each session holds a random participant key, both food cards and source/version hashes, context, order, presentation and response timestamps, and response. Files contain personal preference evidence in plaintext. Use a protected device and restricted-access local directory, apply the approved retention period, and delete the participant file and derived summaries upon withdrawal as specified in the consent terms. No automatic retention deletion is implemented.

## Learning and evaluation

The L2 pairwise logistic model uses A-minus-B feature differences. It reuses sparse name hashing and nutritional features with the existing eligibility function. It learns only from one participant’s explicit directional support responses. Neither records rejection of both foods. No preference records indifference. Skipped records an unanswered presentation. Those outcomes are retained separately and excluded from the directional likelihood. Report all outcome counts and directional coverage. A zero-history model predicts 0.5.

The solver uses penalty 1, a 300-iteration cap and maximum absolute gradient 1e-7. Nonconvergence raises an error. Baselines are expected random choice, a nonpersonalized equal-prior predictor, and explicit preferred-name-token rules frozen before collection. The simple population baseline avoids pooling first-party choices. Existing Food.com/Restrain models lack a verified mapping to these USDA cards and histories for pilot participants, so their comparison is unavailable pending a validated inference adapter.

Prespecified feasibility screening requires participant-macro directional accuracy >=0.65, an accuracy gain >=0.10 over the strongest baseline, log loss <=0.65, a log-loss reduction >=0.03, and positive lower 95% paired-gain confidence bounds. Use 2,000 participant bootstrap draws with seed 23 and at least 12 directional participants and 120 directional evaluation choices. Otherwise report inconclusive evidence or failed screening. These thresholds are implementation choices recorded before genuine evaluation collection. Future adaptation requires a fresh independent evaluation.

## Execution evidence

Four new synthetic workflow tests and the existing focused suites passed, 56 tests total with two existing missingness-fixture warnings. Tests cover solver convergence and A/B reversal, skipped/neither/indifference exclusion, eligibility and approval gates, distinct phase pairs, complete support/evaluation workflow, pending-presentation recovery and evaluation-label isolation. No genuine pilot responses or participant training results exist yet. The cards are under ignored data/ml10/. Existing rating datasets, models and locked tests were preserved. Food.com rights were not reclassified. No shared first-party training, hosted service, frontend change or paid service was performed.
