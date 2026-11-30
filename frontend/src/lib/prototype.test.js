import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { DEMO_FOOD_CATALOG, DEMO_RECIPES } from "../data/demoCatalog.js";
import { generateMealRecommendationAlternatives, getDailyNutritionContext, isValidDateKey, localDateKey, rankPrototypeRecipes, validateMealRecord, validateWeightKg, validateWorkout, weightChartDomain, WORKOUT_LIMITS } from "./prototype.js";
import { createFoodItem } from "./mealNutrition.js";

test("prototype ranking only returns recipes compatible with the selected meal occasion", () => {
  const picks = rankPrototypeRecipes({ recipes: DEMO_RECIPES, catalog: DEMO_FOOD_CATALOG, occasion: "Snack", remainingCalories: 450 });
  assert.ok(picks.length > 0);
  assert.ok(picks.every((recipe) => recipe.occasion.includes("Snack")));
  assert.equal(picks[0].style, "snack");
});

test("prototype ranking marks budget fit using remaining calories and is deterministic", () => {
  const args = { recipes: DEMO_RECIPES, catalog: DEMO_FOOD_CATALOG, occasion: "Dinner", remainingCalories: 500 };
  const first = rankPrototypeRecipes(args);
  const second = rankPrototypeRecipes(args);
  assert.deepEqual(first.map((item) => item.id), second.map((item) => item.id));
  assert.ok(first.every((item) => typeof item.fitsBudget === "boolean"));
});

test("no-target recommendations do not invent a calorie budget", () => {
  const picks = rankPrototypeRecipes({ recipes: DEMO_RECIPES, catalog: DEMO_FOOD_CATALOG, occasion: "Lunch", remainingCalories: null });
  assert.ok(picks.length > 0);
  assert.ok(picks.every((item) => item.fitsBudget === null));
});

test("zero remaining calories is treated as a real budget", () => {
  const ranked = rankPrototypeRecipes({ recipes: DEMO_RECIPES, catalog: DEMO_FOOD_CATALOG, occasion: "Snack", remainingCalories: 0 });
  assert.ok(ranked.length > 0);
  assert.ok(ranked.every((recipe) => recipe.fitsBudget === false));
});

test("local date helper and date validation do not accept invalid calendar dates", () => {
  assert.equal(localDateKey(new Date(2026, 0, 5, 0, 30)), "2026-01-05");
  assert.equal(isValidDateKey("2026-02-28"), true);
  assert.equal(isValidDateKey("2026-02-30"), false);
});

test("weight limits reject implausible values and chart domain remains useful for one entry", () => {
  for (const value of ["", 0, -1, 3452, Infinity, NaN]) assert.equal(validateWeightKg(value).valid, false);
  assert.equal(validateWeightKg(70).valid, true);
  const domain = weightChartDomain([{ date: "2026-04-01", weightKg: 70 }]);
  assert.ok(domain.max > domain.min);
  assert.ok(domain.min < 70 && domain.max > 70);
  assert.equal(weightChartDomain([{ date: "2026-04-02", weightKg: 3452 }]), null);
});

test("weight range applies equally when editing an existing entry", () => {
  const existing = { id: "weight-1", date: "2026-04-01", weightKg: 3452 };
  assert.equal(validateWeightKg(existing.weightKg).valid, false);
});

test("workout validation requires named exercises and at least one valid set", () => {
  const base = { name: "Strength", date: localDateKey(), durationMinutes: null, rpe: null, exercises: [{ name: "Push-up", sets: [{ reps: 8, weightKg: 0 }] }] };
  assert.equal(validateWorkout({ ...base, exercises: [] }).valid, false);
  assert.equal(validateWorkout({ ...base, exercises: [{ name: "", sets: [{ reps: 8, weightKg: 0 }] }] }).valid, false);
  assert.equal(validateWorkout({ ...base, exercises: [{ name: "Push-up", sets: [] }] }).valid, false);
  assert.equal(validateWorkout({ ...base, exercises: [{ name: "Push-up", sets: [{ reps: 0, weightKg: 0 }] }] }).valid, false);
  assert.equal(validateWorkout({ ...base, exercises: [{ name: "Push-up", sets: [{ reps: 8, weightKg: Infinity }] }] }).valid, false);
  assert.equal(validateWorkout(base).valid, true);
  assert.ok(WORKOUT_LIMITS.maxExercises > 0);
});

test("meal record validation rejects zero, blank, negative and unreasonable portions", () => {
  const food = { id: "x", name: "Test food", unit: "g", basisAmount: 100, nutrition: { calories: 200, protein: 10, carbohydrates: 20, fat: 5 } };
  const item = createFoodItem(food, 50);
  for (const quantity of ["", 0, -1, 2001]) {
    assert.equal(validateMealRecord({ name: "Lunch", items: [{ ...item, quantity }] }).valid, false);
  }
});

const PLAN_DATE = "2026-04-01";
const planFood = { id: "plan-food", name: "Plan food", unit: "g", basisAmount: 100, nutrition: { calories: 200, protein: 10, carbohydrates: 20, fat: 5 } };
const logMeal = (name, grams, localDate = PLAN_DATE) => ({ name, localDate, items: [createFoodItem(planFood, grams)] });
const targets = (overrides = {}) => ({ calorieTarget: 2000, proteinG: 100, carbohydrateG: 200, fatG: 70, ...overrides });
const recommendations = (meals, targetOverrides = {}) => generateMealRecommendationAlternatives({ meals, date: PLAN_DATE, targets: targets(targetOverrides), recipes: DEMO_RECIPES, catalog: DEMO_FOOD_CATALOG });

test("logged breakfast and snack automatically produce lunch plus dinner alternatives", () => {
  const result = recommendations([logMeal("Breakfast", 50), logMeal("Snack", 50)]);
  assert.equal(result.context.totals.calories, 200);
  assert.equal(result.context.remainingCalories, 1800);
  assert.ok(result.combinations.some(plan => plan.occasions.includes("Lunch") && plan.occasions.includes("Dinner")));
  assert.ok(result.standalone.find(group => group.occasion === "Dinner").recommendations.length > 0);
});

test("breakfast and snack records also produce standalone dinner and lunch suggestions", () => {
  const result = recommendations([logMeal("Breakfast", 50), logMeal("Snack", 50)]);
  assert.ok(result.standalone.find(group => group.occasion === "Dinner").recommendations.length > 0);
  assert.ok(result.standalone.find(group => group.occasion === "Lunch").recommendations.length > 0);
});

test("multiple combination alternatives are returned and each fits the whole remaining calorie budget", () => {
  const result = recommendations([logMeal("Breakfast", 50), logMeal("Snack", 50)]);
  assert.ok(result.combinations.length > 1);
  assert.ok(result.combinations.every(plan => plan.nutrition.calories <= result.context.remainingCalories));
  for (const plan of result.combinations) {
    assert.equal(plan.nutrition.calories, plan.meals.reduce((sum, meal) => sum + meal.nutrition.calories, 0));
    assert.equal(plan.unallocatedCalories, result.context.remainingCalories - plan.nutrition.calories);
  }
});

test("a saved meal is counted once and causes all generated alternatives to recalculate", () => {
  const meals = [logMeal("Breakfast", 50), logMeal("Snack", 50)];
  const before = recommendations(meals);
  const candidate = before.standalone.find(group => group.occasion === "Dinner").recommendations[0];
  const foodById = new Map(DEMO_FOOD_CATALOG.map(food => [food.id, food]));
  const saved = { name: "Dinner", localDate: PLAN_DATE, items: candidate.items.map(item => createFoodItem(foodById.get(item.foodId), item.quantity)) };
  const after = recommendations([...meals, saved]);
  assert.equal(after.context.totals.calories, before.context.totals.calories + candidate.nutrition.calories);
  assert.equal(after.context.remainingCalories, before.context.remainingCalories - candidate.nutrition.calories);
  assert.equal(after.context.availableOccasions.includes("Dinner"), false);
  assert.deepEqual(meals.map(meal => meal.name), ["Breakfast", "Snack"]);
});

test("when calories and macros are reached no additional eating is recommended", () => {
  const result = recommendations([logMeal("Breakfast", 1000)], { calorieTarget: 2000, proteinG: 100, carbohydrateG: 200, fatG: 50 });
  assert.equal(result.context.allTargetsReached, true);
  assert.equal(result.combinations.length, 0);
  assert.ok(result.standalone.every(group => group.recommendations.length === 0));
  assert.match(result.status, /targets have been reached/);
});

test("when macro goals are reached but calories remain, lower-calorie candidates rank first", () => {
  const catalog = [{ id: "a", name: "A", unit: "g", basisAmount: 100, nutrition: { calories: 100, protein: 1, carbohydrates: 1, fat: 1 } }];
  const recipes = [
    { id: "large", name: "Large", note: "", occasion: ["Dinner"], style: "lighter", items: [{ foodId: "a", quantity: 200 }] },
    { id: "small", name: "Small", note: "", occasion: ["Dinner"], style: "lighter", items: [{ foodId: "a", quantity: 50 }] },
  ];
  const result = generateMealRecommendationAlternatives({ meals: [logMeal("Breakfast", 100)], date: PLAN_DATE, targets: targets({ calorieTarget: 2000, proteinG: 10, carbohydrateG: 20, fatG: 5 }), recipes, catalog });
  assert.equal(result.standalone.find(group => group.occasion === "Dinner").recommendations[0].id, "small");
  assert.match(result.status, /Lower-calorie options/);
});

test("calories exhausted with macros unmet is explained without suggesting food over budget", () => {
  const result = recommendations([logMeal("Breakfast", 1000)], { calorieTarget: 2000, proteinG: 500, carbohydrateG: 500, fatG: 500 });
  assert.equal(result.context.remainingCalories, 0);
  assert.equal(result.context.macrosReached, false);
  assert.equal(result.combinations.length, 0);
  assert.ok(result.standalone.every(group => group.recommendations.length === 0));
  assert.match(result.status, /macro targets remain unmet/);
});

test("a reached calorie-only target does not claim unavailable macro targets are unmet", () => {
  const result = recommendations([logMeal("Breakfast", 1000)], { calorieTarget: 2000, proteinG: null, carbohydrateG: null, fatG: null });
  assert.equal(result.context.allTargetsReached, true);
  assert.match(result.status, /Daily calorie and available macro targets have been reached/);
  assert.doesNotMatch(result.status, /macro targets remain unmet/);
});

test("without calorie targets suggestions do not invent a ceiling", () => {
  const result = generateMealRecommendationAlternatives({ meals: [], date: PLAN_DATE, targets: null, recipes: DEMO_RECIPES, catalog: DEMO_FOOD_CATALOG });
  assert.equal(result.context.remainingCalories, null);
  assert.ok(result.combinations.length > 0);
  assert.ok(result.standalone.some(group => group.recommendations.length > 0));
  assert.match(result.status, /without a target-based ranking or calorie ceiling/);
});

test("alternatives do not aggregate each other or mutate logged history", () => {
  const meals = [logMeal("Breakfast", 50), logMeal("Snack", 50)];
  const before = structuredClone(meals);
  const result = recommendations(meals);
  assert.ok(result.combinations.length && result.standalone.some(group => group.recommendations.length));
  assert.deepEqual(meals, before);
  assert.equal(result.context.totals.calories, 200);
});

test("recommendation ranking has no workout-history input or dependency", () => {
  const source = readFileSync(new URL("./prototype.js", import.meta.url), "utf8");
  const helper = source.slice(source.indexOf("export function generateMealRecommendationAlternatives"), source.indexOf("export function weightChartDomain"));
  assert.doesNotMatch(helper, /workout|recovery/i);
});

test("Coach screen automatically renders combinations and standalone alternatives without a scenario chooser", () => {
  const source = readFileSync(new URL("../components/PrototypeScreens.jsx", import.meta.url), "utf8");
  assert.match(source, /generateMealRecommendationAlternatives/);
  assert.match(source, /Meal combinations/);
  assert.match(source, /Standalone suggestions/);
  assert.doesNotMatch(source, /CHOOSE A SCENARIO|scenario-options|allocation-slider/);
});

test("selected date context uses actual saved foods, preserves fixed portions and excludes other dates", () => {
  const meals = [logMeal("Breakfast", 50, "2026-03-31"), logMeal("Snack", 75, PLAN_DATE)];
  const context = getDailyNutritionContext({ meals, date: "2026-03-31", targets: targets() });
  assert.equal(context.totals.calories, 100);
  const result = generateMealRecommendationAlternatives({ meals: [], date: PLAN_DATE, targets: targets({ calorieTarget: 1000000 }), recipes: DEMO_RECIPES, catalog: DEMO_FOOD_CATALOG });
  for (const group of result.standalone) for (const recipe of group.recommendations) {
    const source = DEMO_RECIPES.find(item => item.id === recipe.id);
    assert.deepEqual(recipe.items.map(item => item.quantity), source.items.map(item => item.quantity));
  }
});
