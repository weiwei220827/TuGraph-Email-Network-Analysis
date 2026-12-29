from pathlib import Path
import pandas as pd,networkx as nx,numpy as np,time
from sklearn.metrics import normalized_mutual_info_score,adjusted_rand_score
d=next(Path().glob('05_*'))
pr=next(Path().glob('06_*'))
lp=next(Path().glob('07_*'))
nodes=pd.read_csv(d/'nodes.csv').set_index('id')
g=nx.DiGraph()
g.add_nodes_from(nodes.index)
g.add_edges_from((a,b) for a,b in pd.read_csv(d/'edges.csv').itertuples(index=False,name=None) if a!=b)
assert len(g)==1005 and g.size()==24929
nodes['indegree']=pd.Series(dict(g.in_degree()))
nodes['outdegree']=pd.Series(dict(g.out_degree()))
ref=pd.Series(nx.pagerank(g,alpha=.85,max_iter=200,tol=1e-13))
nodes['pagerank']=pd.read_csv(pr/'native.csv').set_index('id').pagerank
nodes['reference']=ref
nodes['error']=(nodes.pagerank-ref).abs()
assert not nodes.isna().any().any()
nodes.to_csv(pr/'pagerank_validation.csv')
nodes=nodes.sort_values('pagerank',ascending=False)
nodes.to_csv(pr/'pagerank_all.csv')
nodes.head(20).to_csv(pr/'pagerank_top20.csv')
nodes.groupby('department').pagerank.describe().to_csv(pr/'pagerank_department.csv')
print(nodes.head(),nodes.error.max(),nodes[['pagerank','indegree','outdegree']].corr(method='spearman'))
u=g.to_undirected()
runs=[]
for seed in range(10):
 t=time.perf_counter()
 comm=list(nx.community.asyn_lpa_communities(u,seed=seed))
 elapsed=time.perf_counter()-t
 membership=pd.Series({i:k for k,c in enumerate(comm) for i in c}).reindex(nodes.index)
 counts=membership.value_counts()
 runs.append([seed,len(comm),counts.max(),counts.min(),nx.community.modularity(u,comm),normalized_mutual_info_score(nodes.department,membership),adjusted_rand_score(nodes.department,membership),elapsed])
 membership.rename('community').to_csv(lp/f'run{seed}.csv')
r=pd.DataFrame(runs,columns=['seed','communities','largest','smallest','modularity','NMI','ARI','seconds'])
r.to_csv(lp/'lpa_runs.csv',index=False)
r.iloc[:,1:].agg(['mean','std']).to_csv(lp/'lpa_summary.csv')
k=(r.modularity-r.modularity.median()).abs().idxmin()
m=pd.read_csv(lp/f'run{k}.csv')
m.to_csv(lp/'lpa_membership.csv',index=False)
m.community.value_counts().to_csv(lp/'lpa_community_sizes.csv')
print(r,k)
