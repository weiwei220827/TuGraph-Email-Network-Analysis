from pathlib import Path
import pandas as pd,numpy as np,networkx as nx
from sklearn.model_selection import StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score,f1_score
from sklearn.dummy import DummyClassifier
from sklearn.manifold import TSNE
d=next(Path().glob('05_*'))
out=next(Path().glob('08_*'))
labels=pd.read_csv(d/'nodes.csv').set_index('id').department
g=nx.DiGraph()
g.add_nodes_from(labels.index)
g.add_edges_from((a,b) for a,b in pd.read_csv(d/'edges.csv').itertuples(index=False,name=None) if a!=b)
features=pd.DataFrame([(g.in_degree(i),g.out_degree(i)) for i in labels.index],index=labels.index)
x=pd.read_csv(out/'vec_64_1_42.csv',index_col=0)
x.to_csv(out/'embedding_64d.csv')
y=labels.loc[x.index]
y=y[y.groupby(y).transform('size')>=5]
folds=list(StratifiedKFold(5,shuffle=True,random_state=42).split(y,y))
pd.DataFrame([(k,i) for k,(_,test) in enumerate(folds) for i in y.index[test]],columns=['fold','id']).to_csv(out/'folds.csv',index=False)
def score(data,name):
 rows=[]
 for k,(tr,te) in enumerate(folds):
  model=DummyClassifier(strategy='most_frequent') if name=='majority' else make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000))
  z=data.loc[y.index]
  pred=model.fit(z.iloc[tr],y.iloc[tr]).predict(z.iloc[te])
  rows.append([name,k,accuracy_score(y.iloc[te],pred),*[f1_score(y.iloc[te],pred,average=a,zero_division=0) for a in ['macro','weighted']]])
 return pd.DataFrame(rows,columns=['model','fold','accuracy','macro_f1','weighted_f1'])
base=pd.concat([score(features,t) for t in ['majority','degrees']])
base.to_csv(out/'classification_baselines.csv',index=False)
allruns=[]
for f in sorted(out.glob('vec_*.csv')):
 _,dim,q,seed=f.stem.split('_')
 allruns.append(score(pd.read_csv(f,index_col=0),'Node2Vec').assign(dim=int(dim),q=float(q),seed=int(seed)))
r=pd.concat(allruns)
r.to_csv(out/'node2vec_metrics.csv',index=False)
summary=r.groupby(['dim','q','seed'])[['accuracy','macro_f1','weighted_f1']].mean().groupby(level=[0,1]).agg(['mean','std'])
summary.to_csv(out/'node2vec_summary.csv')
print(len(y),y.nunique(),base.groupby('model').mean(),summary)
coords=TSNE(random_state=42,perplexity=30).fit_transform(x)
pd.DataFrame(coords,index=x.index,columns=['x','y']).assign(department=labels).to_csv(out/'tsne_coordinates.csv')
