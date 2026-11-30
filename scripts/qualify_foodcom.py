"""Local Food.com qualification only; no fitting, downloads, or rights approval.

Python 3.11 stdlib. All row-level outputs and the HMAC key stay under ignored data/.
Raw archives are read in place. CSV is authoritative for this audit; Parquet is
inventoried/checksummed but is not claimed to be semantically equivalent.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import hmac
import io
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timezone
from zipfile import ZipFile

MISSING = {'', 'NA', 'N/A', 'NULL', 'null', 'NaN'}
NUTRIENTS = ['Calories', 'FatContent', 'SaturatedFatContent', 'CholesterolContent',
             'SodiumContent', 'CarbohydrateContent', 'FiberContent', 'SugarContent', 'ProteinContent']
MACROS = ['Calories', 'ProteinContent', 'CarbohydrateContent', 'FatContent']
LIST_TOKEN = re.compile(r'"((?:[^"\\]|\\.)*)"|\b(NA)\b')


def r_list(value):
    """Parse R character vectors without executing code; reject unknown syntax."""
    if value in MISSING:
        return []
    body = value[2:-1] if value.startswith('c(') and value.endswith(')') else value
    result, end = [], 0
    for match in LIST_TOKEN.finditer(body):
        if body[end:match.start()].strip(' ,\r\n\t'):
            raise ValueError('unsupported R list syntax')
        result.append(None if match.group(2) else match.group(1).replace('\\"', '"').replace('\\\\', '\\'))
        end = match.end()
    if body[end:].strip(' ,\r\n\t') or not result:
        raise ValueError('unsupported R list syntax')
    return result


def number(value):
    try:
        n = float(value)
        return n if math.isfinite(n) and n >= 0 else None
    except (ValueError, TypeError):
        return None


def timestamp(value):
    try:
        d = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if d.tzinfo is None:
            return None
        return d.astimezone(timezone.utc).isoformat()
    except (ValueError, AttributeError):
        return None


def describe(values):
    s = sorted(values)
    if not s:
        return {'count': 0}
    return {'count': len(s), 'min': s[0], 'p25': s[int((len(s)-1)*.25)],
            'median': s[int((len(s)-1)*.5)], 'p90': s[int((len(s)-1)*.9)],
            'p95': s[int((len(s)-1)*.95)], 'p99': s[int((len(s)-1)*.99)],
            'max': s[-1], 'mean': sum(s)/len(s),
            'one': sum(v == 1 for v in s), 'under_5': sum(v < 5 for v in s)}


def sha_file(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def qualify(archive: Path, output: Path):
    if sys.version_info[:2] != (3, 11):
        raise RuntimeError('Use project Python 3.11')
    root = Path(__file__).resolve().parents[1]
    if not output.resolve().is_relative_to(root / 'data'):
        raise ValueError('row-level outputs must remain under ignored project data/')
    output.mkdir(parents=True, exist_ok=True)
    dbpath = output / 'audit.sqlite'
    if dbpath.exists():
        raise FileExistsError('Use a new output directory; existing evidence is preserved')
    key = os.urandom(32)
    (output / 'pseudonym.key').write_bytes(key)

    def pseudonym(kind, value):
        return hmac.new(key, (kind + ':' + value).encode(), hashlib.sha256).hexdigest()

    db = sqlite3.connect(dbpath)
    db.execute('PRAGMA cache_size=-131072')
    db.executescript('''
        CREATE TABLE recipes(id TEXT, published TEXT, macros_ok INTEGER, indian INTEGER);
        CREATE TABLE events(review_key TEXT, recipe TEXT, user_key TEXT, rating REAL,
          submitted TEXT, modified TEXT, available TEXT, row_digest TEXT);
    ''')
    result = {'audit_version': 'foodcom-qualification-v1', 'python': sys.version,
              'rights_status': 'unresolved_not_approved', 'training_permitted': False,
              'archive': {'path': str(archive), 'bytes': archive.stat().st_size,
                          'sha256': sha_file(archive)}, 'members': []}
    csv.field_size_limit(10_000_000)
    with ZipFile(archive) as z:
        for info in z.infolist():
            with z.open(info) as f:
                digest = hashlib.file_digest(f, 'sha256').hexdigest()
            result['members'].append({'name': info.filename, 'bytes': info.file_size,
                                      'sha256': digest, 'crc32': info.CRC})
        print('archive hashes complete', flush=True)
        missing, issues, categories = Counter(), Counter(), Counter()
        nutrients = {k: [] for k in NUTRIENTS}
        schema, rows, ingredient_lengths = {}, 0, []
        batch = []
        with z.open('recipes.csv') as raw, gzip.open(output/'recipe_features.jsonl.gz', 'wt', encoding='utf-8') as safe:
            reader = csv.DictReader(io.TextIOWrapper(raw, encoding='utf-8-sig'))
            schema['recipes'] = reader.fieldnames
            for r in reader:
                rows += 1
                missing.update(k for k, v in r.items() if v in MISSING)
                parsed = {}
                for k in ['RecipeIngredientParts', 'RecipeIngredientQuantities', 'Keywords']:
                    try:
                        parsed[k] = r_list(r[k])
                    except ValueError:
                        parsed[k] = []
                        issues[k+'_parse_failure'] += 1
                parts, quantities = parsed['RecipeIngredientParts'], parsed['RecipeIngredientQuantities']
                ingredient_lengths.append(len(parts))
                issues['ingredients_nonempty'] += bool(parts)
                issues['ingredients_all_named'] += bool(parts) and all(parts)
                issues['quantity_length_mismatch'] += len(parts) != len(quantities)
                issues['quantities_have_missing_element'] += any(x is None or not x.strip() for x in quantities)
                issues['ingredients_quantities_complete_aligned'] += bool(parts) and all(parts) and len(parts) == len(quantities) and all(quantities)
                values = {k: number(r[k]) for k in NUTRIENTS}
                for k, v in values.items():
                    if v is not None:
                        nutrients[k].append(v)
                    else:
                        issues[k+'_invalid_or_missing'] += 1
                complete = all(values[k] is not None for k in MACROS)
                issues['complete_macros'] += complete
                issues['all_nine_nutrients_valid'] += all(v is not None for v in values.values())
                issues['zero_calories'] += values['Calories'] == 0
                servings = number(r['RecipeServings'])
                issues['positive_servings'] += servings is not None and servings > 0
                keywords = {str(v).casefold() for v in parsed['Keywords'] if v}
                indian = r['RecipeCategory'].casefold() == 'indian' or 'indian' in keywords
                issues['indian_category'] += r['RecipeCategory'].casefold() == 'indian'
                issues['indian_keyword'] += 'indian' in keywords
                issues['indian_union'] += indian
                issues['indian_complete_macros'] += indian and complete
                categories[r['RecipeCategory']] += 1
                published = timestamp(r['DatePublished'])
                issues['invalid_publication_timestamp'] += published is None
                batch.append((r['RecipeId'], published, int(complete), int(indian)))
                # No author IDs/names, images, instructions, free text, review aggregates.
                safe.write(json.dumps({'recipe_id': 'foodcom:'+r['RecipeId'],
                    'published': published, 'ingredients': parts,
                    'ingredient_quantities': quantities, 'category': r['RecipeCategory'],
                    'keywords': parsed['Keywords'], 'nutrients_reported': values,
                    'reported_servings': servings, 'reported_yield': r['RecipeYield'],
                    'basis_status': 'source_per_serving_row_not_individually_verified',
                    'rights_status': 'unresolved_not_approved'})+'\n')
                if len(batch) >= 5000:
                    db.executemany('INSERT INTO recipes VALUES (?,?,?,?)', batch); batch.clear()
        db.executemany('INSERT INTO recipes VALUES (?,?,?,?)', batch)
        db.commit()
        result['recipes'] = {'rows': rows, 'missing_by_column': dict(missing), 'quality': dict(issues),
                             'nutrient_distributions': {k: describe(v) for k, v in nutrients.items()},
                             'ingredient_counts': describe(ingredient_lengths), 'categories': dict(categories)}
        print('recipes complete', rows, flush=True)
        missing, ratings, issues, rows, batch = Counter(), Counter(), Counter(), 0, []
        with z.open('reviews.csv') as raw:
            reader = csv.DictReader(io.TextIOWrapper(raw, encoding='utf-8-sig'))
            schema['reviews'] = reader.fieldnames
            for r in reader:
                rows += 1
                missing.update(k for k, v in r.items() if v in MISSING)
                ratings[r['Rating']] += 1
                submitted, modified = timestamp(r['DateSubmitted']), timestamp(r['DateModified'])
                available = max(submitted, modified) if submitted and modified else submitted
                issues['invalid_submitted'] += submitted is None
                issues['invalid_modified'] += modified is None
                issues['modified_after_submitted'] += bool(submitted and modified and modified > submitted)
                rating = number(r['Rating'])
                batch.append((pseudonym('review', r['ReviewId']) if r['ReviewId'] not in MISSING else None,
                              r['RecipeId'], pseudonym('user', r['AuthorId']) if r['AuthorId'] not in MISSING else None,
                              rating, submitted, modified, available,
                              hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest()))
                if len(batch) >= 5000:
                    db.executemany('INSERT INTO events VALUES (?,?,?,?,?,?,?,?)', batch); batch.clear()
        db.executemany('INSERT INTO events VALUES (?,?,?,?,?,?,?,?)', batch)
        result['reviews'] = {'rows': rows, 'missing_by_column': dict(missing),
                             'rating_distribution': dict(ratings), 'quality': dict(issues)}
        result['schema'] = schema
    print('reviews complete; computing join/sparsity/split diagnostics', flush=True)
    db.executescript('''
        CREATE INDEX recipe_id ON recipes(id);
        CREATE INDEX event_recipe ON events(recipe);
        CREATE INDEX event_user ON events(user_key);
        CREATE INDEX review_key ON events(review_key);
        CREATE VIEW valid AS SELECT e.*,r.published,r.indian FROM events e JOIN recipes r ON e.recipe=r.id
          WHERE e.user_key IS NOT NULL AND e.review_key IS NOT NULL
          AND e.rating IN (1,2,3,4,5) AND e.submitted IS NOT NULL
          AND r.published IS NOT NULL AND e.submitted >= r.published;
    ''')

    def scalar(sql, args=()):
        return db.execute(sql, args).fetchone()[0]

    integrity_queries = {
        'unique_recipe_ids': 'SELECT count(DISTINCT id) FROM recipes',
        'duplicate_recipe_id_excess': 'SELECT count(*)-count(DISTINCT id) FROM recipes',
        'unique_review_users': 'SELECT count(DISTINCT user_key) FROM events',
        'unique_review_recipe_ids': 'SELECT count(DISTINCT recipe) FROM events',
        'duplicate_review_id_excess': 'SELECT count(*)-count(DISTINCT review_key) FROM events',
        'exact_duplicate_review_excess': 'SELECT count(*)-count(DISTINCT row_digest) FROM events',
        'duplicate_user_recipe_excess': 'SELECT coalesce(sum(n-1),0) FROM (SELECT count(*) n FROM events GROUP BY user_key,recipe HAVING count(*)>1)',
        'orphan_review_rows': 'SELECT count(*) FROM events e LEFT JOIN recipes r ON e.recipe=r.id WHERE r.id IS NULL',
        'reviews_before_recipe_publication': 'SELECT count(*) FROM events e JOIN recipes r ON e.recipe=r.id WHERE e.submitted<r.published',
        'valid_explicit_interaction_rows': 'SELECT count(*) FROM valid',
        'valid_unique_user_recipe_pairs': 'SELECT count(*) FROM (SELECT user_key,recipe FROM valid GROUP BY user_key,recipe)',
        'valid_users': 'SELECT count(DISTINCT user_key) FROM valid',
        'valid_recipes': 'SELECT count(DISTINCT recipe) FROM valid',
        'recipes_without_valid_interactions': 'SELECT count(*) FROM recipes WHERE id NOT IN (SELECT recipe FROM valid)',
        'indian_valid_interactions': 'SELECT count(*) FROM valid WHERE indian=1',
        'indian_valid_users': 'SELECT count(DISTINCT user_key) FROM valid WHERE indian=1',
        'indian_recipes_with_valid_interactions': 'SELECT count(DISTINCT recipe) FROM valid WHERE indian=1',
    }
    result['integrity'] = {}
    for name, sql in integrity_queries.items():
        result['integrity'][name] = scalar(sql)
        print(name, result['integrity'][name], flush=True)
    result['dates'] = {name: db.execute(sql).fetchone() for name, sql in {
        'recipe_publication': 'SELECT min(published),max(published) FROM recipes',
        'review_submission': 'SELECT min(submitted),max(submitted) FROM events',
        'review_modification': 'SELECT min(modified),max(modified) FROM events',
    }.items()}
    result['sparsity'] = {group: describe([r[0] for r in db.execute(sql)]) for group, sql in {
        'valid_events_per_user': 'SELECT count(*) FROM valid GROUP BY user_key',
        'valid_events_per_reviewed_recipe': 'SELECT count(*) FROM valid GROUP BY recipe',
    }.items()}
    i = result['integrity']
    result['sparsity']['matrix_density_all_recipes'] = i['valid_unique_user_recipe_pairs']/(i['valid_users']*i['unique_recipe_ids'])
    result['valid_rating_distribution'] = dict(db.execute('SELECT rating,count(*) FROM valid GROUP BY rating'))
    n = i['valid_explicit_interaction_rows']
    cutoffs = [scalar('SELECT available FROM valid ORDER BY available LIMIT 1 OFFSET ?', (int(n*f),)) for f in (.8, .9)]
    result['proposed_split'] = {'method': 'global available=max(submitted,modified) timestamp quantiles; diagnostic only',
        'validation_start_inclusive': cutoffs[0], 'test_start_inclusive': cutoffs[1],
        'rows': {'train': scalar('SELECT count(*) FROM valid WHERE available<?', (cutoffs[0],)),
                 'validation': scalar('SELECT count(*) FROM valid WHERE available>=? AND available<?', tuple(cutoffs)),
                 'test': scalar('SELECT count(*) FROM valid WHERE available>=?', (cutoffs[1],))},
        'snapshot_history_limitation': 'Final recipe content is not versioned; do not claim historically leakage-free content evaluation.'}
    db.commit(); db.close()
    result['generated_artifacts'] = {p.name: {'bytes': p.stat().st_size, 'sha256': sha_file(p)}
                                     for p in [dbpath, output/'recipe_features.jsonl.gz']}
    (output/'statistics.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({k: result[k] for k in ['integrity', 'dates', 'sparsity', 'proposed_split']}, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=Path('data/raw/ml/foodcom/archive (2).zip'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    qualify(args.archive, args.output)
