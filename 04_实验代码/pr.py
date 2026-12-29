from query import run,Path
import time
p=next(Path().glob('06_*'))
assert run('MATCH ()-[r:SEND_EMAIL]->() RETURN count(r) AS n','email_loopfree').iloc[0,0]==24929
for n in [199,200]:
 q=f'CALL algo.pagerank({n}) YIELD node,pr RETURN node.id AS id,pr AS pagerank ORDER BY pagerank DESC'
 start=time.perf_counter()
 a=run(q,'email_loopfree')
 print(q,len(a),time.perf_counter()-start,a.pagerank.sum(),a.head())
 if n==199: prev=a.set_index('id').pagerank
 else: print('L1',abs(prev-a.set_index('id').pagerank).sum())
a.to_csv(p/'native.csv',index=False)
(p/'native.cypher').write_text(q)
