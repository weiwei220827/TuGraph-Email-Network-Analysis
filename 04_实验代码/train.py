from pathlib import Path
import numpy as np,networkx as nx,pandas as pd,random,time,resource,itertools,os
from gensim.models import Word2Vec
from concurrent.futures import ProcessPoolExecutor
d=next(Path().glob('05_*'))
out=next(Path().glob('08_*'))
g=nx.Graph()
g.add_nodes_from(pd.read_csv(d/'nodes.csv').id)
g.add_edges_from((a,b) for a,b in pd.read_csv(d/'edges.csv').itertuples(index=False,name=None) if a!=b)
assert len(g)==1005 and g.size()==16064
neighbors={i:sorted(g[i]) for i in g if g.degree(i)}
def train(config):
 dim,q,seed=config
 start=time.perf_counter()
 rng=random.Random(seed)
 ids=sorted(neighbors)
 words={i:str(i) for i in ids}
 walks=[]
 for _ in range(20):
  rng.shuffle(ids)
  for i in ids:
   path=[i]
   while len(path)<40:
    j=rng.choice(neighbors[path[-1]])
    if len(path)>1 and q!=1:
     t=path[-2]
     weight=1 if t==j or j in g[t] else 1/q
     if rng.random()*max(1,1/q)>weight: continue
    path.append(j)
   walks.append([words[j] for j in path])
 walk=time.perf_counter()-start
 print(config,len(walks),walk,flush=True)
 model=Word2Vec(walks,vector_size=dim,window=10,sg=1,min_count=1,workers=1,seed=seed,epochs=10)
 v=pd.DataFrame([model.wv[str(i)] for i in sorted(ids)],index=sorted(ids))
 v.index.name='id'
 v.to_csv(out/f'vec_{dim}_{q}_{seed}.csv')
 return [dim,q,seed,len(ids),walk,time.perf_counter()-start-walk,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss]
if __name__=='__main__':
 params=list(itertools.product([32,64,128],[0.5,1,2],[42,43,44]))
 with ProcessPoolExecutor(1) as pool: first=pool.submit(train,params[0]).result()
 free=int(next(x for x in open('/proc/meminfo') if x.startswith('MemAvailable')).split()[1])
 with ProcessPoolExecutor(min(26,max(1,free//(4*first[-1])))) as pool: results=[first]+list(pool.map(train,params[1:]))
 pd.DataFrame(results,columns=['dim','q','seed','n','walk_s','train_s','peak_KiB']).to_csv(out/'node2vec_parameters.csv',index=False)
