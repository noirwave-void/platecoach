const KEYS=['calories_kcal','protein_g','carbohydrate_g','fat_g'];
// Deterministic planning objective, never a confidence or clinical suitability score.
export function nutritionLoss(n,r={}) {
  if(r.calories_kcal==null)return 0;
  const deficit=(k,f)=>Math.max(0,Number(r[k]||0)-n[k])/Math.max(Number(r[k]||0),f);
  const excess=(k,f)=>Math.min(2,Math.max(0,n[k]-Math.max(0,Number(r[k]||0)))/Math.max(Math.abs(Number(r[k]||0)),f));
  return .55*deficit('protein_g',25)+.35*deficit('calories_kcal',1)+.05*excess('carbohydrate_g',50)+.04*excess('fat_g',20)+.01*excess('protein_g',25);
}
export function macroDeviationText(n,r={}) {
  return [['protein_g','protein'],['carbohydrate_g','carbs'],['fat_g','fat']]
    .filter(([k])=>r[k]!=null&&n[k]>Math.max(0,r[k])+.05)
    .map(([k,label])=>`${(n[k]-Math.max(0,r[k])).toFixed(1)}g ${label} over remaining`).join('; ');
}
export function buildMealPairs(rows,remaining={},selectedScale=1) {
  if(remaining.calories_kcal!=null&&remaining.calories_kcal<=0)return [];
  const pairs=[];
  for(let a=0;a<rows.length;a++)for(let b=a+1;b<rows.length;b++){
    const source=[rows[a],rows[b]];
    const scales=source.map(r=>Number(r.food?.portionScale)||Number(selectedScale)||1);
    const base=source.map((r,i)=>Object.fromEntries(KEYS.map(k=>[k,Number(r.nutrients[k])/scales[i]])));
    if(base.some(n=>KEYS.some(k=>!Number.isFinite(n[k])||n[k]<0)))continue;
    let best=null;
    // Independently sized measured portions; no macro can veto an eligible meal.
    const options=remaining.calories_kcal==null?[1]:Array.from({length:26},(_,i)=>(i+5)/20);
    for(const x of options)for(const y of options){
      const nutrients=Object.fromEntries(KEYS.map(k=>[k,base[0][k]*x+base[1][k]*y]));
      if(remaining.calories_kcal!=null&&nutrients.calories_kcal>remaining.calories_kcal+1e-8)continue;
      const loss=nutritionLoss(nutrients,remaining),distance=Math.abs(x-1)+Math.abs(y-1);
      if(!best||loss<best.loss-1e-10||(Math.abs(loss-best.loss)<1e-10&&distance<best.distance))best={nutrients,loss,distance,scales:[x,y]};
    }
    if(!best)continue;
    const adjusted=source.map((r,i)=>({...r,quantity:r.quantity?Number(r.quantity)*best.scales[i]/scales[i]:undefined,
      nutrients:Object.fromEntries(KEYS.map(k=>[k,base[i][k]*best.scales[i]])),food:{...r.food,portionScale:best.scales[i]}}));
    pairs.push({...best,tasteOrder:source.every(r=>r.ranking_mode==='experimental_pairwise')?a+b:0,first:adjusted[0],second:adjusted[1],scale:best.scales[0],coverage:remaining.calories_kcal==null?0:1-best.loss});
  }
  // Retain backend taste order when nutrition fits are comparable.
  return pairs.sort((a,b)=>Math.floor(a.loss/.2)-Math.floor(b.loss/.2)||a.tasteOrder-b.tasteOrder||a.loss-b.loss);
}
