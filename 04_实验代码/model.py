from pathlib import Path
import json
cfg=next(Path().glob('03_*'))
data=next(Path().glob('02_*'))
model={'schema':[{'label':'Employee','type':'VERTEX','primary':'id','properties':[{'name':key,'type':'INT32'} for key in ['id','department']]},{'label':'SEND_EMAIL','type':'EDGE','constraints':[['Employee','Employee']]}],'files':[{'path':str(data/'employees.csv'),'label':'Employee','format':'CSV','columns':['id','department']},{'path':str(data/'send.csv'),'label':'SEND_EMAIL','format':'CSV','SRC_ID':'Employee','DST_ID':'Employee','columns':['SRC_ID','DST_ID']}]}
(cfg/'import.json').write_text(json.dumps(model,ensure_ascii=False,indent=2))
