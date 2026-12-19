"""Reduce approved public datasets to offline dated observations. Never replace missing values with zeros."""
import csv,json,io,zipfile,sys,hashlib,collections
from pathlib import Path
src=Path(sys.argv[1]);out=Path('evidence')
years=[2010,2015,2020,2025]
metrics=['eys_mf','lfp_ya_mf','surv_15to60_mf','nostu_mf']
countries={}
for r in csv.DictReader(open(src/'hci.csv')):
    key=r['iso3c']
    assert key and key!='NA'
    col=countries.setdefault(key,dict(name=r['wbcountryname'],years={}))
    year=int(r['year'])
    assert year in years and year not in col['years']
    col['years'][year]=[round(float(r[k])*(1 if i==0 else 100),2) if r[k] not in ('','NA') else None for i,k in enumerate(metrics)]
assert len(countries)==218 and all(len(a['years'])==4 for a in countries.values())
for file,key in [('poverty.json','poverty'),('learn.csv','reading')]:
    meta,data=json.load(open(src/file))
    assert meta['pages']==1
    for r in data:
        target=countries.get(r['countryiso3code'])
        if target is None or r['value']==None: continue
        date=int(r['date'])
        if date>2025 or date<2010:continue
        if key not in target or target[key][0]<date:target[key]=[date,round(r['value'],2)]
prices={}
for r in csv.DictReader(open(src/'prices.csv')):
    if r['market_id']=='3255' and r['pricetype']=='Retail' and r['unit']=='KG' and r['currency']=='KES' and r['date'][:4] in ('2024','2025') and r['commodity'] in ('Rice','Maize flour','Wheat flour','Potatoes (Irish)'):
        key=r['date'][:7];c=r['commodity']
        assert c not in prices.setdefault(key,{})
        prices[key][c]=float(r['price'])
assert len(prices)==24
z=zipfile.ZipFile(src/'fdc.zip')
def rows(k):
    return csv.DictReader(io.TextIOWrapper(z.open(next(i for i in z.namelist() if i.endswith('/'+k+'.csv')))))
foods={r['fdc_id']:[r['description'],None,None] for r in rows('food') if r['data_type']=='foundation_food'}
for r in rows('food_nutrient'):
    if r['fdc_id'] in foods and r['nutrient_id'] in ('1003','1079') and r['amount']:
        foods[r['fdc_id']][1 if r['nutrient_id']=='1003' else 2]=float(r['amount'])
foods={k:v for k,v in foods.items() if v[1] is not None}
pack=dict(countries=countries,foods=foods,prices=prices)
print('coverage',len(countries),len(foods),len(prices),sum('poverty' in v for v in countries.values()),sum('reading' in v for v in countries.values()))
out.joinpath('atlas.json').write_text(json.dumps(pack,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
