from decimal import Decimal

import pytest

from platecoach_domain.nutrition import FoodBasis, MealItem, calculate_meal, remaining_nutrients, scale_food


def food(**nutrients):
    return FoodBasis(
        food_id="fdc:1", name="Example", basis_quantity=Decimal("100"), basis_unit="g",
        nutrients={key: Decimal(str(value)) for key, value in nutrients.items()},
        source_id="usda-fdc", source_version="fdc-foundation:test-sha256",
    )


def complete_food():
    return food(calories_kcal=200, protein_g=10, carbohydrate_g=25, fat_g=5)


def test_scales_all_nutrients_from_explicit_per_100g_basis_without_rounding():
    result = scale_food(complete_food(), "37.5", "g")
    assert result == {
        "calories_kcal": Decimal("75.00"), "protein_g": Decimal("3.750"),
        "carbohydrate_g": Decimal("9.375"), "fat_g": Decimal("1.875"),
    }


def test_missing_observations_and_unit_mismatch_fail_instead_of_zero_filling():
    with pytest.raises(ValueError, match="missing required nutrient"):
        scale_food(food(calories_kcal=1), 100, "g")
    with pytest.raises(ValueError, match="does not match"):
        scale_food(complete_food(), 1, "serving")


@pytest.mark.parametrize("value", [True, None, -1, "NaN", "Infinity", "bad"])
def test_invalid_quantities_are_rejected(value):
    with pytest.raises(ValueError):
        scale_food(complete_food(), value, "g")


def test_meal_sum_and_unclamped_remaining_keep_deterministic_decimal_values():
    meal = calculate_meal([MealItem(complete_food(), Decimal("50"), "g")])
    assert meal["calories_kcal"] == Decimal("100.0")
    targets = {"calories_kcal": 90, "protein_g": 5, "carbohydrate_g": 10, "fat_g": 3}
    remaining = remaining_nutrients(targets, meal)
    assert remaining["calories_kcal"] == Decimal("-10.0")
    assert remaining["protein_g"] == Decimal("0.0")
    assert remaining_nutrients(None, meal) is None
