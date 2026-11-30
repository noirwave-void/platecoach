"""Deterministic nutrition arithmetic for validated, provenance-bearing inputs.

This module does not infer missing nutrient values or set clinical targets. Goal
targets are supplied by the separately reviewed goal-calculation service.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Iterable, Mapping

NUTRIENTS = ("calories_kcal", "protein_g", "carbohydrate_g", "fat_g")
MAX_ITEMS = 100
MAX_QUANTITY = Decimal("1000000")


def _decimal(value: object, label: str) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label} must be a finite non-negative number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{label} must be a finite non-negative number") from None
    if not result.is_finite() or result < 0:
        raise ValueError(f"{label} must be a finite non-negative number")
    return result


@dataclass(frozen=True)
class FoodBasis:
    """Nutrient values per basis quantity, with explicit units and provenance."""

    food_id: str
    name: str
    basis_quantity: Decimal
    basis_unit: str
    nutrients: Mapping[str, Decimal]
    source_id: str
    source_version: str
    basis: str = "per_100g_edible_portion"
    energy_source_nutrient_id: str | None = None


@dataclass(frozen=True)
class MealItem:
    food: FoodBasis
    quantity: Decimal
    unit: str


def scale_food(food: FoodBasis, quantity: object, unit: str) -> dict[str, Decimal]:
    amount = _decimal(quantity, "quantity")
    if amount <= 0 or amount > MAX_QUANTITY:
        raise ValueError("quantity must be greater than zero and within the supported range")
    if unit != food.basis_unit:
        raise ValueError(f"quantity unit {unit!r} does not match food basis unit {food.basis_unit!r}")
    basis_amount = _decimal(food.basis_quantity, "basis quantity")
    if basis_amount <= 0:
        raise ValueError("basis quantity must be greater than zero")
    if not food.food_id or not food.source_id or not food.source_version or not food.basis:
        raise ValueError("food identity, source version, and nutrient basis are required")
    multiplier = amount / basis_amount
    # Missing nutrient observations stay missing; callers cannot silently turn
    # them into zero-valued snapshots.
    missing = set(NUTRIENTS) - set(food.nutrients)
    if missing:
        raise ValueError(f"food is missing required nutrient observations: {', '.join(sorted(missing))}")
    return {key: _decimal(food.nutrients[key], key) * multiplier for key in NUTRIENTS}


def sum_nutrients(rows: Iterable[Mapping[str, object]]) -> dict[str, Decimal]:
    totals = {key: Decimal(0) for key in NUTRIENTS}
    count = 0
    for row in rows:
        count += 1
        if count > MAX_ITEMS:
            raise ValueError(f"a meal can contain at most {MAX_ITEMS} items")
        for key in NUTRIENTS:
            totals[key] += _decimal(row.get(key), key)
    return totals


def calculate_meal(items: Iterable[MealItem]) -> dict[str, Decimal]:
    rows = (scale_food(item.food, item.quantity, item.unit) for item in items)
    return sum_nutrients(rows)


def remaining_nutrients(targets: Mapping[str, object] | None,
                        consumed: Mapping[str, object]) -> dict[str, Decimal] | None:
    """Return unclamped remaining values; None means no valid target exists."""
    if targets is None:
        return None
    result: dict[str, Decimal] = {}
    for key in NUTRIENTS:
        if key not in targets or key not in consumed:
            raise ValueError(f"target and consumed values must include {key}")
        result[key] = _decimal(targets[key], f"target {key}") - _decimal(consumed[key], f"consumed {key}")
    return result
