import json
import hashlib
from pathlib import Path

import pytest

from platecoach_catalog.fdc_ingest import normalize_food, stage_fdc_snapshot


def fdc_food(fdc_id=123):
    return {
        "fdcId": fdc_id,
        "description": "Example Foundation food",
        "dataType": "Foundation",
        "publicationDate": "2026-10-01",
        "foodNutrients": [
            {"nutrient": {"id": 1008, "name": "Energy", "unitName": "kcal"}, "amount": 42},
            {"nutrientId": 1003, "nutrientName": "Protein", "unitName": "g", "value": 2.5},
        ],
        "foodPortions": [{"id": 1, "gramWeight": 120, "modifier": "1 cup"}],
    }


def test_normalizes_fdc_nutrients_and_portions_without_losing_units():
    normalized = normalize_food(fdc_food())
    assert normalized["source_food_id"] == "123"
    assert normalized["nutrient_basis"] == "foundation_100g_or_percent_edible_portion"
    assert normalized["nutrients"][0] == {
        "source_nutrient_id": "1008", "source_observation_index": 0,
        "name": "Energy", "unit": "kcal", "amount": "42",
        "basis": "per_100g_edible_portion",
        "source_metadata": {"nutrient": {"id": 1008, "name": "Energy", "unitName": "kcal"}, "amount": 42},
    }
    assert normalized["portions"][0]["gram_weight"] == "120"


def test_percent_and_unknown_units_are_not_assumed_to_be_per_100g():
    food = fdc_food()
    food["foodNutrients"] = [
        {"nutrientId": 1, "nutrientName": "Percent measure", "unitName": "%", "amount": 10},
        {"nutrientId": 2, "nutrientName": "Specific gravity", "unitName": "sp gr", "amount": 1.02},
    ]
    normalized = normalize_food(food)
    assert normalized["nutrients"][0]["basis"] == "percent_of_edible_portion"
    assert normalized["nutrients"][1]["basis"] == "source_basis_review_required"
    assert normalized["warnings"] == ["nutrient_basis_review_required_count:1"]


def test_rejects_non_foundation_data_type_to_prevent_basis_mixups():
    food = fdc_food()
    food["dataType"] = "Branded"
    with pytest.raises(ValueError, match="unsupported FDC data type"):
        normalize_food(food)


def test_missing_nutrient_values_are_not_fabricated():
    food = fdc_food()
    food["foodNutrients"] = [{"nutrientId": 1003, "nutrientName": "Protein", "unitName": "g", "value": None}]
    with pytest.raises(ValueError, match="no valid nutrient"):
        normalize_food(food)


def test_staging_writes_manifest_and_quarantine_without_database_promotion(tmp_path: Path):
    source = tmp_path / "fdc.json"
    source.write_text(json.dumps([fdc_food(), {"fdcId": 456, "description": "bad"}, fdc_food()]), encoding="utf-8")
    output = tmp_path / "stage"
    manifest = stage_fdc_snapshot(source, output, release_label="test fixture release")
    foods = [json.loads(line) for line in (output / "foods.jsonl").read_text(encoding="utf-8").splitlines()]
    quarantine = [json.loads(line) for line in (output / "quarantine.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(foods) == 1
    assert len(quarantine) == 2
    assert manifest["input_rows"] == 3
    assert manifest["accepted_food_rows"] == 1
    assert manifest["quarantined_records_and_observations"] == 2
    assert len(manifest["input_sha256"]) == 64
    assert manifest["snapshot_version"].endswith(manifest["input_sha256"])
    assert manifest["promotion_status"] == "not_promoted"
    for filename, metadata in manifest["staged_artifacts"].items():
        artifact = output / filename
        assert hashlib.sha256(artifact.read_bytes()).hexdigest() == metadata["sha256"]
        assert len(artifact.read_text(encoding="utf-8").splitlines()) == metadata["rows"]


def test_rejects_wrong_envelope_instead_of_silently_accepting_empty_source(tmp_path: Path):
    source = tmp_path / "bad.json"
    source.write_text('{"items": []}', encoding="utf-8")
    with pytest.raises(ValueError, match="Expected an FDC"):
        stage_fdc_snapshot(source, tmp_path / "stage", release_label="x")


def test_duplicate_nutrient_observations_are_preserved_with_source_metadata():
    food = fdc_food()
    food["foodNutrients"].append({
        "nutrient": {"id": 1008, "name": "Energy", "unitName": "kcal"},
        "amount": 43,
        "derivationCode": "ANALYTICAL",
    })
    normalized = normalize_food(food)
    energy = [item for item in normalized["nutrients"] if item["source_nutrient_id"] == "1008"]
    assert len(energy) == 2
    assert [item["source_observation_index"] for item in energy] == [0, 2]
    assert energy[1]["source_metadata"]["derivationCode"] == "ANALYTICAL"


def test_staging_refuses_to_overwrite_existing_files(tmp_path: Path):
    source = tmp_path / "fdc.json"
    source.write_text(json.dumps([fdc_food()]), encoding="utf-8")
    output = tmp_path / "stage"
    output.mkdir()
    protected = output / "keep.txt"
    protected.write_text("owner data", encoding="utf-8")
    with pytest.raises(FileExistsError, match="Refusing to overwrite"):
        stage_fdc_snapshot(source, output, release_label="test fixture release")
    assert protected.read_text(encoding="utf-8") == "owner data"



def test_invalid_nutrient_observations_are_explicitly_quarantined(tmp_path: Path):
    food = fdc_food()
    food["foodNutrients"].append({"nutrientId": 55, "nutrientName": "Missing", "unitName": "mg", "amount": None})
    source = tmp_path / "fdc.json"
    source.write_text(json.dumps([food]), encoding="utf-8")
    output = tmp_path / "stage"
    manifest = stage_fdc_snapshot(source, output, release_label="test fixture release")
    quarantine = [json.loads(line) for line in (output / "quarantine.jsonl").read_text(encoding="utf-8").splitlines()]
    assert manifest["accepted_food_rows"] == 1
    assert manifest["quarantined_records_and_observations"] == 1
    assert quarantine[0]["record_type"] == "nutrient_observation"
    assert quarantine[0]["reason"] == "missing or non-finite nutrient amount"
    assert quarantine[0]["source_record"]["amount"] is None

def test_negative_nutrient_amounts_are_quarantined_not_clamped_or_filled():
    food = fdc_food()
    food["foodNutrients"][0]["amount"] = -0.25
    normalized = normalize_food(food)
    assert normalized["nutrients"][0]["source_nutrient_id"] == "1003"
    negative = normalized["quarantined_observations"][0]
    assert negative["reason"] == "negative nutrient amount requires review"
    assert negative["source_record"]["amount"] == -0.25
