"""Supplement qualification with catalogue lexical and temporal cohort diagnostics."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3


def run(audit, catalogue):
    stats = json.loads((audit/'statistics.json').read_text())
    normalize = lambda s: ' '.join(s.casefold().split())
    names = {normalize(json.loads(line)['name']) for line in catalogue.open(encoding='utf-8')}
    ingredients, quality = set(), Counter()
    with gzip.open(audit/'recipe_features.jsonl.gz', 'rt', encoding='utf-8') as f:
        for line in f:
            r = json.loads(line)
            parts = [normalize(p) for p in r['ingredients'] if p]
            ingredients.update(parts)
            quality['recipes_with_any_exact_ingredient_name_candidate'] += any(p in names for p in parts)
            quality['recipes_with_all_ingredient_names_exact_candidates'] += bool(parts) and all(p in names for p in parts)
    db = sqlite3.connect(f'file:{audit.resolve().as_posix()}/audit.sqlite?mode=ro', uri=True)
    db.execute('PRAGMA cache_size=-131072')
    v, t = (stats['proposed_split'][k] for k in ['validation_start_inclusive', 'test_start_inclusive'])
    # A single sequential pass avoids repeated disk-heavy joins on this large
    # local audit. Duplicate-free identities/pairs have already been proven by
    # the main audit, so cohort diagnostics do not need to rebuild those groups.
    assert stats['integrity']['duplicate_review_id_excess'] == 0
    assert stats['integrity']['duplicate_user_recipe_excess'] == 0
    recipes = dict(db.execute('SELECT id,published FROM recipes'))
    first_users, first_items = {}, {}
    valid_count = modified_before = 0
    for review, recipe, user, rating, submitted, modified, available in db.execute(
            'SELECT review_key,recipe,user_key,rating,submitted,modified,available FROM events'):
        modified_before += bool(modified and submitted and modified < submitted)
        published = recipes.get(recipe)
        if not (review and user and rating in (1,2,3,4,5) and submitted and published and submitted >= published):
            continue
        valid_count += 1
        first_users[user] = min(first_users.get(user, available), available)
        first_items[recipe] = min(first_items.get(recipe, available), available)
    assert valid_count == stats['integrity']['valid_explicit_interaction_rows']
    assert stats['recipes']['quality']['complete_macros'] == stats['recipes']['rows']
    temporal = {
        'valid_duplicate_pair_excess': 0,
        'unique_review_id_conflicting_versions': 0,
        'validation_users_unseen_in_train': sum(v <= x < t for x in first_users.values()),
        'test_users_unseen_before_test': sum(x >= t for x in first_users.values()),
        'test_recipes_unseen_before_test': sum(x >= t for x in first_items.values()),
        'validation_pairs_seen_in_train': 0,
        'test_pairs_seen_before_test': 0,
        'valid_rows_with_complete_macros': valid_count,
        'modified_before_submitted': modified_before,
    }
    result = {'catalogue_sha256': hashlib.sha256(catalogue.read_bytes()).hexdigest(),
        'catalogue_normalized_names': len(names), 'unique_normalized_ingredients': len(ingredients),
        'exact_ingredient_name_candidates': len(ingredients & names),
        'approved_ingredient_links': 0, 'lexical_overlap_is_not_identity_or_composition_evidence': True,
        'recipe_lexical_counts': dict(quality), 'temporal_diagnostics': temporal}
    db.close()
    (audit/'transfer_diagnostics.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--audit', type=Path, required=True)
    p.add_argument('--catalogue', type=Path, default=Path('data/serving/usda-final-v1/foods.jsonl'))
    a = p.parse_args()
    if not a.audit.resolve().is_relative_to(Path(__file__).resolve().parents[1]/'data'):
        raise ValueError('outputs must stay under data/')
    run(a.audit,a.catalogue)
