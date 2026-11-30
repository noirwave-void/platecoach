import csv
import hashlib
import io
import json
from decimal import Decimal
from zipfile import ZipFile

import pytest

from platecoach_catalog.usda_catalog import candidate_for_portion, read_csv_snapshot, stage_unified, iter_candidates
from platecoach_domain.nutrition import scale_food
from platecoach_domain.recommendations import prepare_candidates


def archive(path, dataset):
    fndds = dataset == "fndds"
    data_type = "survey_fndds_food" if fndds else "sr_legacy_food"
    nutrient_ids = ["203", "204", "205", "208", "301"] if fndds else ["1003", "1004", "1005", "1008", "1087"]
    tables = {
        "food.csv": (["fdc_id", "data_type", "description", "publication_date"],
                     [["1", data_type, "Milk", "2024-01-01"], ["2", data_type, "No data", "2024-01-01"]]),
        data_type + ".csv": (["fdc_id", "food_code"], [["1", "0100"], ["2", "0200"]]),
        "measure_unit.csv": (["id", "name"], [["1", "cup"]]),
        "nutrient.csv": (["id", "nutrient_nbr", "name", "unit_name"],
                         [["1003", "203", "Protein", "G"], ["1004", "204", "Fat", "G"],
                          ["1005", "205", "Carbohydrate", "G"], ["1008", "208", "Energy", "KCAL"],
                          ["1087", "301", "Calcium", "UG"], ["9998", "", "Unused", "G"], ["9999", "", "Unused2", "G"]]),
        "food_nutrient.csv": (["id", "fdc_id", "nutrient_id", "amount"],
                              [[str(i), "1", n, value] for i, (n, value) in enumerate(zip(nutrient_ids, ["3", "2", "5", "50", "100"]))]
                              + [["6", "1", nutrient_ids[0], "-1"], ["7", "1", "unknown", "4"]]),
        "food_portion.csv": (["id", "fdc_id", "gram_weight", "amount", "measure_unit_id", "portion_description"],
                             [["p1", "1", "240", "", "1", "1 cup"], ["p2", "1", "0", "", "1", "Unknown"]]),
    }
    with ZipFile(path, "w") as z:
        for name, (header, values) in tables.items():
            stream = io.StringIO(newline="")
            writer = csv.writer(stream); writer.writerow(header); writer.writerows(values)
            z.writestr("release/" + name, stream.getvalue())


@pytest.mark.parametrize("dataset", ["fndds", "sr-legacy"])
def test_csv_zip_mapping_quarantine_and_portion_scaling(tmp_path, dataset):
    path = tmp_path / "source.zip"
    archive(path, dataset)
    original = path.read_bytes()
    foods, quarantine, metadata = read_csv_snapshot(path, dataset, "fixture-release")
    assert path.read_bytes() == original
    assert len(foods) == 1 and len(quarantine) == 4
    food = foods[0]
    assert food["source_metadata"]["dataset_detail"]["food_code"] == "0100"
    assert food["nutrients"][0]["source_nutrient_id"] == "1003"
    assert food["nutrients"][4]["unit"] == "µg"
    assert food["nutrients"][4]["basis"] == "per_100g_edible_portion"
    assert food["snapshot_version"] == metadata["snapshot_version"]
    portion = candidate_for_portion(food, "p1", 2)
    assert portion.quantity == Decimal("480")
    assert scale_food(portion.food, portion.quantity, "g")["calories_kcal"] == Decimal("240")
    with pytest.raises(ValueError):
        candidate_for_portion(food, "missing")
    assert not prepare_candidates([portion], targets=None, consumed={}, excluded_allergens=["milk"])


def test_unified_identity_checksum_and_engine_integration(tmp_path):
    foundation = tmp_path / "foundation"; foundation.mkdir()
    from platecoach_catalog.fdc_ingest import stage_fdc_snapshot
    raw = tmp_path / "foundation.json"
    raw.write_text(json.dumps({"FoundationFoods": [{"fdcId": 1, "description": "Milk", "foodNutrients": [
        {"nutrientId": i, "nutrientName": name, "unitName": unit, "amount": amount}
        for i, name, unit, amount in [(1003, "Protein", "g", 3), (1004, "Fat", "g", 2),
                                    (1005, "Carbs", "g", 5), (1008, "Energy", "kcal", 50)]
    ]}]}))
    stage_fdc_snapshot(raw, foundation, release_label="fixture")
    fndds = tmp_path / "fndds.zip"; sr = tmp_path / "sr.zip"
    archive(fndds, "fndds"); archive(sr, "sr-legacy")
    output = tmp_path / "unified"
    report = stage_unified(fndds, sr, foundation, output, fndds_release="fixture", sr_release="fixture")
    assert report["foods"] == report["complete_vectors"] == 3
    assert report["same_name_records_retained_beyond_first"] == 2
    candidates = list(iter_candidates(output))
    assert len({c.food.food_id for c in candidates}) == 3
    features = prepare_candidates(candidates, targets=None, consumed={})
    assert len(features) == 3
    with pytest.raises(FileExistsError):
        stage_unified(fndds, sr, foundation, output, fndds_release="fixture", sr_release="fixture")
    with (output / "foods.jsonl").open("a") as stream:
        stream.write("tamper")
    with pytest.raises(ValueError, match="checksum"):
        list(iter_candidates(output))
