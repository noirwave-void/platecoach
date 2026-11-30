from decimal import Decimal

import pytest

from platecoach_catalog.domain_adapter import fdc_food_to_domain
from platecoach_domain.nutrition import scale_food


def row():
    return {
        "source_food_id": "123", "name": "Test food",
        "nutrient_basis": "foundation_100g_or_percent_edible_portion",
        "nutrients": [
            {"source_nutrient_id": "1008", "name": "Energy", "unit": "kcal", "amount": "40", "basis": "per_100g_edible_portion"},
            {"source_nutrient_id": "1003", "name": "Protein", "unit": "g", "amount": "2", "basis": "per_100g_edible_portion"},
            {"source_nutrient_id": "1004", "name": "Total lipid (fat)", "unit": "g", "amount": "1", "basis": "per_100g_edible_portion"},
            {"source_nutrient_id": "1005", "name": "Carbohydrate", "unit": "g", "amount": "3", "basis": "per_100g_edible_portion"},
            {"source_nutrient_id": "999", "name": "Unknown", "unit": "sp gr", "amount": "1.1", "basis": "source_basis_review_required"},
        ],
    }


def test_adapter_preserves_snapshot_and_scales_known_per_100g_observations():
    food = fdc_food_to_domain(row(), snapshot_version="fdc-foundation:test-sha256")
    scaled = scale_food(food, 50, "g")
    assert food.source_version == "fdc-foundation:test-sha256"
    assert food.energy_source_nutrient_id == "1008"
    assert scaled == {"calories_kcal": Decimal("20.0"), "protein_g": Decimal("1.0"),
                      "carbohydrate_g": Decimal("1.5"), "fat_g": Decimal("0.5")}


def test_adapter_rejects_ambiguous_energy_and_does_not_map_review_basis():
    data = row()
    data["nutrients"].append({"source_nutrient_id": "1008", "name": "Energy", "unit": "kcal",
                              "amount": "41", "basis": "per_100g_edible_portion"})
    with pytest.raises(ValueError, match="ambiguous multiple FDC observations"):
        fdc_food_to_domain(data, snapshot_version="v1")
    with pytest.raises(ValueError, match="snapshot version"):
        fdc_food_to_domain(row(), snapshot_version="")


def test_adapter_uses_specific_energy_before_general_and_legacy_values():
    data = row()
    data["nutrients"].extend([
        {"source_nutrient_id": "2047", "name": "Metabolizable Energy (Atwater General Factor)",
         "unit": "kcal", "amount": "39", "basis": "per_100g_edible_portion"},
        {"source_nutrient_id": "2048", "name": "Metabolizable Energy (Atwater Specific Factor)",
         "unit": "kcal", "amount": "38", "basis": "per_100g_edible_portion"},
    ])
    food = fdc_food_to_domain(data, snapshot_version="v1")
    assert food.nutrients["calories_kcal"] == Decimal("38")
    assert food.energy_source_nutrient_id == "2048"
