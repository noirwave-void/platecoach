"""Map normalized FDC rows into the calculation domain without filling gaps."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any, Mapping

from platecoach_domain.nutrition import FoodBasis

_ID_TO_KEY = {"1003": "protein_g", "1004": "fat_g", "1005": "carbohydrate_g"}
# USDA Foundation Foods defines 2048 as Atwater specific-factor energy and
# 2047 as Atwater general-factor energy. Prefer the food-specific measure,
# then general; 1008 is a legacy compatibility fallback. Never derive energy
# from macros or combine observations from different methods.
ENERGY_ID_PRIORITY = ("2048", "2047", "1008")


def fdc_food_to_domain(row: Mapping[str, Any], *, snapshot_version: str) -> FoodBasis:
    if not snapshot_version.strip():
        raise ValueError("FDC snapshot version is required")
    if row.get("nutrient_basis") not in ("foundation_100g_or_percent_edible_portion", "per_100g_edible_portion"):
        raise ValueError("unsupported FDC food nutrient basis")
    selected: dict[str, Decimal] = {}
    energy_observations: dict[str, list[Decimal]] = {key: [] for key in ENERGY_ID_PRIORITY}
    for observation in row.get("nutrients", []):
        if observation.get("basis") != "per_100g_edible_portion":
            continue
        unit = str(observation.get("unit", "")).casefold()
        source_id = str(observation.get("source_nutrient_id", ""))
        name = str(observation.get("name", "")).casefold()
        key = _ID_TO_KEY.get(source_id)
        if source_id in ENERGY_ID_PRIORITY or name.startswith("energy"):
            if source_id in energy_observations and unit == "kcal":
                try:
                    amount = Decimal(str(observation["amount"]))
                except (KeyError, InvalidOperation):
                    raise ValueError("invalid FDC observation for calories_kcal") from None
                if not amount.is_finite() or amount < 0:
                    raise ValueError("invalid FDC observation for calories_kcal")
                energy_observations[source_id].append(amount)
            continue
        expected_unit = {"calories_kcal": "kcal", "protein_g": "g",
                         "carbohydrate_g": "g", "fat_g": "g"}.get(key)
        if key is None or unit != expected_unit:
            continue
        try:
            amount = Decimal(str(observation["amount"]))
        except (KeyError, InvalidOperation):
            raise ValueError(f"invalid FDC observation for {key}") from None
        if not amount.is_finite() or amount < 0:
            raise ValueError(f"invalid FDC observation for {key}")
        if key in selected and selected[key] != amount:
            raise ValueError(f"ambiguous multiple FDC observations for {key}")
        selected[key] = amount
    energy_source_id = next((nutrient_id for nutrient_id in ENERGY_ID_PRIORITY
                             if energy_observations[nutrient_id]), None)
    if energy_source_id:
        values = energy_observations[energy_source_id]
        if len(set(values)) > 1:
            raise ValueError("ambiguous multiple FDC observations for calories_kcal")
        selected["calories_kcal"] = values[0]
    return FoodBasis(
        food_id=row.get("catalogue_id") or f"fdc:{row['source_food_id']}",
        name=str(row["name"]),
        basis_quantity=Decimal("100"),
        basis_unit="g",
        nutrients=selected,
        source_id=row.get("source_key", "usda-fdc-foundation"),
        source_version=snapshot_version,
        basis="per_100g_edible_portion",
        energy_source_nutrient_id=energy_source_id,
    )
