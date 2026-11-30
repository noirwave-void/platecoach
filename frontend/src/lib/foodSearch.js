const normalize=text=>String(text||'').toLocaleLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
export function searchFoods(foods,query,limit=8) {
  const tokens=normalize(query).split(/\s+/).filter(Boolean);
  if(!tokens.length)return [];
  // Search the full description too: the display name can be abbreviated.
  return foods.filter(food=>{const text=normalize(food.description||food.name);return tokens.every(t=>text.includes(t));}).slice(0,limit);
}
