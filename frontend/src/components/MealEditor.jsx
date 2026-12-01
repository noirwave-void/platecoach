import { useDialogFocus } from "../lib/useDialogFocus.js";
import { useMemo, useState } from "react";
import CustomFoodForm from "./CustomFoodForm.jsx";
import { PRESENTATION } from "../api/demo.js";
import { searchFoods } from "../lib/foodSearch.js";
import { localDateKey } from "../lib/prototype.js";
import {
  calculateFoodNutrition,
  calculateMealTotals,
  createFoodItem,
  FOOD_UNITS,
  NUTRIENT_FIELDS,
  validateFoodQuantity,
} from "../lib/mealNutrition.js";
import { isValidDateKey, validateMealRecord } from "../lib/prototype.js";

const MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snack"];
const decimal = new Intl.NumberFormat(undefined, { maximumFractionDigits: 1 });

function display(value) {
  return decimal.format(Number.isFinite(Number(value)) ? Number(value) : 0);
}

export default function MealEditor({ initialMeal, catalog, onCancel, onSave, onSaveCustomFood, isNew = false }) {
  const dialog=useDialogFocus(onCancel);
  const [name, setName] = useState(initialMeal?.name ?? MEAL_TYPES[0]);
  const [title, setTitle] = useState(initialMeal?.title ?? "");
  const [mealDate, setMealDate] = useState(initialMeal?.localDate ?? localDateKey());
  const [customName, setCustomName] = useState(
    initialMeal && !MEAL_TYPES.includes(initialMeal.name) ? initialMeal.name : "",
  );
  const [items, setItems] = useState(() => (initialMeal?.items ?? []).map((item) => ({ ...item })));
  const [query, setQuery] = useState("");
  const [searchOpen,setSearchOpen]=useState(false);
  const [selectedFoodId, setSelectedFoodId] = useState("");
  const [quantity, setQuantity] = useState("100");
  const [error, setError] = useState("");
  const [quantityError, setQuantityError] = useState("");
  const [showCustomForm, setShowCustomForm] = useState(false);

  const allFoods = catalog;
  const selectedFood = allFoods.find((food) => food.id === selectedFoodId) ?? null;
  const suggestions = useMemo(() => {
    return searchFoods(allFoods,query);
  }, [allFoods, query]);
  const quantityCheck = selectedFood ? validateFoodQuantity(selectedFood, quantity) : { valid: false, error: "Select a food first." };
  let preview = null;
  if (selectedFood && quantityCheck.valid) {
    try { preview = calculateFoodNutrition(selectedFood, quantityCheck.quantity); } catch { preview = null; }
  }
  let mealTotals = { calories: 0, protein: 0, carbohydrates: 0, fat: 0 };
  try { mealTotals = calculateMealTotals(items); } catch { /* Invalid drafts stay visible and are rejected on save. */ }
  const mealName = name === "custom" ? customName.trim() : name;
  const selectableUnits = selectedFood
    ? FOOD_UNITS.find((unit) => unit.value === selectedFood.unit)
    : null;


  function selectFood(food) {
    setSearchOpen(false);
    setSelectedFoodId(food.id);
    setQuery(food.name);
    setQuantity(String(food.unit === "g" || food.unit === "ml" ? 100 : 1));
    setQuantityError("");
    setError("");
  }

  function addSelectedFood(event) {
    event.preventDefault();
    if (!selectedFood) {
      setError(allFoods.length
        ? "Select a food from the suggestions before adding it."
      : "No foods are available yet. Add a custom food using values from a source you trust.");
      return;
    }
    const validation = validateFoodQuantity(selectedFood, quantity);
    if (!validation.valid) {
      setQuantityError(validation.error);
      setError(validation.error);
      return;
    }
    try { setItems((current) => [...current, createFoodItem(selectedFood, validation.quantity)]); }
    catch (cause) { setError(cause.message || "This food could not be added safely."); return; }
    setSelectedFoodId("");
    setSearchOpen(false);
    setQuery("");
    setQuantity("100");
    setQuantityError("");
    setError("");
  }

  function updateQuantity(id, nextQuantity) {
    setItems((current) => current.map((item) => item.id === id ? { ...item, quantity: nextQuantity } : item));
  }

  function removeItem(id) {
    setItems((current) => current.filter((item) => item.id !== id));
  }

  function saveMeal(event) {
    event.preventDefault();
    if (!mealName) {
      setError("Enter a meal name.");
      return;
    }
    if (!items.length) {
      setError("Add at least one food to this meal before saving.");
      return;
    }
    if (!isValidDateKey(mealDate)) {
      setError("Choose a valid meal date.");
      return;
    }
    const validation = validateMealRecord({ name: mealName, items });
    if (!validation.valid) {
      setError(validation.error);
      return;
    }
    onSave({ id: initialMeal?.id ?? globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random()}`, name: mealName, title: title.trim(), localDate: mealDate, items });
  }

  function customFoodSaved(food) {
    onSaveCustomFood(food);
    selectFood(food);
    setShowCustomForm(false);
  }

  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={(event) => {
      if (event.target === event.currentTarget) onCancel();
    }}>
      <section ref={dialog} className="meal-editor modal-panel" aria-labelledby="meal-editor-title" aria-modal="true" role="dialog">
        <header className="modal-panel__header">
          <div>
            <span className="eyebrow">MEAL BUILDER</span>
            <h2 id="meal-editor-title">{initialMeal ? (isNew ? "Review meal" : "Edit meal") : "Add a meal"}</h2>
            <p>{PRESENTATION ? "Search the USDA catalogue. Adjust grams or choose a documented portion; your meal updates instantly." : "Choose foods and portions. Values are calculated from saved food records; demo catalogue entries are illustrative only."}</p>
          </div>
          <button aria-label="Close meal editor" className="icon-button" onClick={onCancel} type="button">×</button>
        </header>

        {showCustomForm ? (
          <CustomFoodForm onCancel={() => setShowCustomForm(false)} onSave={customFoodSaved} />
        ) : (
          <form noValidate onSubmit={saveMeal}>
            <div className="meal-editor__meal-name">
              <label className="field">
                <span>Meal</span>
                <select onChange={(event) => setName(event.target.value)} value={name}>
                  {MEAL_TYPES.map((type) => <option key={type}>{type}</option>)}
                  <option value="custom">Custom meal</option>
                </select>
              </label>
              {name === "custom" && (
                <label className="field">
                  <span>Custom name</span>
                  <input maxLength="40" onChange={(event) => setCustomName(event.target.value)} required value={customName} />
                </label>
              )}
              <label className="field"><span>Meal date</span><input onChange={event => setMealDate(event.target.value)} required type="date" value={mealDate}/></label>
              <label className="field"><span>Optional dish name</span><input maxLength="60" onChange={event => setTitle(event.target.value)} placeholder="e.g. Dal and rice" value={title}/></label>
            </div>

            <section className="food-picker" aria-labelledby="food-picker-title">
              <div className="food-picker__heading">
                <h3 id="food-picker-title">Add food</h3>
                <span>{allFoods.length.toLocaleString()} {PRESENTATION ? "USDA / saved foods" : "demo / saved foods"}</span>
              </div>
              <label className="field">
                <span>Search foods</span>
                <input
                  autoFocus
                  autoComplete="off"
                  onFocus={()=>{if(!selectedFood)setSearchOpen(true);}}
                  onKeyDown={event=>{if(event.key==='Escape')setSearchOpen(false);}}
                  onChange={(event) => {
                    setSearchOpen(true);
                    setQuery(event.target.value);
                    setSelectedFoodId("");
                    setError("");
                  }}
                  placeholder="Search food name"
                  role="combobox"
                  aria-autocomplete="list"
                  aria-expanded={searchOpen && suggestions.length > 0}
                  value={query}
                />
              </label>
              {searchOpen && suggestions.length > 0 && (
                <ul className="food-suggestions" role="listbox" aria-label="Food suggestions">
                  {suggestions.map((food) => (
                    <li key={food.id} role="option" aria-selected={selectedFoodId === food.id}>
                      <button onClick={() => selectFood(food)} type="button">
                        <span title={food.description}>{food.name}</span><small>{food.source === "demo" ? "DEMO · " : food.source === "user" ? "YOUR FOOD · " : food.source + " · "}per {food.basisAmount} {food.unit}</small>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
              {query.trim() && !suggestions.length && !selectedFood && (
                <p className="food-picker__empty" role="status">No matches for “{query}”. Try fewer words, or add a custom food from a source you trust.</p>
              )}
              {!allFoods.length && (
                <p className="food-picker__source-note">Food values entered here are illustrative demo data, not verified nutrition information. You can add a custom food from a source you trust below.</p>
              )}

              {selectedFood && (
                <div className="food-quantity-card">
                  <div className="food-quantity-card__row">
                    <strong>{selectedFood.name}</strong>
                    <label className="quantity-control">
                      <span className="sr-only">Quantity in {selectedFood.unit}</span>
                      <input
                        aria-label={`Quantity in ${selectedFood.unit}`}
                        aria-invalid={!quantityCheck.valid}
                        max={quantityCheck.max}
                        min="0.1"
                        onChange={(event) => {
                          const value = event.target.value;
                          setQuantity(value);
                          setQuantityError(validateFoodQuantity(selectedFood, value).error || "");
                          setError("");
                        }}
                        step="any"
                        type="number"
                        value={quantity}
                      />
                      <span>{selectableUnits?.value ?? selectedFood.unit}</span>
                    </label>
                  </div>
                  {quantityError && <small className="field-error" role="alert">{quantityError}</small>}
                  {selectedFood.portions?.some(p=>Number(p.gram_weight)>0)&&<label className="field"><span>USDA portion reference</span><select value="" onChange={e=>{if(e.target.value){setQuantity(e.target.value);setQuantityError("");}}}><option value="">Choose a source portion, or enter grams</option>{selectedFood.portions.filter(p=>Number(p.gram_weight)>0).map((p,i)=><option key={i} value={p.gram_weight}>{p.amount} {p.description||p.measure_unit||"source portion"} · {p.gram_weight} g</option>)}</select></label>}
                  {preview && (
                    <div className="nutrition-preview" aria-live="polite">
                      {NUTRIENT_FIELDS.map(({ key, label, unit }) => (
                        <span key={key}><strong>{display(preview[key])}</strong> {unit} {label}</span>
                      ))}
                    </div>
                  )}
                  <button className="button button--primary" disabled={!quantityCheck.valid} onClick={addSelectedFood} type="button">Add food</button>
                </div>
              )}
              <button className="text-button" onClick={() => setShowCustomForm(true)} type="button">
                + Add custom food <span>(advanced)</span>
              </button>
            </section>

            {error && <p className="form-error" role="alert">{error}</p>}

            <section className="meal-draft" aria-labelledby="meal-draft-title">
              <div className="food-picker__heading">
                <h3 id="meal-draft-title">{mealName || "Meal"} foods <span>{items.length}</span></h3>
                <div className="meal-draft__total"><strong>{display(mealTotals.calories)} kcal</strong><span>meal total</span></div>
              </div>
              {items.length ? (
                <ul className="meal-draft__items">
                  {items.map((item) => {
                    const itemCheck = validateFoodQuantity(item, item.quantity);
                    let rowTotals = { calories: 0, protein: 0, carbohydrates: 0, fat: 0 };
                    if (itemCheck.valid) {
                      try { rowTotals = calculateFoodNutrition(item, itemCheck.quantity); } catch { /* Display zero until the invalid quantity is corrected. */ }
                    }
                    return (
                      <li className="meal-draft-item" key={item.id}>
                        <div className="meal-draft-item__main">
                          <strong>{item.foodName}</strong>
                          {item.source === "user" && <small>Custom food</small>}
                          {item.source === "demo" && <small>Illustrative demo value</small>}
                          {item.source === "legacy" && <small>Previous session entry</small>}
                        </div>
                        {item.source !== "legacy" ? (
                          <label className="quantity-control quantity-control--compact">
                            <span className="sr-only">{item.foodName} quantity</span>
                            <input
                              aria-label={`${item.foodName} quantity`}
                              aria-invalid={!itemCheck.valid}
                              max={itemCheck.max}
                              min="0.1"
                              onChange={(event) => updateQuantity(item.id, event.target.value)}
                              step="any"
                              type="number"
                              value={item.quantity}
                            />
                            <span>{item.unit}</span>
                          </label>
                        ) : <span className="meal-draft-item__quantity">Previous entry</span>}
                        {!itemCheck.valid && <small className="field-error quantity-error" role="alert">{itemCheck.error}</small>}
                        <div className="meal-draft-item__nutrition">
                          <strong>{display(rowTotals.calories)} kcal</strong>
                          <small>P {display(rowTotals.protein)} · C {display(rowTotals.carbohydrates)} · F {display(rowTotals.fat)} g</small>
                        </div>
                        <button aria-label={`Remove ${item.foodName}`} className="icon-button icon-button--small" onClick={() => removeItem(item.id)} type="button">×</button>
                      </li>
                    );
                  })}
                </ul>
              ) : (
                <div className="meal-draft__empty">Your food items will appear here. Add one or more foods above.</div>
              )}
              <div className="meal-draft__summary">
                {NUTRIENT_FIELDS.map(({ key, label, unit }) => (
                  <span key={key}>{label} <strong>{display(mealTotals[key])} {unit}</strong></span>
                ))}
              </div>
            </section>

            <div className="meal-editor__actions">
              <button className="button button--quiet" onClick={onCancel} type="button">Cancel</button>
              <button className="button button--primary" type="submit">Save meal</button>
            </div>
          </form>
        )}
      </section>
    </div>
  );
}
