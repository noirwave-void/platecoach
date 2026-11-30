import {Icon} from './PrototypeShell.jsx';

export const MEAL_IMAGES = {
  'demo-usda-recipe:0': ['chicken-rice','Roasted chicken breast, white rice and broccoli'],
  'demo-usda-recipe:1': ['lentil-rice','Cooked lentils and white rice'],
  'demo-usda-recipe:2': ['banana-oats','Plain yogurt with banana and rolled oats'],
  'demo-usda-recipe:3': ['egg-avocado','Hard-boiled eggs, avocado and white rice'],
  'demo-usda-recipe:4': ['chicken-lentils','Roasted chicken breast, lentils and broccoli'],
  'demo-usda-recipe:5': ['yogurt-mini','Small plain yogurt, banana and oat bowl'],
  'demo-usda-recipe:6': ['chana-chawal','Cooked chickpeas, rice, raw tomato and cumin'],
  'demo-usda-recipe:7': ['rajma-chawal','Cooked kidney beans, rice, raw tomato and cumin'],
  'demo-usda-recipe:8': ['dal-palak','Cooked lentils, spinach, rice and cumin'],
  'demo-usda-recipe:9': ['tofu-palak','Plain firm tofu, cooked spinach, rice and cumin'],
  'demo-usda-recipe:10': ['aloo-chana','Boiled potato, chickpeas, raw cucumber and tomato'],
  'demo-usda-recipe:11': ['khichdi-bowl','Measured lentil-rice assembly with spinach and cumin'],
  'demo-usda-recipe:12': ['paneer-palak','Paneer, cooked spinach, rice and cumin'],
  'demo-usda-recipe:13': ['dahi-chana','Plain yogurt, chickpeas, raw cucumber and cumin'],
  'demo-usda-recipe:14': ['egg-chana','Hard-boiled eggs, chickpeas, rice and raw tomato'],
  'demo-usda-recipe:15': ['egg-palak','Hard-boiled eggs, cooked spinach, rice and cumin'],
  'demo-usda-recipe:16': ['chicken-chana','Roasted chicken breast, chickpeas, rice and raw tomato'],
  'demo-usda-recipe:17': ['salmon-rice','Cooked salmon, white rice and raw broccoli'],
};

// Only exact known assemblies receive photos. Arbitrary catalogue foods keep neutral icons.
export function FoodVisual({id, name='', eager=false}) {
  const image=MEAL_IMAGES[id];
  if(image)return <img className="meal-photo" src={`/images/meals/${image[0]}.jpg`} alt={image[1]} loading={eager?'eager':'lazy'} decoding="async"/>;
  const label=/banana|fruit|apple|avocado/i.test(name)?'fruit':/rice|oat|grain|bread/i.test(name)?'grain':/yogurt|milk|cheese/i.test(name)?'dairy':/broccoli|lentil|vegetable|bean/i.test(name)?'plant':'food';
  return <div className={`food-category food-category--${label}`} aria-label={`${label} entry`}><Icon name={label} size={28}/></div>;
}
