from decimal import Decimal

import pytest

from platecoach_domain.nutrition import FoodBasis, NUTRIENTS
from platecoach_domain.recommendations import Candidate, deterministic_fallback, prepare_candidates, training_example


def candidate(food_id, *, kcal=200, protein=10, allergens=(), tags=(), occasions=(), ingredients=()):
    food = FoodBasis(
        food_id=food_id, name=food_id, basis_quantity=Decimal("100"), basis_unit="g",
        nutrients={"calories_kcal": Decimal(kcal), "protein_g": Decimal(protein),
                   "carbohydrate_g": Decimal(20), "fat_g": Decimal(5)},
        source_id="fdc", source_version="snapshot-1",
    )
    return Candidate(food, Decimal("100"), "g", frozenset(allergens), frozenset(tags),
                     frozenset(occasions), frozenset(ingredients))


def test_hard_exclusions_and_remaining_budget_are_applied_before_ranker():
    candidates = [candidate("ok", tags=("vegan",)), candidate("milk", allergens=("dairy",)),
                  candidate("peanut", tags=("vegan",), ingredients=("peanut",)),
                  candidate("too-many-calories", kcal=500)]
    features = prepare_candidates(candidates, targets=dict(zip(NUTRIENTS, [300, 30, 50, 15])),
                                  consumed=dict(zip(NUTRIENTS, [50, 2, 5, 1])),
                                  excluded_allergens=("Dairy",), excluded_ingredients=("Peanut",),
                                  required_dietary_tags=("vegan",), preferred_dietary_tags=("vegan",),
                                  occasion="lunch")
    assert [row["candidate_id"] for row in features] == ["ok"]
    assert features[0]["feature_schema_version"] == "nutrition-candidate-v1"
    assert "workout" not in str(features[0]).lower()


def test_no_target_does_not_invent_a_budget_and_fallback_is_stable():
    features = prepare_candidates([candidate("b"), candidate("a", protein=20)], targets=None,
                                 consumed=dict(zip(NUTRIENTS, [0, 0, 0, 0])))
    ranked = deterministic_fallback(features)
    assert [row["candidate_id"] for row in ranked] == ["a", "b"]
    assert ranked[0]["ranking_mode"] == "deterministic_fallback"
    assert ranked[0]["remaining_nutrients"] is None


def test_external_training_examples_require_explicit_semantics_and_reject_workout_features():
    valid = training_example(source_user_key="external-u1", candidate_id="recipe-4", label=5,
                             label_semantics="explicit_rating_1_to_5", source_version="rights-audited-v1",
                             timestamp="2026-01-01T00:00:00Z", features={"occasion": "dinner"},
                             rights_audit={"audit_id": "audit-1", "source_key": "source-1",
                                           "status": "approved", "permitted_uses": ["training", "evaluation"]})
    assert valid["training_data_origin"] == "external_rights_audited_only"
    with pytest.raises(ValueError, match="workout"):
        training_example(source_user_key="u", candidate_id="c", label=1, label_semantics="rating",
                         source_version="v1", timestamp="2026-01-01T00:00:00Z", features={"workout_count": 2},
                         rights_audit={"audit_id": "audit-1", "source_key": "source-1",
                                       "status": "approved", "permitted_uses": ["training", "evaluation"]})
    with pytest.raises(ValueError, match="timestamp"):
        training_example(source_user_key="u", candidate_id="c", label=1, label_semantics="rating",
                         source_version="v1", timestamp=None, features={})
    with pytest.raises(ValueError, match="rights audit"):
        training_example(source_user_key="u", candidate_id="c", label=1, label_semantics="rating",
                         source_version="v1", timestamp="2026-01-01T00:00:00Z", features={})


@pytest.mark.parametrize('macros',[(115,5,68),(115,0,0),(-10,-50,-20),(300,400,200)])
def test_macros_are_objectives_not_eligibility_vetoes(macros):
    rows=prepare_candidates([candidate('tofu',tags=('vegan',))],targets=dict(zip(NUTRIENTS,[1100,*[max(0,m) for m in macros]])),consumed=dict(zip(NUTRIENTS,[0,*[max(0,-m) for m in macros]])),required_dietary_tags=['vegan'])
    assert len(rows)==1
    assert rows[0]['macro_deviations']['carbohydrate_g']==max(0,20-max(0,macros[1]))

@pytest.mark.parametrize('calories',[0,-100,10])
def test_exhausted_or_too_small_calorie_budget_never_forces_a_meal(calories):
    from dataclasses import replace
    food=replace(candidate('tofu'),portion_scales=(Decimal('.25'),Decimal(1),Decimal('1.5')))
    assert not prepare_candidates([food],targets=dict(zip(NUTRIENTS,[max(0,calories),115,5,68])),consumed=dict(zip(NUTRIENTS,[max(0,-calories),0,0,0])))

def test_adaptive_portion_and_unknown_allergen_evidence_remain_consistent():
    from dataclasses import replace
    food=replace(candidate('tofu',tags=('vegan',)),portion_scales=(Decimal('.25'),Decimal('.5'),Decimal(1),Decimal('1.5')))
    context=dict(targets=dict(zip(NUTRIENTS,[110,115,0,0])),consumed=dict.fromkeys(NUTRIENTS,0))
    row=prepare_candidates([food],**context)[0]
    assert row['quantity']==50 and row['nutrients']['calories_kcal']==100
    assert row['nutrients']['protein_g']==5
    assert not prepare_candidates([replace(food,allergen_evidence_known=False)],**context,excluded_allergens=['soy'])
    assert not prepare_candidates([replace(food,dietary_tags=frozenset())],**context,required_dietary_tags=['vegan'])
