export const FOOD_UNITS = Object.freeze([
  { value: "g", label: "grams (g)", basisAmount: 100 },
  { value: "ml", label: "millilitres (ml)", basisAmount: 100 },
  { value: "serving", label: "serving", basisAmount: 1 },
  { value: "piece", label: "piece / unit", basisAmount: 1 },
]);

export const NUTRIENT_FIELDS = Object.freeze([
  { key: "calories", label: "Calories", unit: "kcal" },
  { key: "protein", label: "Protein", unit: "g" },
  { key: "carbohydrates", label: "Carbohydrates", unit: "g" },
  { key: "fat", label: "Fat", unit: "g" },
]);

// Explicit per-unit caps are deliberately configurable here. They prevent a
// typo from scaling a single ingredient into an impossible meal.
export const QUANTITY_LIMITS = Object.freeze({ g: 2000, ml: 3000, serving: 20, piece: 100 });
export const FOOD_NUTRIENT_LIMITS = Object.freeze({ calories: 10000, protein: 1000, carbohydrates: 1000, fat: 1000 });
export const MEAL_LIMITS = Object.freeze({ maxItems: 100, maxAggregateNutrient: 1_000_000 });
export const CUSTOM_FOOD_NAME_MAX_LENGTH = 70;

function numberFromInput(value) {
  if (typeof value === "boolean" || value == null || (typeof value === "string" && value.trim() === "")) return NaN;
  return Number(value);
}

export function validateFoodQuantity(food, value, limits = QUANTITY_LIMITS) {
  const quantity = numberFromInput(value);
  const unitLimit = limits?.[food?.unit];
  const max = Number.isFinite(Number(food?.maxQuantity)) && Number(food.maxQuantity) > 0
    ? (Number.isFinite(Number(unitLimit)) ? Math.min(Number(unitLimit), Number(food.maxQuantity)) : NaN)
    : unitLimit;
  if (!Number.isFinite(quantity)) return { valid: false, error: "Enter a finite quantity." };
  if (quantity <= 0) return { valid: false, error: "Quantity must be greater than zero." };
  if (!Number.isFinite(max) || max <= 0) return { valid: false, error: "This food has an unsupported quantity unit." };
  if (quantity > max) return { valid: false, error: `Maximum ${max} ${food.unit} per food item.` };
  return { valid: true, quantity, max };
}

export function validateFoodDefinition(food) {
  if (!food || typeof food !== "object") return { valid: false, error: "Enter a valid food record." };
  const foodName = String(food.name ?? food.foodName ?? "").trim();
  if (!foodName || foodName.length > CUSTOM_FOOD_NAME_MAX_LENGTH) {
    return { valid: false, error: `Food name must be 1–${CUSTOM_FOOD_NAME_MAX_LENGTH} characters.` };
  }
  if (!FOOD_UNITS.some(({ value }) => value === food.unit)) return { valid: false, error: "Choose a supported food unit." };
  const basisAmount = numberFromInput(food.basisAmount);
  if (!Number.isFinite(basisAmount) || basisAmount <= 0 || basisAmount > 1_000_000) {
    return { valid: false, error: "Nutrition basis must be a finite amount greater than zero." };
  }
  for (const { key, label } of NUTRIENT_FIELDS) {
    const value = numberFromInput(food.nutrition?.[key]);
    if (!Number.isFinite(value) || value < 0 || value > FOOD_NUTRIENT_LIMITS[key]) {
      return { valid: false, error: `${label} must be between 0 and ${FOOD_NUTRIENT_LIMITS[key]} per nutrition basis.` };
    }
  }
  return { valid: true };
}

function safeAdd(total, value, label) {
  const result = total + value;
  if (!Number.isFinite(result) || result > MEAL_LIMITS.maxAggregateNutrient) {
    throw new Error(`${label} total exceeds the supported safe range.`);
  }
  return result;
}

export function calculateFoodNutrition(food, quantity) {
  const quantityResult = validateFoodQuantity(food, quantity);
  if (!quantityResult.valid) throw new Error(quantityResult.error);
  const definitionResult = validateFoodDefinition(food);
  if (!definitionResult.valid) throw new Error(definitionResult.error);
  const amount = quantityResult.quantity;
  const basisAmount = Number(food?.basisAmount);
  const multiplier = amount / basisAmount;
  const result = Object.fromEntries(NUTRIENT_FIELDS.map(({ key, label }) => {
    const scaled = Number(food.nutrition[key]) * multiplier;
    if (!Number.isFinite(scaled) || scaled < 0 || scaled > MEAL_LIMITS.maxAggregateNutrient) {
      throw new Error(`${label} amount exceeds the supported safe range.`);
    }
    return [key, scaled];
  }));
  return result;
}

export function calculateMealTotals(items = []) {
  if (!Array.isArray(items) || items.length > MEAL_LIMITS.maxItems) {
    throw new Error(`A meal can contain at most ${MEAL_LIMITS.maxItems} food items.`);
  }
  return items.reduce(
    (sum, item) => {
      const nutrients = calculateFoodNutrition(item, item.quantity);
      for (const { key, label } of NUTRIENT_FIELDS) sum[key] = safeAdd(sum[key], nutrients[key], label);
      return sum;
    },
    { calories: 0, protein: 0, carbohydrates: 0, fat: 0 },
  );
}

export function calculateDailyTotals(meals = []) {
  if (!Array.isArray(meals)) throw new Error("Meals must be a list of saved entries.");
  return meals.reduce(
    (sum, meal) => {
      const totals = calculateMealTotals(meal.items ?? []);
      for (const { key, label } of NUTRIENT_FIELDS) sum[key] = safeAdd(sum[key], totals[key], `Daily ${label.toLowerCase()}`);
      return sum;
    },
    { calories: 0, protein: 0, carbohydrates: 0, fat: 0 },
  );
}

export function createFoodItem(food, quantity) {
  const result = validateFoodQuantity(food, quantity);
  if (!result.valid) throw new Error(result.error);
  const amount = result.quantity;
  calculateFoodNutrition(food, amount);
  return {
    id: globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random()}`,
    foodId: food.id,
    foodName: food.name,
    quantity: amount,
    unit: food.unit,
    basisAmount: food.basisAmount,
    nutrition: { ...food.nutrition },
    source: food.source ?? "catalog",
  };
}

export function normalizeSavedMeal(meal) {
  if (Array.isArray(meal?.items)) {
    const normalized = { ...meal, items: meal.items };
    try { calculateMealTotals(normalized.items); return normalized; } catch { return null; }
  }
  // Preserve old session-only manual logs without making manual nutrients a
  // new entry workflow. Each old log becomes a one-entry snapshot.
  if (["calories", "protein", "carbohydrates", "fat"].every((key) => Number.isFinite(Number(meal?.[key])))) {
    const migrated = {
      id: meal.id ?? `${Date.now()}-${Math.random()}`,
      name: meal.name || "Previous meal log",
      items: [
        {
          id: `${meal.id ?? "legacy"}-previous-entry`,
          foodId: "legacy-entry",
          foodName: "Previously logged totals",
          quantity: 1,
          unit: "piece",
          basisAmount: 1,
          nutrition: {
            calories: Number(meal.calories),
            protein: Number(meal.protein),
            carbohydrates: Number(meal.carbohydrates),
            fat: Number(meal.fat),
          },
          source: "legacy",
        },
      ],
    };
    try { calculateMealTotals(migrated.items); return migrated; } catch { return null; }
  }
  return null;
}
