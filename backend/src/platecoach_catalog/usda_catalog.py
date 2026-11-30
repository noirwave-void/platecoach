"""Local-only USDA CSV ZIP ingestion and unified, provenance-preserving staging.

No extraction, database connection, source mutation, or name-based record merge.
FNDDS codes are resolved via nutrient_nbr; SR Legacy uses canonical nutrient IDs.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

from platecoach_catalog.domain_adapter import fdc_food_to_domain
from platecoach_catalog.fdc_ingest import _basis_for_unit, _number
from platecoach_domain.nutrition import NUTRIENTS, scale_food
from platecoach_domain.recommendations import Candidate

PIPELINE_VERSION = "usda-unified-v1"
DATASETS = {"fndds": ("survey_fndds_food", "survey_fndds_food.csv"),
            "sr-legacy": ("sr_legacy_food", "sr_legacy_food.csv")}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def rows(archive: ZipFile, filename: str):
    matches = [n for n in archive.namelist() if Path(n).name == filename]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one {filename}, found {len(matches)}")
    with archive.open(matches[0]) as stream:
        yield from csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8-sig", newline=""))


def read_csv_snapshot(path: Path, dataset: str, release: str):
    """Return normalized rows, quarantine records, and immutable source metadata."""
    data_type, detail_table = DATASETS[dataset]
    checksum = sha256(path)
    version = f"usda-fdc-{dataset}:{release}:{checksum}"
    foods = {}
    quarantine = []
    input_food_rows = 0

    def reject(table, index, row, reason):
        quarantine.append({"dataset": dataset, "source_version": version,
                           "table": table, "source_row_number": index,
                           "reason": reason, "source_record": row})

    with ZipFile(path) as archive:
        uncompressed_bytes = sum(info.file_size for info in archive.infolist())
        dictionary = list(rows(archive, "nutrient.csv"))
        direct = {r["id"]: r for r in dictionary}
        codes = {}
        ambiguous_codes = set()
        for r in dictionary:
            code = r["nutrient_nbr"].strip()
            if not code:
                continue
            if code in codes:
                ambiguous_codes.add(code)
            codes[code] = r
        for code in ambiguous_codes:
            codes.pop(code, None)
        nutrient_lookup = codes if dataset == "fndds" else direct
        measures = {r["id"]: r["name"] for r in rows(archive, "measure_unit.csv")}
        details = {r["fdc_id"]: r for r in rows(archive, detail_table)}
        for index, raw in enumerate(rows(archive, "food.csv"), 1):
            input_food_rows += 1
            food_id = raw.get("fdc_id", "")
            if not food_id.isdigit() or not raw.get("description", "").strip():
                reject("food.csv", index, raw, "invalid identifier or description")
                continue
            if raw.get("data_type") != data_type or food_id not in details:
                reject("food.csv", index, raw, "dataset type or detail linkage mismatch")
                continue
            if food_id in foods:
                raise ValueError(f"duplicate food ID {food_id}; snapshot needs review")
            foods[food_id] = {
                "catalogue_id": f"{version}:fdc:{food_id}", "source_food_id": food_id,
                "source_key": f"usda-fdc-{dataset}", "snapshot_version": version,
                "name": raw["description"].strip(), "data_type": data_type,
                "publication_date": raw.get("publication_date"),
                "source_metadata": {"food": raw, "dataset_detail": details[food_id]},
                "nutrient_basis": "per_100g_edible_portion", "nutrients": [], "portions": [],
            }
        for index, raw in enumerate(rows(archive, "food_nutrient.csv"), 1):
            food = foods.get(raw.get("fdc_id"))
            nutrient = nutrient_lookup.get(raw.get("nutrient_id"))
            amount = _number(raw.get("amount"))
            if food is None or nutrient is None or amount is None or Decimal(amount) < 0:
                reject("food_nutrient.csv", index, raw,
                       "unknown food/nutrient or missing/non-finite/negative nutrient amount")
                continue
            source_unit = nutrient["unit_name"]
            unit = {"ug": "µg"}.get(source_unit.casefold(), source_unit.casefold())
            food["nutrients"].append({
                "source_nutrient_id": nutrient["id"],
                "original_nutrient_id": raw["nutrient_id"],
                "source_observation_index": index, "name": nutrient["name"],
                "unit": unit, "source_unit": source_unit, "amount": amount, "basis": _basis_for_unit(unit),
                "source_metadata": raw,
            })
        for food_id, food in list(foods.items()):
            if not food["nutrients"]:
                reject("food.csv", None, food["source_metadata"]["food"], "no valid nutrient observations")
                del foods[food_id]
        for index, raw in enumerate(rows(archive, "food_portion.csv"), 1):
            food = foods.get(raw.get("fdc_id"))
            grams = _number(raw.get("gram_weight"))
            amount = _number(raw.get("amount"))
            if (food is None or grams is None or Decimal(grams) <= 0
                    or (raw.get("amount") and (amount is None or Decimal(amount) <= 0))):
                reject("food_portion.csv", index, raw, "invalid portion food, amount or gram weight")
                continue
            food["portions"].append({
                "source_id": raw["id"], "description": raw.get("portion_description") or raw.get("modifier"),
                "amount": amount, "gram_weight": grams,
                "measure_unit": measures.get(raw.get("measure_unit_id")), "source_metadata": raw,
            })
    accepted = []
    for food in foods.values():
        if not food["nutrients"]:
            reject("food.csv", None, food["source_metadata"]["food"], "no valid nutrient observations")
        else:
            accepted.append(food)
    return accepted, quarantine, {
        "source_key": f"usda-fdc-{dataset}", "release_label": release,
        "snapshot_version": version, "input_filename": path.name,
        "input_sha256": checksum, "zip_bytes": path.stat().st_size,
        "uncompressed_bytes": uncompressed_bytes,
        "input_food_rows": input_food_rows,
        "source_url": "https://fdc.nal.usda.gov/download-datasets/", "license": "CC0-1.0",
        "nutrient_id_mapping": "nutrient_nbr_to_id" if dataset == "fndds" else "id",
    }


def write_jsonl(path, records):
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")


def stage_unified(fndds_zip: Path, sr_zip: Path, foundation_stage: Path, output: Path, *,
                  fndds_release: str, sr_release: str):
    if not fndds_release.strip() or not sr_release.strip():
        raise ValueError("explicit source release labels are required")
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("refusing to overwrite a non-empty unified stage")
    # Verify the existing Foundation artifact before mixing snapshots.
    foundation_manifest = json.loads((foundation_stage / "manifest.json").read_text(encoding="utf-8"))
    for filename, metadata in foundation_manifest["staged_artifacts"].items():
        if sha256(foundation_stage / filename) != metadata["sha256"]:
            raise ValueError(f"Foundation artifact checksum mismatch: {filename}")
    output.mkdir(parents=True, exist_ok=True)
    dataset_stats = []
    examples = []
    all_food_ids = set()
    name_counts = Counter()
    duplicate_names = 0
    total_foods = total_nutrients = total_portions = total_complete = total_quarantine = 0
    with (output / "foods.jsonl").open("w", encoding="utf-8", newline="\n") as unified, \
            (output / "candidates.jsonl").open("w", encoding="utf-8", newline="\n") as candidates:
        for dataset in ("foundation", "fndds", "sr-legacy"):
            if dataset == "foundation":
                accepted = [json.loads(line) for line in (foundation_stage / "foods.jsonl").open(encoding="utf-8")]
                version = foundation_manifest["snapshot_version"]
                for row in accepted:
                    row.update(source_key="usda-fdc-foundation", snapshot_version=version,
                               catalogue_id=f"{version}:fdc:{row['source_food_id']}")
                quarantine = [json.loads(line) for line in (foundation_stage / "quarantine.jsonl").open(encoding="utf-8")]
                metadata = {"snapshot_version": version, "input_sha256": foundation_manifest["input_sha256"],
                            "source_key": "usda-fdc-foundation", "release_label": foundation_manifest["source_release"]}
            else:
                accepted, quarantine, metadata = read_csv_snapshot(
                    fndds_zip if dataset == "fndds" else sr_zip, dataset,
                    fndds_release if dataset == "fndds" else sr_release)
            counts = Counter()
            missing = Counter()
            for food in accepted:
                identifier = food["catalogue_id"]
                if identifier in all_food_ids:
                    raise ValueError("duplicate composite catalogue identity")
                all_food_ids.add(identifier)
                name_counts[food["name"].casefold()] += 1
                counts["accepted_foods"] += 1
                counts["nutrient_observations"] += len(food["nutrients"])
                counts["portions"] += len(food["portions"])
                try:
                    domain = fdc_food_to_domain(food, snapshot_version=metadata["snapshot_version"])
                    nutrients = scale_food(domain, 100, "g")
                    food["calculation_state"] = "complete"
                    food["energy_source_nutrient_id"] = domain.energy_source_nutrient_id
                    counts["complete_vectors"] += 1
                    # A reference 100g portion supports calculations/candidate testing;
                    # it is not a recommended serving or an allergen-safe claim.
                    candidates.write(json.dumps({"catalogue_id": identifier, "name": food["name"],
                        "reference_grams": "100", "nutrients": {k: str(v) for k, v in nutrients.items()},
                        "snapshot_version": metadata["snapshot_version"],
                        "energy_source_nutrient_id": domain.energy_source_nutrient_id,
                        "allergen_evidence": "unknown", "ingredient_evidence": "unknown"}) + "\n")
                    if counts["complete_vectors"] == 1 or ("rice" in food["name"].casefold() and not any(e["dataset"] == dataset and "rice" in e["name"].casefold() for e in examples)):
                        examples.append({"dataset": dataset, "fdc_id": food["source_food_id"],
                                         "name": food["name"], "per_100g": {k: str(v) for k, v in nutrients.items()}})
                except ValueError as error:
                    food["calculation_state"] = "excluded"
                    food["calculation_exclusion_reason"] = str(error)
                    missing[str(error)] += 1
                unified.write(json.dumps(food, ensure_ascii=False, separators=(",", ":")) + "\n")
            write_jsonl(output / f"{dataset}-quarantine.jsonl", quarantine)
            counts["quarantined_records_and_observations"] = len(quarantine)
            counts["basis_review_observations"] = sum(n["basis"] == "source_basis_review_required" for f in accepted for n in f["nutrients"])
            dataset_stats.append({"dataset": dataset, **metadata, **counts, "calculation_exclusions": dict(missing)})
            total_foods += counts["accepted_foods"]
            total_nutrients += counts["nutrient_observations"]
            total_portions += counts["portions"]
            total_complete += counts["complete_vectors"]
            total_quarantine += len(quarantine)
    duplicate_names = sum(count - 1 for count in name_counts.values() if count > 1)
    artifacts = {p.name: {"bytes": p.stat().st_size, "sha256": sha256(p)} for p in output.glob("*.jsonl")}
    manifest = {"pipeline_version": PIPELINE_VERSION, "promotion_status": "not_promoted",
                "datasets": dataset_stats, "foods": total_foods, "complete_vectors": total_complete,
                "nutrient_observations": total_nutrients, "portions": total_portions,
                "quarantined_records_and_observations": total_quarantine,
                "same_name_records_retained_beyond_first": duplicate_names,
                "examples": examples, "artifacts": artifacts,
                "storage_estimate": {
                    "method": "planning estimate: 300-700 bytes per nutrient row including metadata/indexes, 1-2 KiB per food and 300-700 bytes per portion; excludes raw archives, backups, WAL and replicas",
                    "postgres_estimated_bytes_low": total_nutrients * 300 + total_foods * 1024 + total_portions * 300,
                    "postgres_estimated_bytes_high": total_nutrients * 700 + total_foods * 2048 + total_portions * 700}}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def iter_candidates(stage: Path, *, grams=Decimal("100")):
    """Stream complete reference foods into the existing candidate pipeline."""
    manifest = json.loads((stage / "manifest.json").read_text(encoding="utf-8"))
    if sha256(stage / "foods.jsonl") != manifest["artifacts"]["foods.jsonl"]["sha256"]:
        raise ValueError("unified foods checksum mismatch")
    with (stage / "foods.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            if row["calculation_state"] == "complete":
                food = fdc_food_to_domain(row, snapshot_version=row["snapshot_version"])
                yield Candidate(food, Decimal(str(grams)), "g", allergen_evidence_known=False,
                                ingredient_evidence_known=False)


def candidate_for_portion(row: dict, portion_id: str, quantity=Decimal("1")):
    """Scale multiples of one documented portion weight, without parsing prose.

    quantity=1 means one complete described source portion, even when its amount
    field is empty (as in FNDDS). No unit conversion or portion size is guessed.
    """
    quantity = Decimal(str(quantity))
    if not quantity.is_finite() or quantity <= 0:
        raise ValueError("portion quantity must be finite and positive")
    matches = [p for p in row["portions"] if p["source_id"] == portion_id]
    if len(matches) != 1:
        raise ValueError("expected one source portion")
    grams = Decimal(matches[0]["gram_weight"]) * quantity
    food = fdc_food_to_domain(row, snapshot_version=row["snapshot_version"])
    scale_food(food, grams, "g")
    return Candidate(food, grams, "g", allergen_evidence_known=False, ingredient_evidence_known=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fndds-zip", required=True, type=Path)
    parser.add_argument("--sr-zip", required=True, type=Path)
    parser.add_argument("--foundation-stage", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--fndds-release", required=True)
    parser.add_argument("--sr-release", required=True)
    args = parser.parse_args()
    print(json.dumps(stage_unified(args.fndds_zip, args.sr_zip, args.foundation_stage, args.output,
                                  fndds_release=args.fndds_release, sr_release=args.sr_release), indent=2))


if __name__ == "__main__":
    main()
