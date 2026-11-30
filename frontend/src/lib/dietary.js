export const DIETARY_PATTERNS = [
  {id:'vegetarian',label:'Vegetarian',icon:'plant',description:'Plant foods and dairy. No eggs, meat or fish.'},
  {id:'eggetarian',label:'Eggetarian',icon:'egg',description:'Vegetarian foods plus eggs. No meat or fish.'},
  {id:'non_vegetarian',label:'Non-vegetarian',icon:'food',description:'All four meal patterns, including vegetarian options.'},
  {id:'vegan',label:'Vegan',icon:'vegan',description:'Plant ingredients only. No animal-derived foods.'},
];
export function normalizeDietaryPattern(value){
  if(value==null||value===''||value==='none')return 'non_vegetarian';
  return DIETARY_PATTERNS.some(d=>d.id===value)?value:null;
}
export const dietaryLabel=value=>DIETARY_PATTERNS.find(d=>d.id===normalizeDietaryPattern(value))?.label||'Choose a dietary preference';
export function recipeFitsDiet(food,pattern){
  const normalized=normalizeDietaryPattern(pattern);
  if(!normalized)return false;
  return normalized==='non_vegetarian'||Array.isArray(food?.dietaryPatterns)&&food.dietaryPatterns.includes(normalized);
}
export function mealDietLabel(food){
  const tags=food?.dietaryPatterns||[];
  return tags.includes('vegan')?'Vegan':tags.includes('vegetarian')?'Vegetarian · dairy':tags.includes('eggetarian')?'Eggetarian':'Non-vegetarian';
}
