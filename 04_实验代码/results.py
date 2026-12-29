from query import run,Path,pd
d=next(Path().glob('08_*'))
a=pd.read_csv(next(Path().glob('06_*/pagerank_all.csv')))[['id','pagerank']]
a=a.merge(pd.read_csv(next(Path().glob('07_*/lpa_membership.csv'))),on='id').merge(pd.read_csv(d/'tsne_coordinates.csv')[['id','x','y']],on='id',how='left')
a.to_csv(d/'results.csv',index=False)
print(run("CALL dbms.graph.createGraph('email_results','Experimental outputs',1)"))
def send(q): return run(q,'email_results')
print(send("CALL db.createVertexLabel('Result','id','id','INT32',false,'pagerank','DOUBLE',false,'community','INT32',false,'x','DOUBLE',true,'y','DOUBLE',true)"))
for i in range(0,len(a),50):
 vals=[]
 for j,r in a.iloc[i:i+50].iterrows():
  fields=','.join(k+':'+str(int(v) if k in ['id','community'] else float(v)) for k,v in r.items() if pd.notna(v))
  vals.append('(:Result{'+fields+'})')
 send('CREATE '+','.join(vals))
q='MATCH (n:Result) RETURN n.id AS employee,n.pagerank AS pagerank,n.community AS community,n.x AS x,n.y AS y ORDER BY pagerank DESC'
r=send(q)
print(len(r),r.head())
r.to_csv(d/'readback.csv',index=False)
(d/'readback.cypher').write_text(q)
