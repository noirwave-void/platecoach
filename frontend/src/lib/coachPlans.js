const KEYS=['calories_kcal','protein_g','carbohydrate_g','fat_g'];
// Portion planning is deterministic and separate from the individual taste model.
export function buildMealPairs(rows,remaining={},selectedScale=1) {
  const pairs=[];
  for(let a=0;a<rows.length;a++)for(let b=a+1;b<rows.length;b++){
    const source=[rows[a],rows[b]];
    const base=Object.fromEntries(KEYS.map(k=>[k,source.reduce((n,r)=>n+Number(r.nutrients[k])/selectedScale,0)]));
    if(KEYS.some(k=>!Number.isFinite(base[k])||base[k]<0))continue;
    const ceiling=Math.min(1.5,...KEYS.filter(k=>remaining[k]!=null&&base[k]>0).map(k=>Number(remaining[k])/base[k]));
    const scale=Math.floor((ceiling+1e-10)*20)/20;
    if(scale<.5)continue;
    const nutrients=Object.fromEntries(KEYS.map(k=>[k,base[k]*scale]));
    if(KEYS.some(k=>remaining[k]!=null&&nutrients[k]>Number(remaining[k])+1e-8))continue;
    const adjusted=source.map(r=>({...r,quantity:r.quantity?Number(r.quantity)*scale/selectedScale:undefined,
      nutrients:Object.fromEntries(KEYS.map(k=>[k,Number(r.nutrients[k])*scale/selectedScale])),food:{...r.food,portionScale:scale}}));
    const coverage=KEYS.filter(k=>Number(remaining[k])>0).map(k=>nutrients[k]/Number(remaining[k]));
    pairs.push({first:adjusted[0],second:adjusted[1],nutrients,scale,coverage:coverage.length?coverage.reduce((a,b)=>a+b,0)/coverage.length:0});
  }
  return pairs.sort((a,b)=>b.coverage-a.coverage);
}
