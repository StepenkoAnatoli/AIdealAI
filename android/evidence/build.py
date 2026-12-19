"""Build a self-contained document. Dataset values are always rendered as text."""
from pathlib import Path
import sys,json
folder=Path(__file__).parent
def build():
    pack={}
    for file in ['atlas','scenarios','lessons']:
        pack[file]=json.loads((folder/(file+'.json')).read_text())
    assert len(pack['atlas']['countries'])==218
    assert len(pack['atlas']['foods'])==399
    assert len(pack['atlas']['prices'])==24
    assert all(len(row)==4 for row in pack['atlas']['prices'].values())
    assert all(len(v)==6 for v in pack['scenarios']['wheat'])
    return (folder/'template.html').read_text().replace('/*PACK*/',json.dumps(pack,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<',r'\u003c'))
if __name__=='__main__':
    Path(sys.argv[1]).write_text(build())
if __name__=='__main__':
    countries=json.loads((folder/'atlas.json').read_text())['countries']
    with Path(sys.argv[1]).with_name('indicators.tsv').open('w') as f:
        for code,country in countries.items():
            print(code,country['name'],*country.get('poverty',['','']),*country.get('reading',['','']),sep='\t',file=f)
