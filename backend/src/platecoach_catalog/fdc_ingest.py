"""Stage USDA FoodData Central Foundation Foods without writing to a database.

This module consumes a caller-supplied, official FDC JSON export. It preserves
source IDs, nutrient/portion metadata, and a SHA-256 checksum, quarantines bad
source rows/observations, and never promotes staged data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

SOURCE_URL = "https://fdc.nal.usda.gov/download-datasets/"
LICENSE_URL = "https://creativecommons.org/publicdomain/zero/1.0/"
LICENSE_ID = "CC0-1.0"
NORMALIZER_VERSION = "platecoach-fdc-foundation-v1"
FOUNDATION_TYPES = {"foundation", "foundation foods"}
PERCENT_UNITS = {"%", "percent"}
PER_100G_UNITS = {"g", "mg", "µg", "μg", "mcg", "kcal", "kj", "iu"}


def _read_items(document: Any) -> list[Any]:
    if isinstance(document, list):
        return document
    if isinstance(document, dict):
        for key in ("FoundationFoods", "foods"):
            value = document.get(key)
            if isinstance(value, list):
                return value
        if "fdcId" in document:
            return [document]
    raise ValueError("Expected an FDC food object, list, or FoundationFoods/foods array.")


def _number(value: Any) -> str | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(number):
        return None
    return str(value).strip()


def _basis_for_unit(unit: str) -> str:
    normalized = unit.strip().casefold()
    if normalized in PERCENT_UNITS:
        return "percent_of_edible_portion"
    if normalized in PER_100G_UNITS:
        return "per_100g_edible_portion"
    return "source_basis_review_required"


def _normalize_nutrient(raw: Any, observation_index: int) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("nutrient observation is not an object")
    nutrient = raw.get("nutrient") if isinstance(raw.get("nutrient"), dict) else raw
    nutrient_id = nutrient.get("id", raw.get("nutrientId"))
    name = nutrient.get("name", raw.get("nutrientName"))
    unit = nutrient.get("unitName", raw.get("unitName"))
    amount = raw.get("amount", raw.get("value"))
    value = _number(amount)
    if nutrient_id is None:
        raise ValueError("missing nutrient id")
    if not str(name or "").strip():
        raise ValueError("missing nutrient name")
    if not str(unit or "").strip():
        raise ValueError("missing nutrient unit")
    if value is None:
        raise ValueError("missing or non-finite nutrient amount")
    if float(value) < 0:
        raise ValueError("negative nutrient amount requires review")
    unit_text = str(unit).strip()
    return {
        "source_nutrient_id": str(nutrient_id),
        "source_observation_index": observation_index,
        "name": str(name).strip(),
        "unit": unit_text,
        "amount": value,
        "basis": _basis_for_unit(unit_text),
        "source_metadata": raw,
    }


def _normalize_portion(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("portion observation is not an object")
    gram_weight = _number(raw.get("gramWeight", raw.get("gram_weight")))
    if gram_weight is None or float(gram_weight) <= 0:
        raise ValueError("missing or non-positive gram weight")
    return {
        "description": str(raw.get("portionDescription") or raw.get("modifier") or "").strip() or None,
        "amount": _number(raw.get("amount")),
        "gram_weight": gram_weight,
        "source_id": str(raw.get("id")) if raw.get("id") is not None else None,
        "source_metadata": raw,
    }


def normalize_food(raw: Any, *, expected_data_type: str = "Foundation") -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("row is not an object")
    fdc_id = raw.get("fdcId")
    description = str(raw.get("description") or "").strip()
    if isinstance(fdc_id, bool) or not str(fdc_id or "").strip():
        raise ValueError("missing FDC id")
    if not description:
        raise ValueError("missing food description")
    data_type = str(raw.get("dataType") or expected_data_type).strip()
    if data_type.casefold() not in FOUNDATION_TYPES:
        raise ValueError(f"unsupported FDC data type: {data_type}")
    raw_nutrients = raw.get("foodNutrients")
    if not isinstance(raw_nutrients, list) or not raw_nutrients:
        raise ValueError("missing nutrient observations")
    nutrients: list[dict[str, Any]] = []
    quarantined_observations: list[dict[str, Any]] = []
    for index, entry in enumerate(raw_nutrients):
        try:
            nutrients.append(_normalize_nutrient(entry, index))
        except ValueError as error:
            quarantined_observations.append({
                "record_type": "nutrient_observation",
                "source_observation_index": index,
                "reason": str(error),
                "source_record": entry,
            })
    if not nutrients:
        raise ValueError("no valid nutrient observations")
    raw_portions = raw.get("foodPortions", [])
    portions: list[dict[str, Any]] = []
    if isinstance(raw_portions, list):
        for index, entry in enumerate(raw_portions):
            try:
                portions.append(_normalize_portion(entry))
            except ValueError as error:
                quarantined_observations.append({
                    "record_type": "portion_observation",
                    "source_observation_index": index,
                    "reason": str(error),
                    "source_record": entry,
                })
    elif raw_portions is not None:
        quarantined_observations.append({
            "record_type": "portion_observation",
            "source_observation_index": None,
            "reason": "foodPortions is not an array",
            "source_record": raw_portions,
        })
    review_observations = [
        {
            "record_type": "basis_review",
            "source_observation_index": item["source_observation_index"],
            "source_nutrient_id": item["source_nutrient_id"],
            "reason": "source unit is not mapped to a 100-gram or percent basis",
            "source_record": item["source_metadata"],
        }
        for item in nutrients
        if item["basis"] == "source_basis_review_required"
    ]
    warnings = []
    if quarantined_observations:
        warnings.append(f"quarantined_observation_count:{len(quarantined_observations)}")
    if review_observations:
        warnings.append(f"nutrient_basis_review_required_count:{len(review_observations)}")
    return {
        "source_food_id": str(fdc_id).strip(),
        "name": description,
        "data_type": data_type,
        "publication_date": raw.get("publicationDate"),
        "food_category": (raw.get("foodCategory" ) or {}).get("description" ) if isinstance(raw.get("foodCategory" ), dict) else None,
        "food_class": raw.get("foodClass"),
        "nutrient_basis": "foundation_100g_or_percent_edible_portion",
        "nutrients": nutrients,
        "portions": portions,
        "warnings": warnings,
        "quarantined_observations": quarantined_observations,
        "review_observations": review_observations,
    }


def stage_fdc_snapshot(
    input_path: Path,
    output_dir: Path,
    *,
    release_label: str,
    expected_data_type: str = "Foundation",
) -> dict[str, Any]:
    if not release_label.strip():
        raise ValueError("release_label is required")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise FileExistsError(f"Refusing to overwrite a non-empty staging directory: {output_dir}")
    raw_bytes = input_path.read_bytes()
    checksum = hashlib.sha256(raw_bytes).hexdigest()
    document = json.loads(raw_bytes)
    items = _read_items(document)
    output_dir.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    accepted: list[dict[str, Any]] = []
    quarantine: list[dict[str, Any]] = []
    review_required: list[dict[str, Any]] = []
    for row_index, item in enumerate(items, start=1):
        try:
            food = normalize_food(item, expected_data_type=expected_data_type)
            if food["source_food_id"] in seen:
                raise ValueError("duplicate source food id within snapshot")
            seen.add(food["source_food_id"])
            for observation in food.pop("quarantined_observations"):
                quarantine.append({
                    "source_row_number": row_index,
                    "source_food_id": food["source_food_id"],
                    **observation,
                })
            review_required.extend({
                "source_row_number": row_index,
                "source_food_id": food["source_food_id"],
                **observation,
            } for observation in food.pop("review_observations"))
            accepted.append(food)
        except ValueError as error:
            source_id = item.get("fdcId") if isinstance(item, dict) else None
            quarantine.append({
                "record_type": "food",
                "source_row_number": row_index,
                "source_food_id": str(source_id) if source_id is not None else None,
                "reason": str(error),
                "source_record": item,
            })

    _write_jsonl(output_dir / "foods.jsonl", accepted)
    _write_jsonl(output_dir / "quarantine.jsonl", quarantine)
    _write_jsonl(output_dir / "basis_review.jsonl", review_required)
    staged_files = {}
    for filename in ("foods.jsonl", "quarantine.jsonl", "basis_review.jsonl"):
        artifact_path = output_dir / filename
        staged_files[filename] = {
            "sha256": hashlib.sha256(artifact_path.read_bytes()).hexdigest(),
            "rows": sum(1 for _ in artifact_path.open(encoding="utf-8")),
        }
    manifest = {
        "source": "USDA FoodData Central — Foundation Foods",
        "source_url": SOURCE_URL,
        "source_release": release_label.strip(),
        "license": LICENSE_ID,
        "license_url": LICENSE_URL,
        "acquired_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_filename": input_path.name,
        "input_sha256": checksum,
        "snapshot_version": f"fdc-foundation:{release_label.strip()}:{checksum}",
        "input_rows": len(items),
        "accepted_food_rows": len(accepted),
        "quarantined_records_and_observations": len(quarantine),
        "basis_review_observations": len(review_required),
        "normalizer": NORMALIZER_VERSION,
        "staged_artifacts": staged_files,
        "nutrient_basis": "foundation_100g_or_percent_edible_portion",
        "promotion_status": "not_promoted",
    }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def _write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate and stage an official USDA FDC Foundation Foods JSON snapshot.")
    parser.add_argument("--input", required=True, type=Path, help="Path to the locally obtained FDC Foundation Foods JSON export")
    parser.add_argument("--output-dir", required=True, type=Path, help="New controlled staging directory outside Git")
    parser.add_argument("--release-label", required=True, help="Exact FDC release label shown on the source download page")
    args = parser.parse_args()
    manifest = stage_fdc_snapshot(args.input, args.output_dir, release_label=args.release_label)
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()




