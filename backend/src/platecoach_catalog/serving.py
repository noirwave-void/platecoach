"""Compact, content-addressed serving projection; master observations stay local."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from .domain_adapter import fdc_food_to_domain
from .usda_catalog import sha256

VERSION = "usda-serving-v1"
# Canonical FDC IDs; units are explicit and values remain nullable.
ADDITIONAL = {"1079": ("fiber_g", "g"), "2000": ("sugars_g", "g"),
              "1093": ("sodium_mg", "mg"), "1258": ("saturated_fat_g", "g"),
              "1087": ("calcium_mg", "mg"), "1089": ("iron_mg", "mg"),
              "1092": ("potassium_mg", "mg"), "1114": ("vitamin_d_ug", "µg")}
MACROS = ("calories_kcal", "protein_g", "carbohydrate_g", "fat_g")


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def project_food(row):
    food = fdc_food_to_domain(row, snapshot_version=row["snapshot_version"])
    extras = {}
    for nutrient_id, (key, unit) in ADDITIONAL.items():
        values = {Decimal(n["amount"]) for n in row["nutrients"]
                  if n["source_nutrient_id"] == nutrient_id and n["unit"].casefold() == unit.casefold()
                  and n["basis"] == "per_100g_edible_portion"}
        extras[key] = str(next(iter(values))) if len(values) == 1 else None
    details = row.get("source_metadata", {}).get("dataset_detail", {})
    return {
        "source_key": row["source_key"], "source_food_id": row["source_food_id"],
        "name": row["name"], "data_type": row["data_type"],
        "nutrients": {key: str(food.nutrients[key]) if key in food.nutrients else None for key in MACROS},
        "additional_nutrients": extras, "energy_nutrient_id": food.energy_source_nutrient_id,
        "portions": [{"source_id": p["source_id"], "description": p.get("description"),
                      "amount": p.get("amount"), "gram_weight": p["gram_weight"],
                      "measure_unit": p.get("measure_unit")} for p in row["portions"]],
        "provenance": {"publication_date": row.get("publication_date"), **details},
    }


INDIAN_SEARCHES = {
    "rice": r"\brice\b", "whole_wheat_flour": r"\b(atta|whole.wheat flour|wheat flour, whole.grain)\b",
    "chapati_roti": r"\b(chapati|chapatti|roti)\b", "naan": r"\bnaan\b",
    "lentils_dal": r"\b(lentils?|dal|dhal|daal)\b", "chickpeas": r"\b(chickpeas?|garbanzo|chana)\b",
    "kidney_beans_rajma": r"\b(rajma|kidney beans?)\b", "paneer": r"\bpaneer\b",
    "curd_yogurt": r"\b(curd|yogurt|yoghurt)\b", "ghee": r"\bghee\b",
    "idli": r"\bidli\b", "dosa": r"\b(dosa|dosai)\b", "sambar": r"\b(sambar|sambhar)\b",
    "poha": r"\b(poha|flattened rice|beaten rice)\b", "upma": r"\bupma\b",
    "biryani": r"\b(biryani|biriyani)\b", "khichdi": r"\b(khichdi|khichri)\b",
    "paratha": r"\b(paratha|parantha)\b", "samosa": r"\bsamosa\b",
    "tikka_masala": r"\b(tikka|masala)\b", "indian": r"\bindian\b",
}


def prepare_serving(master: Path, output: Path):
    if output.exists() and any(output.iterdir()):
        raise FileExistsError("refusing to replace a serving bundle")
    manifest = json.loads((master / "manifest.json").read_text())
    master_sha = sha256(master / "foods.jsonl")
    if master_sha != manifest["artifacts"]["foods.jsonl"]["sha256"]:
        raise ValueError("master checksum mismatch")
    output.mkdir(parents=True, exist_ok=True)
    counts = Counter(); coverage = {key: {"count": 0, "complete": 0, "by_source": Counter(), "examples": []}
                                    for key in INDIAN_SEARCHES}
    patterns = {key: re.compile(pattern, re.I) for key, pattern in INDIAN_SEARCHES.items()}
    with (master / "foods.jsonl").open(encoding="utf-8") as source, \
            (output / "foods.jsonl").open("w", encoding="utf-8", newline="\n") as dest:
        for line in source:
            row = json.loads(line); compact = project_food(row)
            counts["foods"] += 1
            complete = all(v is not None for v in compact["nutrients"].values())
            counts["complete"] += complete
            counts["portions"] += len(compact["portions"])
            for key, pattern in patterns.items():
                if pattern.search(row["name"]):
                    match = coverage[key]; match["count"] += 1; match["complete"] += complete
                    match["by_source"][row["source_key"]] += 1
                    if len(match["examples"]) < 5:
                        match["examples"].append({"fdc_id": row["source_food_id"], "name": row["name"],
                                                  "source": row["source_key"]})
            dest.write(canonical(compact) + "\n")
    result = {"projection_version": VERSION, "master_sha256": master_sha,
              "foods_sha256": sha256(output / "foods.jsonl"), "counts": dict(counts),
              "sources": [{"source_key": d["source_key"], "snapshot_version": d["snapshot_version"],
                           "input_sha256": d["input_sha256"], "release_label": d["release_label"]}
                          for d in manifest["datasets"]]}
    result["release_id"] = str(uuid5(NAMESPACE_URL, digest(result)))
    (output / "manifest.json").write_text(json.dumps(result, indent=2) + "\n")
    (output / "indian-coverage.json").write_text(json.dumps(coverage, indent=2) + "\n")
    return result


def validate_food(row, sources):
    if row["source_key"] not in sources or not row["source_food_id"].isdigit() or not row["name"].strip():
        raise ValueError("invalid serving food identity")
    for value in list(row["nutrients"].values()) + list(row["additional_nutrients"].values()):
        if value is not None and (not Decimal(value).is_finite() or Decimal(value) < 0):
            raise ValueError("invalid serving nutrient")
    for p in row["portions"]:
        if not Decimal(p["gram_weight"]).is_finite() or Decimal(p["gram_weight"]) <= 0:
            raise ValueError("invalid serving portion")


def import_bundle(connection, bundle: Path, batch_size=500):
    """One atomic transaction, bounded batches, immutable retries, advisory lock.

    Caller owns the connection; no URL/env lookup or automatic publication.
    """
    from psycopg.types.json import Jsonb
    from psycopg.pq import TransactionStatus
    if hasattr(connection, 'info') and connection.info.transaction_status != TransactionStatus.IDLE:
        raise ValueError("import requires an idle connection for an atomic outer transaction")
    if not 1 <= batch_size <= 5000:
        raise ValueError("batch_size must be 1..5000")
    manifest = json.loads((bundle / "manifest.json").read_text())
    identity = {k: v for k, v in manifest.items() if k != "release_id"}
    if str(uuid5(NAMESPACE_URL, digest(identity))) != manifest["release_id"]:
        raise ValueError("invalid serving manifest identity")
    if sha256(bundle / "foods.jsonl") != manifest["foods_sha256"]:
        raise ValueError("serving bundle checksum mismatch")
    release_id = manifest["release_id"]; expected = manifest["counts"]["foods"]
    sources = {s["source_key"] for s in manifest["sources"]}
    expected_hashes = {}
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute("select pg_advisory_xact_lock(hashtextextended(%s,0))", (release_id,))
        for source in manifest["sources"]:
            cursor.execute("""insert into public.food_catalog_sources
                (source_key,title,publisher,source_url,license_id,license_url) values (%s,%s,'USDA',
                'https://fdc.nal.usda.gov/download-datasets/','CC0-1.0',
                'https://creativecommons.org/publicdomain/zero/1.0/') on conflict do nothing""",
                (source["source_key"], source["source_key"]))
        cursor.execute("""insert into public.serving_catalog_releases (id,manifest,expected_foods)
                          values (%s,%s,%s) on conflict do nothing""", (release_id, Jsonb(manifest), expected))
        cursor.execute("select manifest,status from public.serving_catalog_releases where id=%s", (release_id,))
        stored_manifest, status = cursor.fetchone()
        if stored_manifest != manifest:
            raise ValueError("existing release metadata differs")
        sql = """insert into public.serving_foods
            (release_id,source_key,source_food_id,name,data_type,calories_kcal,protein_g,carbohydrate_g,fat_g,
             additional_nutrients,energy_nutrient_id,portions,provenance,row_sha256)
            values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) on conflict do nothing"""
        batch = []
        with (bundle / "foods.jsonl").open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line); validate_food(row, sources)
                key = (row["source_key"], row["source_food_id"])
                if key in expected_hashes:
                    raise ValueError("duplicate serving food")
                expected_hashes[key] = digest(row)
                batch.append((release_id, *key, row["name"], row["data_type"],
                              *(row["nutrients"][k] for k in MACROS), Jsonb(row["additional_nutrients"]),
                              row["energy_nutrient_id"], Jsonb(row["portions"]), Jsonb(row["provenance"]), digest(row)))
                if len(batch) >= batch_size:
                    if status == 'staged':
                        cursor.executemany(sql, batch)
                    batch.clear()
        if batch and status == 'staged':
            cursor.executemany(sql, batch)
        cursor.execute("""select source_key,source_food_id,name,data_type,calories_kcal,protein_g,carbohydrate_g,fat_g,
            additional_nutrients,energy_nutrient_id,portions,provenance,row_sha256
            from public.serving_foods where release_id=%s""", (release_id,))
        actual = {}
        for stored in cursor.fetchall():
            decode = lambda v: json.loads(v) if isinstance(v, str) else v
            content = {"source_key": stored[0], "source_food_id": stored[1], "name": stored[2],
                       "data_type": stored[3], "nutrients": {k: str(v) if v is not None else None
                                                              for k, v in zip(MACROS, stored[4:8])},
                       "additional_nutrients": decode(stored[8]), "energy_nutrient_id": stored[9],
                       "portions": decode(stored[10]), "provenance": decode(stored[11])}
            if digest(content) != stored[12]:
                raise ValueError("stored release row content mismatch")
            actual[(stored[0], stored[1])] = stored[12]
        if len(actual) != expected or actual != expected_hashes:
            raise ValueError("stored release row count/content mismatch")
    return {"release_id": release_id, "foods": expected, "status": "staged_or_existing"}


def publish_release(connection, release_id):
    """Operator/publisher connection only; trigger checks count and source approval."""
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute("select pg_advisory_xact_lock(61128001)")
        cursor.execute("select status from public.serving_catalog_releases where id=%s for update", (release_id,))
        found = cursor.fetchone()
        if found is None:
            raise ValueError("unknown release")
        if found[0] == "published":
            return
        cursor.execute("update public.serving_catalog_releases set status='retired' where status='published'")
        cursor.execute("update public.serving_catalog_releases set status='published',published_at=now() where id=%s", (release_id,))


def main():
    parser = argparse.ArgumentParser(description="Prepare local compact serving bundle (no DB connection).")
    parser.add_argument("--master", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(prepare_serving(args.master, args.output), indent=2))


if __name__ == "__main__":
    main()
