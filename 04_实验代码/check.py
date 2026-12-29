from query import run,Path,pd
import numpy as np
def folder(k):return next(Path().glob(f'{k:02d}_*'))
e=pd.read_csv(folder(5)/'edges.csv')
assert sorted(map(tuple,e.values))==sorted(map(tuple,pd.read_csv(folder(2)/'send.csv',header=None).values))
n=pd.read_csv(folder(5)/'nodes.csv')
assert sorted(map(tuple,n.values))==sorted(map(tuple,pd.read_csv(folder(2)/'employees.csv',header=None).values))
d=folder(8)
a=pd.read_csv(d/'results.csv').sort_values('id')
b=pd.read_csv(d/'readback.csv').sort_values('employee')
np.testing.assert_allclose(a.values,b.values,atol=1e-9,equal_nan=True)
assert len(pd.read_csv(d/'node2vec_metrics.csv'))==135
f=pd.read_csv(d/'embedding_64d.csv')
n[~n.id.isin(f.id)].to_csv(d/'isolates.csv',index=False)
files=list(d.glob('vec_*.csv'))
assert len(files)==27
for path in files:
 z=pd.read_csv(path)
 assert z.id.equals(f.id) and len(z)==986 and np.isfinite(z.values).all()
t=pd.read_csv(folder(6)/'pagerank_validation.csv')
t['normalized']=t.pagerank/t.pagerank.sum()
t['normalized_error']=(t.normalized-t.reference).abs()
t.to_csv(folder(6)/'pagerank_validation.csv',index=False)
print(t.normalized_error.max(),len(files),len(n),len(e),len(b))
print(run('MATCH (n:Employee) RETURN count(n) AS employees'))
