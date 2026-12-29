from pathlib import Path
import networkx as nx, pandas as pd,json
src=next(Path().glob('01_*'))
out=next(Path().glob('02_*'))
edges=pd.read_csv(src/'email-Eu-core.txt',sep=r'\s+',names=['src','dst'])
nodes=pd.read_csv(next(src.glob('*labels.txt')),sep=r'\s+',names=['id','department'])
g=nx.DiGraph()
g.add_nodes_from(nodes.id)
g.add_edges_from(edges.itertuples(index=False,name=None))
h=g.copy()
h.remove_edges_from(list(nx.selfloop_edges(h)))
u=h.to_undirected()
nodes.to_csv(out/'employees.csv',index=False,header=False)
edges.to_csv(out/'send.csv',index=False,header=False)
for name,G in [('directed',h),('projection',u)]:
 pd.DataFrame(G.edges(),columns=['src','dst']).to_csv(out/(name+'.csv'),index=False)
pd.DataFrame([(i,g.in_degree(i),g.out_degree(i),u.degree(i)) for i in g],columns=['id','in','out','projected']).to_csv(out/'degrees.csv',index=False)
nodes.groupby('department').size().to_csv(out/'departments.csv')
print(len(edges),len(nodes),nodes.department.nunique(),edges.duplicated().sum(),nx.number_of_selfloops(g),nodes.isna().sum().sum()+edges.isna().sum().sum(),set(g)-set(nodes.id),min(g),max(g))
for G in (g,h,u):
 print(G,len(list(nx.isolates(G))),list(nx.isolates(G)),(nx.number_weakly_connected_components(G),nx.number_strongly_connected_components(G)) if G.is_directed() else nx.number_connected_components(G))
