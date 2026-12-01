"""Nutrition-only candidate filtering and deterministic ML feature preparation.

There is deliberately no fitted model here: the audited sources contain no
approved, rights-cleared interaction labels for a defensible trained ranker.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Iterable, Mapping, Sequence

from .nutrition import FoodBasis, NUTRIENTS, _decimal, remaining_nutrients, scale_food

FEATURE_SCHEMA_VERSION = "nutrition-candidate-v1"


@dataclass(frozen=True)
class Candidate:
    food: FoodBasis
    quantity: Decimal
    unit: str
    allergens: frozenset[str] = frozenset()
    dietary_tags: frozenset[str] = frozenset()
    supported_occasions: frozenset[str] = frozenset()
    ingredients: frozenset[str] = frozenset()
    allergen_evidence_known: bool = True
    ingredient_evidence_known: bool = True
    portion_scales: tuple[Decimal, ...] = ()


def nutrition_loss(nutrients, remaining):
    """Planning objective, not a clinical score or model confidence."""
    if remaining is None:return 0.0
    n={k:float(v) for k,v in nutrients.items()};r={k:float(v) for k,v in remaining.items()}
    deficit=lambda k,f:max(0,r[k]-n[k])/max(r[k],f)
    excess=lambda k,f:min(2,max(0,n[k]-max(0,r[k]))/max(abs(r[k]),f))
    return (.55*deficit('protein_g',25)+.35*deficit('calories_kcal',1)
            +.05*excess('carbohydrate_g',50)+.04*excess('fat_g',20)+.01*excess('protein_g',25))


def prepare_candidates(candidates: Iterable[Candidate], *,
                       targets: Mapping[str, object] | None,
                       consumed: Mapping[str, object],
                       excluded_allergens: Iterable[str] = (),
                       excluded_ingredients: Iterable[str] = (),
                       required_dietary_tags: Iterable[str] = (),
                       preferred_dietary_tags: Iterable[str] = (),
                       occasion: str | None = None) -> list[dict[str, object]]:
    """Filter hard constraints, then emit versioned, allow-listed features."""
    remaining = remaining_nutrients(targets, consumed)
    allergens = {value.casefold() for value in excluded_allergens}
    ingredients = {value.casefold() for value in excluded_ingredients}
    required = {value.casefold() for value in required_dietary_tags}
    preferred = {value.casefold() for value in preferred_dietary_tags}
    rows: list[dict[str, object]] = []
    for candidate in candidates:
        food = candidate.food
        if allergens and not candidate.allergen_evidence_known:
            continue
        if ingredients and not candidate.ingredient_evidence_known:
            continue
        if allergens.intersection(value.casefold() for value in candidate.allergens):
            continue
        if ingredients.intersection(value.casefold() for value in candidate.ingredients):
            continue
        tags = {value.casefold() for value in candidate.dietary_tags}
        if required and not required.issubset(tags):
            continue
        occasions = {value.casefold() for value in candidate.supported_occasions}
        if occasion and occasions and occasion.casefold() not in occasions:
            continue
        choices=[]
        for multiplier in candidate.portion_scales or (Decimal(1),):
            try:
                multiplier=_decimal(multiplier,'portion scale')
                if multiplier<=0:continue
                quantity=candidate.quantity*multiplier
                nutrients=scale_food(food,quantity,candidate.unit)
            except ValueError:continue
            # Daily calorie budget is a planning guardrail; macros are objectives.
            if nutrients['calories_kcal']<=0:continue
            if remaining is not None and (remaining['calories_kcal']<=0 or nutrients['calories_kcal']>remaining['calories_kcal']):continue
            choices.append((nutrition_loss(nutrients,remaining),abs(multiplier-1),quantity,nutrients,multiplier))
        if not choices:continue
        loss,_,quantity,nutrients,multiplier=min(choices,key=lambda item:item[:2])
        rows.append({
            "feature_schema_version": FEATURE_SCHEMA_VERSION,
            "candidate_id": food.food_id,
            "occasion": occasion,
            "nutrients": nutrients,
            "remaining_nutrients": remaining,
            "quantity": quantity,"unit":candidate.unit,"portion_multiplier":multiplier,
            "nutrition_loss":loss,"nutrition_tier":int(loss/.2),
            "macro_deviations":{k:max(Decimal(0),nutrients[k]-max(Decimal(0),remaining[k])) for k in NUTRIENTS if k!='calories_kcal'} if remaining is not None else {},
            "preference_match_count": len(preferred.intersection(tags)),
            "source_id": food.source_id,
            "source_version": food.source_version,
            "nutrient_basis": food.basis,
            "energy_source_nutrient_id": food.energy_source_nutrient_id,
        })
    return rows


def deterministic_fallback(features: Sequence[Mapping[str, object]]) -> list[dict[str, object]]:
    """Stable nutrition-aware cold-start ordering; never represented as ML."""
    def key(row: Mapping[str, object]):
        nutrients = row["nutrients"]
        kcal = _decimal(nutrients["calories_kcal"], "calories_kcal")
        protein = _decimal(nutrients["protein_g"], "protein_g")
        preference = int(row["preference_match_count"])
        # Preference match is explicit user control; the simple tie-break
        # favors protein density when calories are comparable.
        return (-preference, float(row.get("nutrition_loss",0)), kcal, -(protein / max(kcal, Decimal(1))), str(row["candidate_id"]))

    ranked = sorted(features, key=key)
    return [{**row, "rank_position": index, "ranking_mode": "deterministic_fallback"}
            for index, row in enumerate(ranked, start=1)]


def training_example(*, source_user_key: str, candidate_id: str, label: object,
                     label_semantics: str, source_version: str, timestamp: str | None,
                     features: Mapping[str, object],
                     rights_audit: Mapping[str, object] | None = None) -> dict[str, object]:
    """Validate a supplied external label row; does not synthesize negatives."""
    if not all((source_user_key, candidate_id, label_semantics, source_version)):
        raise ValueError("external label identity, semantics, and source version are required")
    if timestamp is None or not timestamp.strip():
        raise ValueError("event timestamp is required for leakage-safe splitting")
    try:
        parsed_timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("event timestamp must be ISO-8601") from None
    if parsed_timestamp.tzinfo is None or parsed_timestamp.utcoffset() is None:
        raise ValueError("event timestamp must include a timezone offset")
    if isinstance(label, bool) or label is None:
        raise ValueError("explicit external label is required")
    if not isinstance(rights_audit, Mapping):
        raise ValueError("an approved source rights audit is required")
    if rights_audit.get("status") != "approved":
        raise ValueError("source rights audit must be approved")
    raw_permitted_uses = rights_audit.get("permitted_uses", [])
    if not isinstance(raw_permitted_uses, (list, tuple, set, frozenset)):
        raise ValueError("source rights audit permitted_uses must be a collection")
    permitted_uses = {str(use).casefold() for use in raw_permitted_uses}
    if not {"training", "evaluation"}.issubset(permitted_uses):
        raise ValueError("source rights audit must permit training and evaluation")
    if not rights_audit.get("audit_id") or not rights_audit.get("source_key"):
        raise ValueError("source rights audit identifier and source key are required")
    prohibited_feature_fragments = ("workout", "exercise", "weight", "recovery", "sleep", "fatigue", "soreness")
    prohibited = [str(key) for key in features
                  if any(fragment in str(key).casefold() for fragment in prohibited_feature_fragments)]
    if prohibited:
        raise ValueError(f"prohibited training feature family: {', '.join(prohibited)}")
    return {
        "source_user_key": source_user_key,
        "candidate_id": candidate_id,
        "label": label,
        "label_semantics": label_semantics,
        "source_version": source_version,
        "timestamp": timestamp,
        "features": dict(features),
        "rights_audit_id": rights_audit["audit_id"],
        "rights_source_key": rights_audit["source_key"],
        "training_data_origin": "external_rights_audited_only",
    }
