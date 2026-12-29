from pathlib import Path
import pandas as pd,json
d=next(Path().glob('05_*'))
c=next(Path().glob('03_*'))
m=json.loads((c/'import.json').read_text())
e=pd.read_csv(d/'edges.csv')
e[e.src!=e.dst].to_csv(d/'loopfree.csv',header=False,index=False)
m['files'][1]['path']=str(d/'loopfree.csv')
(c/'loopfree.json').write_text(json.dumps(m,indent=2))
