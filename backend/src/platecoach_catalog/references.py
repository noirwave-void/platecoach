"""Shared application-to-SQL serving reference contract; no shadow catalogue."""
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ServingReference:
    release_id: str
    source_key: str
    source_food_id: str

    def __post_init__(self):
        UUID(self.release_id)
        if not self.source_key.strip() or not self.source_food_id.isascii() or not self.source_food_id.isdigit():
            raise ValueError('invalid serving source identity')

    def meal_fields(self):
        return dict(serving_release_id=self.release_id, serving_source_key=self.source_key,
                    serving_source_food_id=self.source_food_id, catalog_food_id=None,
                    catalog_version_id=None, custom_food_id=None)

    def candidate_fields(self):
        return dict(serving_release_id=self.release_id, serving_source_key=self.source_key,
                    serving_source_food_id=self.source_food_id, candidate_kind='serving_food',
                    food_id=None, recipe_id=None, catalogue_version_id=None)


def load_serving_food(connection, reference: ServingReference):
    """Caller must already have the restricted role and transaction-local JWT.

    Returns only a visible published food for new snapshots. Historical reads use
    stored meal snapshots and owner-scoped retired-reference policies instead.
    """
    with connection.cursor() as cursor:
        cursor.execute('''select f.name,f.calories_kcal,f.protein_g,f.carbohydrate_g,f.fat_g,
                                 f.portions,f.energy_nutrient_id
            from public.serving_foods f join public.serving_catalog_releases r on r.id=f.release_id
            where f.release_id=%s and f.source_key=%s and f.source_food_id=%s and r.status='published' ''',
                       (reference.release_id, reference.source_key, reference.source_food_id))
        row=cursor.fetchone()
        if row is None:
            raise ValueError('published serving food unavailable')
        if any(v is None for v in row[1:5]):
            raise ValueError('food has incomplete calorie/macro observations')
        return dict(zip(('name','calories_kcal','protein_g','carbohydrate_g','fat_g','portions','energy_nutrient_id'),row))
