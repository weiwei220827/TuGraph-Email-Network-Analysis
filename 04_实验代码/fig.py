from pathlib import Path
import pandas as pd,numpy as np,matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',size=15)
plt.rcParams.update({'font.family':'Liberation Serif','font.size':15,'pdf.fonttype':42,'figure.figsize':(10,5.6),'figure.constrained_layout.use':True})
dest=next(Path().glob('09_*'))
def save(name,data,x='',y=''):
 ax=plt.gca()
 ax.set_xlabel(x,fontproperties=font)
 ax.set_ylabel(y,fontproperties=font)
 data.to_csv(dest/(name+'.csv'),index=False)
 for ext in ['pdf','png']: plt.savefig(dest/(name+'.'+ext),dpi=425)
 plt.close()
d=pd.read_csv(next(Path().glob('02_*/departments.csv')))
plt.bar(d.department,d['0'],color='#47758d')
plt.xticks(range(0,42,2))
save('Fig01_部门员工数量分布',d,'部门编号','员工人数')
d=pd.read_csv(next(Path().glob('02_*/degrees.csv')))
for key,label,color in [('in','入度','#386e92'),('out','出度','#bf7540')]:
 s=d[key].value_counts().sort_index()
 plt.scatter(s.index,s.values,s=23,color=color,label=label,alpha=.7)
plt.yscale('log')
plt.legend(prop=font)
save('Fig02_员工入度与出度分布',d,'度数','员工人数（对数刻度）')
import networkx as nx
a=pd.read_csv(next(Path().glob('06_*/pagerank_all.csv')))
top=a.head(20).iloc[::-1]
plt.figure(figsize=(9,8))
plt.barh(top.id.astype(str),top.pagerank,color='#47758d')
save('Fig03_PageRank排名前20',top,'PageRank','员工 ID')
plt.scatter(a.indegree,a.pagerank,s=22,alpha=.48,color='#386e92')
save('Fig04_PageRank与入度关系',a,'入度','PageRank')
m=pd.read_csv(next(Path().glob('07_*/lpa_membership.csv'))).set_index('id').community
sizes=m.value_counts().sort_index()
plt.bar(sizes.index,sizes.values,color='#47758d')
plt.xticks(sizes.index)
plt.yscale('log')
save('Fig05_LPA社区规模分布',sizes.rename('n').reset_index(),'社区编号','人数（对数刻度）')
g=nx.Graph()
g.add_nodes_from(sorted(m.index))
g.add_edges_from((i,j) for i,j in pd.read_csv(next(Path().glob('05_*/edges.csv'))).itertuples(index=False,name=None) if i!=j)
pos=nx.spring_layout(g,seed=42,iterations=60)
plt.figure(figsize=(10,8))
nx.draw_networkx_edges(g,pos,width=.25,alpha=.055)
nx.draw_networkx_nodes(g,pos,node_color=[m[i] for i in g],cmap='tab20',node_size=[18+g.degree(i)*.31 for i in g],linewidths=0)
plt.axis('off')
save('Fig06_LPA社区网络可视化',pd.DataFrame([(i,*pos[i],m[i]) for i in g],columns=['id','x','y','community']))
d=pd.read_csv(next(Path().glob('08_*/tsne_coordinates.csv')))
big=d.department.value_counts().index[:8]
plt.figure(figsize=(11,7))
for k in [-1,*big]:
 z=d[~d.department.isin(big)] if k==-1 else d[d.department==k]
 plt.scatter(z.x,z.y,c='#c9cdd1' if k==-1 else None,s=25,alpha=.8,label='其他部门' if k==-1 else f'部门 {k}')
plt.legend(prop=font,bbox_to_anchor=(1.01,1),loc='upper left')
save('Fig07_Node2Vec二维嵌入可视化',d,'t-SNE 1','t-SNE 2')
r=pd.read_csv(next(Path().glob('08_*/node2vec_metrics.csv')))
for q,v in r.groupby('q'):
 s=v.groupby(['dim','seed']).accuracy.mean().groupby(level=0)
 plt.errorbar(range(3),s.mean(),yerr=s.std(),marker='o',capsize=5,label=f'q = {q}')
plt.xticks(range(3),[32,64,128])
plt.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.15))
save('Fig08_嵌入维度及q参数对分类准确率的影响',r,'嵌入维度','准确率')
b=pd.read_csv(next(Path().glob('08_*/classification_baselines.csv')))
z=pd.concat([b,r[(r.dim==64)&(r.q==1)]]).groupby('model')[['accuracy','macro_f1','weighted_f1']].mean().loc[['majority','degrees','Node2Vec']]
z.plot.bar(rot=0,color=['#47758d','#bf7540','#508575'],figsize=(10,6))
plt.legend(loc='upper left')
plt.ylim(0,1)
save('Fig09_不同节点表示方法分类效果比较',z.reset_index(),'','分类得分')
