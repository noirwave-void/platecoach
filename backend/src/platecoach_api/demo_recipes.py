"""Curated local assemblies over the preserved USDA snapshot, not USDA dish claims.

Dietary evidence is attached to source-specific ingredients, never recipe names.
Only the exact reviewed plain-food descriptions below establish compatibility.
Unknown or changed source ingredients fail closed for restricted patterns. This
classification does not establish allergen or cross-contamination safety.
"""
PATTERNS = ('vegetarian', 'eggetarian', 'non_vegetarian', 'vegan')
PLANT_PATTERNS = frozenset(PATTERNS)
ALLOWED = {
    'plant': PLANT_PATTERNS,
    'dairy': frozenset(('vegetarian', 'eggetarian', 'non_vegetarian')),
    'egg': frozenset(('eggetarian', 'non_vegetarian')),
    'meat': frozenset(('non_vegetarian',)),
    'fish': frozenset(('non_vegetarian',)),
    'animal_other': frozenset(('non_vegetarian',)),
}

def normalize_pattern(value):
    if value in (None, '', 'none'): return 'non_vegetarian'  # Existing unrestricted setting.
    if value not in PATTERNS: raise ValueError('Choose vegetarian, eggetarian, non_vegetarian or vegan.')
    return value

# source_food_id -> (source_key, exact reviewed ingredient description, origin)
INGREDIENTS = {
    '168878': ('usda-fdc-sr-legacy', 'Rice, white, long-grain, regular, enriched, cooked', 'plant'),
    '171477': ('usda-fdc-sr-legacy', 'Chicken, broilers or fryers, breast, meat only, cooked, roasted', 'meat'),
    '173944': ('usda-fdc-sr-legacy', 'Bananas, raw', 'plant'),
    '173424': ('usda-fdc-sr-legacy', 'Egg, whole, cooked, hard-boiled', 'egg'),
    '172421': ('usda-fdc-sr-legacy', 'Lentils, mature seeds, cooked, boiled, without salt', 'plant'),
    '2259793': ('usda-fdc-foundation', 'Yogurt, plain, whole milk', 'dairy'),
    '2346396': ('usda-fdc-foundation', 'Oats, whole grain, rolled, old fashioned', 'plant'),
    '170379': ('usda-fdc-sr-legacy', 'Broccoli, raw', 'plant'),
    '171705': ('usda-fdc-sr-legacy', 'Avocados, raw, all commercial varieties', 'plant'),
    '173757': ('usda-fdc-sr-legacy', 'Chickpeas (garbanzo beans, bengal gram), mature seeds, cooked, boiled, without salt', 'plant'),
    '173740': ('usda-fdc-sr-legacy', 'Beans, kidney, all types, mature seeds, cooked, boiled, without salt', 'plant'),
    '168463': ('usda-fdc-sr-legacy', 'Spinach, cooked, boiled, drained, without salt', 'plant'),
    '170457': ('usda-fdc-sr-legacy', 'Tomatoes, red, ripe, raw, year round average', 'plant'),
    '172475': ('usda-fdc-sr-legacy', 'Tofu, raw, firm, prepared with calcium sulfate', 'plant'),
    '170438': ('usda-fdc-sr-legacy', 'Potatoes, boiled, cooked in skin, flesh, without salt', 'plant'),
    '171998': ('usda-fdc-sr-legacy', 'Fish, salmon, Atlantic, wild, cooked, dry heat', 'fish'),
    '168409': ('usda-fdc-sr-legacy', 'Cucumber, with peel, raw', 'plant'),
    '2705740': ('usda-fdc-fndds', 'Cheese, paneer', 'dairy'),
    '170923': ('usda-fdc-sr-legacy', 'Spices, cumin seed', 'plant'),
    '170000': ('usda-fdc-sr-legacy', 'Onions, raw', 'plant'),
}

def ingredient_origin(food):
    reviewed = INGREDIENTS.get(food.get('sourceFoodId'))
    if reviewed and (food.get('sourceKey'), food.get('description')) == reviewed[:2]:
        return reviewed[2]
    return 'unknown'

def dietary_patterns(parts):
    """Intersection of ingredient evidence; adding an unknown excludes restricted diets."""
    compatible = set(PATTERNS)
    if not parts: return frozenset(('non_vegetarian',))
    for part in parts:
        compatible.intersection_update(ALLOWED.get(ingredient_origin(part['food']), ('non_vegetarian',)))
    return frozenset(compatible)

# IDs 0-5 remain stable for historical model exposure references and meal photos.
ASSEMBLIES = [
    ('Chicken, rice & greens', [('171477',120),('168878',150),('170379',80)]),
    ('Lentil & rice harvest bowl', [('172421',180),('168878',120)]),
    ('Banana yogurt & oat bowl', [('2259793',180),('173944',100),('2346396',30)]),
    ('Egg & avocado rice plate', [('173424',100),('168878',130),('171705',60)]),
    ('Warm lentils & roasted chicken', [('172421',150),('171477',90),('170379',70)]),
    ('Yogurt, banana & oats mini bowl', [('2259793',120),('173944',80),('2346396',20)]),
    ('Chana chawal bowl', [('173757',170),('168878',110),('170457',60),('170923',1)]),
    ('Rajma chawal bowl', [('173740',190),('168878',110),('170457',60),('170923',1)]),
    ('Dal palak & rice', [('172421',200),('168463',90),('168878',100),('170923',1)]),
    ('Tofu palak rice bowl', [('172475',140),('168463',100),('168878',110),('170923',1)]),
    ('Aloo chana salad bowl', [('170438',130),('173757',170),('168409',70),('170457',50)]),
    ('Lentil-rice khichdi bowl', [('172421',200),('168878',150),('168463',60),('170923',1)]),
    ('Paneer palak rice bowl', [('2705740',100),('168463',110),('168878',100),('170923',1)]),
    ('Dahi chana cucumber bowl', [('2259793',150),('173757',160),('168409',90),('170923',1)]),
    ('Egg & chana rice bowl', [('173424',100),('173757',100),('168878',90),('170457',50)]),
    ('Egg palak rice plate', [('173424',150),('168463',100),('168878',120),('170923',1)]),
    ('Chicken chana rice bowl', [('171477',110),('173757',100),('168878',100),('170457',50)]),
    ('Salmon, rice & greens', [('171998',130),('168878',120),('170379',80)]),
]

def build_recipes(foods):
    source_index={(f['sourceKey'],f['sourceFoodId']):f for f in foods}
    recipes=[]
    for index,(name,measurements) in enumerate(ASSEMBLIES):
        parts=[]
        for identifier,grams in measurements:
            source,description,_=INGREDIENTS[identifier]
            food=source_index.get((source,identifier))
            if not food or food['description']!=description:
                raise RuntimeError(f'Reviewed USDA recipe ingredient changed or missing: {source}:{identifier}')
            parts.append({'food':food,'grams':grams,'dietaryOrigin':ingredient_origin(food)})
        grams=sum(p['grams'] for p in parts)
        nutrition={k:sum(p['food']['nutrition'][k]*p['grams']/100 for p in parts)*100/grams
                   for k in ('calories','protein','carbohydrates','fat')}
        recipes.append({'id':f'demo-usda-recipe:{index}','name':name,'description':name,'unit':'g','basisAmount':100,
            'nutrition':nutrition,'source':'Calculated from USDA ingredients','sourceKey':'local-usda-recipe',
            'sourceFoodId':str(index),'portionGrams':grams,'recipeIngredients':parts,
            'dietaryPatterns':sorted(dietary_patterns(parts)),
            'recipeNote':'Local measured assembly, not a USDA dish record. No unlisted oil, sauces or garnish included. Ingredient preparation states are shown; photos are illustrative. Allergen safety is not verified.'})
    return recipes
