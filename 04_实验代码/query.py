from pathlib import Path
import pandas as pd
from neo4j import GraphDatabase
d=next(Path().glob('05_*'))
import requests
session=requests.Session()
url="http://127.0.0.1:17070"
login=session.post(url+"/login",json={"user":"admin","password":Path(".secret").read_text().strip()})
session.headers.update(Authorization="Bearer "+login.json()["jwt"])
def run(q,graph="email_network"):
 r=session.post(url+"/cypher",json={"graph":graph,"script":q})
 if not r.ok: raise ValueError(r.text[:350])
 data=r.json()
 return pd.DataFrame(data["result"],columns=[x["name"] for x in data["header"]])
queries=dict(nodes='MATCH (n:Employee) RETURN n.id AS id,n.department AS department ORDER BY id',edges='MATCH (a:Employee)-[:SEND_EMAIL]->(b:Employee) RETURN a.id AS src,b.id AS dst',count_nodes='MATCH (n:Employee) RETURN count(n) AS total',count_edges='MATCH ()-[r:SEND_EMAIL]->() RETURN count(r) AS total',departments='MATCH (n:Employee) RETURN n.department AS department,count(n) AS employees ORDER BY employees DESC',top_out='MATCH (a:Employee)-[r:SEND_EMAIL]->(b:Employee) RETURN a.id AS employee,count(r) AS degree ORDER BY degree DESC,employee LIMIT 10',top_in='MATCH (a:Employee)-[r:SEND_EMAIL]->(b:Employee) RETURN b.id AS employee,count(r) AS degree ORDER BY degree DESC,employee LIMIT 10',pairs='MATCH (a:Employee)-[r:SEND_EMAIL]->(b:Employee) RETURN a.department AS sender,b.department AS receiver,count(r) AS links ORDER BY links DESC LIMIT 10',neighbors='MATCH (a:Employee {id: 0})-[:SEND_EMAIL]-(b:Employee) RETURN DISTINCT b.id AS neighbor',local='MATCH (a:Employee {id: 0})-[r:SEND_EMAIL]->(b:Employee) RETURN a.id AS sender,b.id AS receiver LIMIT 35')
if __name__=='__main__':
 for key,q in queries.items():
  data=run(q)
  print(key,len(data),data.head(2),flush=True)
  (d/(key+'.cypher')).write_text(q)
  data.to_csv(d/(key+'.csv'),index=False)
