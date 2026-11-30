import { calculateDailyTotals, calculateMealTotals, MEAL_LIMITS, validateFoodQuantity } from "./mealNutrition.js";

export const MEAL_MOMENTS = Object.freeze(["Breakfast", "Lunch", "Snack", "Dinner"]);
export const WEIGHT_LIMITS = Object.freeze({ minKg: 25, maxKg: 350 });
export const WORKOUT_LIMITS = Object.freeze({ maxExercises: 30, maxSetsPerExercise: 100, maxReps: 1000, maxLoadKg: 1000, maxDurationMinutes: 1440 });

export function validateWeightKg(value, limits = WEIGHT_LIMITS) {
  if (typeof value === "boolean" || value == null || (typeof value === "string" && value.trim() === "")) {
    return { valid: false, error: "Enter your weight in kilograms." };
  }
  const weightKg = Number(value);
  if (!Number.isFinite(weightKg)) return { valid: false, error: "Weight must be a finite number." };
  if (weightKg < limits.minKg || weightKg > limits.maxKg) {
    return { valid: false, error: `Enter a plausible weight from ${limits.minKg} to ${limits.maxKg} kg.` };
  }
  return { valid: true, weightKg };
}

export function isValidWeightKg(value, limits = WEIGHT_LIMITS) {
  return validateWeightKg(value, limits).valid;
}

export function validateMealRecord(meal) {
  if (!meal || typeof meal !== "object") return { valid: false, error: "Meal entry is invalid." };
  if (!String(meal.name ?? "").trim()) return { valid: false, error: "Choose a meal moment or enter a meal name." };
  if (!Array.isArray(meal.items) || meal.items.length < 1) return { valid: false, error: "Add at least one food to this meal." };
  if (meal.items.length > MEAL_LIMITS.maxItems) return { valid: false, error: `A meal can contain at most ${MEAL_LIMITS.maxItems} food items.` };
  for (const item of meal.items) {
    const quantity = validateFoodQuantity(item, item?.quantity);
    if (!quantity.valid) return { valid: false, error: `${item?.foodName || "Food"}: ${quantity.error}` };
  }
  try { calculateMealTotals(meal.items); }
  catch (error) { return { valid: false, error: error.message || "Meal totals are outside the supported safe range." }; }
  return { valid: true };
}

export function validateWorkout(workout, today = localDateKey()) {
  if (!workout || typeof workout !== "object" || !String(workout.name ?? "").trim()) return { valid: false, error: "Give this session a name." };
  if (String(workout.name).trim().length > 60) return { valid: false, error: "Session name must be 60 characters or fewer." };
  if (!isValidDateKey(workout.date) || workout.date > today) return { valid: false, error: "Choose a valid date up to today." };
  if (workout.durationMinutes != null && workout.durationMinutes !== "") {
    const duration = Number(workout.durationMinutes);
    if (!Number.isFinite(duration) || duration <= 0 || duration > WORKOUT_LIMITS.maxDurationMinutes) return { valid: false, error: `Duration must be from 1 to ${WORKOUT_LIMITS.maxDurationMinutes} minutes, or left blank.` };
  }
  if (workout.rpe != null && workout.rpe !== "") {
    const rpe = Number(workout.rpe);
    if (!Number.isInteger(rpe) || rpe < 1 || rpe > 10) return { valid: false, error: "Effort must be a whole number from 1 to 10, or left blank." };
  }
  if (!Array.isArray(workout.exercises) || !workout.exercises.length || workout.exercises.length > WORKOUT_LIMITS.maxExercises) {
    return { valid: false, error: `Add 1–${WORKOUT_LIMITS.maxExercises} named exercises.` };
  }
  for (const exercise of workout.exercises) {
    if (!String(exercise?.name ?? "").trim()) return { valid: false, error: "Each exercise needs a name." };
    if (String(exercise.name).trim().length > 80) return { valid: false, error: "Exercise names must be 80 characters or fewer." };
    if (!Array.isArray(exercise.sets) || !exercise.sets.length || exercise.sets.length > WORKOUT_LIMITS.maxSetsPerExercise) {
      return { valid: false, error: `Each exercise needs 1–${WORKOUT_LIMITS.maxSetsPerExercise} sets.` };
    }
    for (const set of exercise.sets) {
      if (set?.reps == null || String(set.reps).trim() === "" || set?.weightKg == null || String(set.weightKg).trim() === "") {
        return { valid: false, error: "Enter repetitions and load for every set. Use 0 kg for bodyweight exercises." };
      }
      const reps = Number(set?.reps);
      const load = Number(set?.weightKg);
      if (!Number.isInteger(reps) || reps <= 0 || reps > WORKOUT_LIMITS.maxReps) return { valid: false, error: `Repetitions must be from 1 to ${WORKOUT_LIMITS.maxReps}.` };
      if (!Number.isFinite(load) || load < 0 || load > WORKOUT_LIMITS.maxLoadKg) return { valid: false, error: `Load must be from 0 to ${WORKOUT_LIMITS.maxLoadKg} kg. Use 0 for bodyweight exercises.` };
    }
  }
  return { valid: true };
}

export function getDailyNutritionContext({ meals = [], date = localDateKey(), targets = null }) {
  const dayMeals = mealsForDate(meals, date);
  const totals = calculateDailyTotals(dayMeals);
  const targetCalories = Number.isFinite(targets?.calorieTarget) ? targets.calorieTarget : null;
  const macroTargets = {
    protein: Number.isFinite(targets?.proteinG) ? targets.proteinG : null,
    carbohydrates: Number.isFinite(targets?.carbohydrateG) ? targets.carbohydrateG : null,
    fat: Number.isFinite(targets?.fatG) ? targets.fatG : null,
  };
  const remainingMacros = Object.fromEntries(Object.entries(macroTargets).map(([key, target]) => [key, target == null ? null : target - totals[key]]));
  const applicableMacros = Object.entries(macroTargets).filter(([, target]) => target != null);
  const macrosReached = applicableMacros.every(([key, target]) => totals[key] >= target);
  const loggedMoments = new Set(dayMeals.map(meal => meal.name).filter(name => MEAL_MOMENTS.includes(name)));
  return {
    date,
    dayMeals,
    totals,
    remainingCalories: Number.isFinite(targetCalories) ? targetCalories - totals.calories : null,
    remainingMacros,
    loggedMoments: [...loggedMoments],
    availableOccasions: MEAL_MOMENTS.filter(moment => !loggedMoments.has(moment)),
    hasCalorieTarget: targetCalories != null,
    hasAnyMacroTarget: applicableMacros.length > 0,
    macrosReached,
    allTargetsReached: targetCalories != null && targetCalories - totals.calories <= 0 && macrosReached,
    caloriesExhausted: targetCalories != null && targetCalories - totals.calories <= 0,
  };
}

function nutritionScore(nutrition, remainingMacros) {
  let score = 0;
  for (const key of ["protein", "carbohydrates", "fat"]) {
    const gap = remainingMacros[key];
    if (gap != null && gap > 0) score += Math.min(nutrition[key], gap) / Math.max(gap, 1);
  }
  return score;
}

function candidateFor(recipe, occasion, catalog, context) {
  const nutrition = recipeNutrition(recipe, catalog);
  const fitsBudget = context.remainingCalories == null ? null : context.remainingCalories > 0 && nutrition.calories <= context.remainingCalories;
  const styleFit = (occasion === "Snack" && recipe.style === "snack") || (occasion === "Dinner" && recipe.style === "lighter") || (occasion === "Lunch" && recipe.style === "hearty");
  return { ...recipe, occasion, nutrition, fitsBudget, styleFit };
}

function rankCandidates(candidates, remainingMacros, goalsReached) {
  return candidates.sort((a, b) => {
    if (goalsReached) return a.nutrition.calories - b.nutrition.calories || a.id.localeCompare(b.id);
    return nutritionScore(b.nutrition, remainingMacros) - nutritionScore(a.nutrition, remainingMacros)
      || Number(b.styleFit) - Number(a.styleFit)
      || a.nutrition.calories - b.nutrition.calories
      || a.id.localeCompare(b.id);
  });
}

export function generateMealRecommendationAlternatives({ meals = [], date = localDateKey(), targets = null, recipes = [], catalog = [], maxStandalonePerOccasion = 2, maxCombinations = 4 }) {
  const context = getDailyNutritionContext({ meals, date, targets });
  const noPositiveBudget = context.hasCalorieTarget && context.remainingCalories <= 0;
  const goalsReached = context.allTargetsReached || (context.hasAnyMacroTarget && context.hasCalorieTarget && context.remainingCalories > 0 && context.macrosReached);
  const allCandidates = context.availableOccasions.flatMap(occasion => recipes
    .filter(recipe => recipe.occasion.includes(occasion))
    .map(recipe => candidateFor(recipe, occasion, catalog, context)));
  const eligible = noPositiveBudget ? [] : allCandidates.filter(item => item.fitsBudget !== false);

  const standalone = context.availableOccasions.map(occasion => ({
    occasion,
    recommendations: rankCandidates(eligible.filter(item => item.occasion === occasion), context.remainingMacros, goalsReached)
      .slice(0, maxStandalonePerOccasion)
      .map(recipe => ({ ...recipe, unallocatedCalories: context.remainingCalories == null ? null : context.remainingCalories - recipe.nutrition.calories })),
  }));

  const combinations = [];
  const occasions = context.availableOccasions;
  for (let first = 0; first < occasions.length; first += 1) {
    for (let second = first + 1; second < occasions.length; second += 1) {
      const firstMoment = occasions[first];
      const secondMoment = occasions[second];
      const firstCandidates = eligible.filter(item => item.occasion === firstMoment);
      const secondCandidates = eligible.filter(item => item.occasion === secondMoment);
      for (const firstMeal of firstCandidates) for (const secondMeal of secondCandidates) {
        const nutrition = ["calories", "protein", "carbohydrates", "fat"].reduce((sum, key) => ({ ...sum, [key]: firstMeal.nutrition[key] + secondMeal.nutrition[key] }), {});
        if (context.remainingCalories != null && nutrition.calories > context.remainingCalories) continue;
        const mealsInPlan = [firstMeal, secondMeal];
        const styleScore = mealsInPlan.reduce((sum, item) => sum + Number(item.styleFit), 0);
        combinations.push({
          id: `${firstMeal.id}+${secondMeal.id}`,
          occasions: [firstMoment, secondMoment],
          meals: mealsInPlan,
          nutrition,
          unallocatedCalories: context.remainingCalories == null ? null : context.remainingCalories - nutrition.calories,
          score: goalsReached ? -nutrition.calories : nutritionScore(nutrition, context.remainingMacros) + styleScore * 0.01,
        });
      }
    }
  }
  combinations.sort((a, b) => b.score - a.score || a.nutrition.calories - b.nutrition.calories || a.id.localeCompare(b.id));
  return {
    context,
    status: !context.hasCalorieTarget && !context.hasAnyMacroTarget
      ? "No daily nutrition targets are set. Options are shown without a target-based ranking or calorie ceiling."
      : context.allTargetsReached
        ? "Daily calorie and available macro targets have been reached. No additional food is suggested."
        : noPositiveBudget
          ? "The calorie estimate is exhausted, while one or more macro targets remain unmet. Additional food would exceed the calorie estimate, so no suggestions are shown."
          : goalsReached
            ? "Available macro targets have been reached. Lower-calorie options are shown; there is no need to use the remaining allowance."
            : "Suggestions are alternatives, not a schedule. Unlogged occasions are shown as labels only; timing is not inferred.",
    combinations: combinations.slice(0, maxCombinations),
    standalone,
    goalsReached,
    hasAllergyMetadata: false,
  };
}

export function weightChartDomain(entries = []) {
  const valid = entries.map(entry => Number(entry.weightKg)).filter(value => isValidWeightKg(value));
  if (!valid.length) return null;
  const min = Math.min(...valid);
  const max = Math.max(...valid);
  if (min !== max) {
    const padding = Math.max((max - min) * 0.12, 1);
    return { min: Math.max(WEIGHT_LIMITS.minKg, min - padding), max: Math.min(WEIGHT_LIMITS.maxKg, max + padding) };
  }
  const padding = Math.max(min * 0.03, 1);
  return { min: Math.max(WEIGHT_LIMITS.minKg, min - padding), max: Math.min(WEIGHT_LIMITS.maxKg, max + padding) };
}

export function localDateKey(date = new Date()) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export function mealsForDate(meals = [], date = localDateKey()) {
  return meals.filter((meal) => (meal.localDate || date) === date);
}

export function recipeNutrition(recipe, catalog) {
  const foods = new Map(catalog.map((food) => [food.id, food]));
  const items = recipe.items.map(({ foodId, quantity }, index) => {
    const food = foods.get(foodId);
    if (!food) throw new Error(`Missing demo food: ${foodId}`);
    return { ...food, id: `${recipe.id}-${index}`, foodName: food.name, quantity };
  });
  return calculateMealTotals(items);
}

// Transparent prototype ranking: meal-slot compatibility first, then an
// approximate fit to the remaining calorie estimate. It does not learn.
export function rankPrototypeRecipes({ recipes, catalog, occasion, remainingCalories }) {
  return recipes
    .filter((recipe) => recipe.occasion.includes(occasion))
    .map((recipe) => {
      const nutrition = recipeNutrition(recipe, catalog);
      const hasBudget = Number.isFinite(remainingCalories) && remainingCalories >= 0;
      const fitsBudget = hasBudget ? nutrition.calories <= remainingCalories : null;
      const slotStyle =
        (occasion === "Snack" && recipe.style === "snack") ||
        (occasion === "Dinner" && recipe.style === "lighter") ||
        (occasion === "Lunch" && recipe.style === "hearty");
      const budgetScore = hasBudget
        ? Math.max(0, 1 - Math.max(0, nutrition.calories - remainingCalories) / Math.max(remainingCalories, 1))
        : 0;
      const score = (slotStyle ? 0.7 : 0.35) + budgetScore * 0.3;
      return { ...recipe, nutrition, fitsBudget, score, slotStyle };
    })
    .sort((a, b) => b.score - a.score || a.nutrition.calories - b.nutrition.calories);
}

export function caloriesForDate(meals = [], date = localDateKey()) {
  return calculateDailyTotals(mealsForDate(meals, date)).calories;
}

export function isValidDateKey(value) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(value))) return false;
  const parsed = new Date(`${value}T12:00:00`);
  return !Number.isNaN(parsed.getTime()) && localDateKey(parsed) === value;
}
