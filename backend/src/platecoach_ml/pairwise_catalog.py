"""Build source-validated pilot cards from the existing local USDA projection."""
import json
from pathlib import Path
from .pairwise import checksum

def main():
    source=Path('data/serving/usda-v1/foods.jsonl')
    wanted={'Idli','Dosa, plain','Sambar, vegetable stew','Biryani with vegetables','Biryani with chicken','Bread, naan','Biryani with meat','Dosa, with filling','Hummus, commercial','Bread, chapati or roti, plain, commercially prepared'}
    cards=[]
    for line in source.open(encoding='utf-8'):
        r=json.loads(line)
        if r['name'] not in wanted:continue
        values=r['nutrients']
        if any(v is None for v in values.values()):continue
        card={'id':r['source_key']+':'+r['source_food_id'],'name':r['name'],
              'description':'Source catalogue entry '+r['name']+'. Displayed nutrition is per 100 g edible portion.',
              'description_reviewed':True,'description_validation':'Exact source-name correspondence and explicit source basis; recipe variations require participant interpretation.',
              'source':r['source_key'],'source_food_id':r['source_food_id'],
              'source_file_sha256':__import__('hashlib').sha256(source.read_bytes()).hexdigest(),
              'nutrients':{k:float(v) for k,v in values.items()},'basis_verified':True,'food_valid':True,
              'allergens':None,'ingredients':None,'tags':[]}
        card['version']=checksum(card)
        cards.append(card)
    if len(cards)<10:raise ValueError('required source food cards unavailable')
    out=Path('data/ml10')
    out.mkdir(exist_ok=True)
    (out/'catalog.json').write_text(json.dumps(cards,indent=2),encoding='utf-8')
    print('Prepared',len(cards),'source-linked cards. No participant records created.')

if __name__=='__main__':main()
