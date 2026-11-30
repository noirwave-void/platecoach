// Illustrative prototype records only. Values are synthetic and are not verified nutrition data.
const demoFood = (id, name, calories, protein, carbohydrates, fat, icon, family) => ({
  id, name, unit: "g", basisAmount: 100, source: "demo", icon, family,
  nutrition: { calories, protein, carbohydrates, fat },
});

export const DEMO_FOOD_CATALOG = Object.freeze([
  demoFood("demo-rice", "Cooked rice", 130, 2.7, 28, 0.3, "◉", "grain"),
  demoFood("demo-dal", "Cooked moong dal", 105, 7.5, 19, 0.4, "◒", "protein"),
  demoFood("demo-paneer", "Paneer", 265, 18, 1.2, 20, "◌", "protein"),
  demoFood("demo-curd", "Plain curd", 61, 3.5, 4.7, 3.3, "◍", "dairy"),
  demoFood("demo-banana", "Banana", 89, 1.1, 22.8, 0.3, "◕", "fruit"),
  demoFood("demo-oats", "Rolled oats", 389, 16.9, 66.3, 6.9, "◎", "grain"),
  demoFood("demo-chicken", "Cooked chicken", 165, 31, 0, 3.6, "◉", "protein"),
  demoFood("demo-vegetables", "Mixed vegetables", 72, 2.4, 13, 0.6, "◒", "vegetable"),
  demoFood("demo-egg", "Boiled egg", 155, 13, 1.1, 11, "◉", "protein"),
  demoFood("demo-idli", "Idli", 146, 4.5, 29, 0.7, "◌", "grain"),
  demoFood("demo-sambar", "Sambar", 72, 4.1, 10, 1.4, "◒", "vegetable"),
  demoFood("demo-chana", "Roasted chana", 369, 22, 58, 6, "◌", "protein"),
]);

const ingredients = (...items) => items.map(([foodId, quantity]) => ({ foodId, quantity }));
export const DEMO_RECIPES = Object.freeze([
  { id: "demo-moong-bowl", name: "Moong dal rice bowl", occasion: ["Lunch"], style: "hearty", icon: "◒", note: "A filling demo bowl with dal and rice.", items: ingredients(["demo-rice", 160], ["demo-dal", 180], ["demo-vegetables", 80]) },
  { id: "demo-paneer-rice", name: "Paneer & rice plate", occasion: ["Lunch"], style: "hearty", icon: "◉", note: "Paneer, vegetables and a rice base.", items: ingredients(["demo-paneer", 90], ["demo-rice", 150], ["demo-vegetables", 100]) },
  { id: "demo-egg-rice", name: "Egg and vegetable rice", occasion: ["Lunch", "Dinner"], style: "balanced", icon: "◎", note: "A simple rice bowl with egg and vegetables.", items: ingredients(["demo-egg", 100], ["demo-rice", 130], ["demo-vegetables", 120]) },
  { id: "demo-chicken-plate", name: "Chicken & greens plate", occasion: ["Lunch", "Dinner"], style: "lighter", icon: "◉", note: "A lighter dinner-style demo plate.", items: ingredients(["demo-chicken", 110], ["demo-vegetables", 180], ["demo-rice", 70]) },
  { id: "demo-idli-sambar", name: "Idli with sambar", occasion: ["Breakfast", "Dinner"], style: "lighter", icon: "◌", note: "A lighter serving for an easy meal.", items: ingredients(["demo-idli", 130], ["demo-sambar", 180]) },
  { id: "demo-oats-curd", name: "Oats, curd & banana", occasion: ["Breakfast", "Snack"], style: "lighter", icon: "◎", note: "A small bowl with fruit and curd.", items: ingredients(["demo-oats", 35], ["demo-curd", 100], ["demo-banana", 60]) },
  { id: "demo-chana-curd", name: "Chana and curd cup", occasion: ["Snack"], style: "snack", icon: "◍", note: "A compact snack-sized demo option.", items: ingredients(["demo-chana", 25], ["demo-curd", 100]) },
  { id: "demo-banana-curd", name: "Banana & curd", occasion: ["Snack"], style: "snack", icon: "◕", note: "A simple, smaller demo snack.", items: ingredients(["demo-banana", 80], ["demo-curd", 80]) },
]);
