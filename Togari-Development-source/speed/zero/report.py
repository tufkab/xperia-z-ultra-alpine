"""Report browser counters. Only compare intervals with the same 1080p fullscreen state."""
import ast,re
from pathlib import Path as P
def rows(name):
 out=[]
 for s in P('speed/web',name+'.log').read_text().splitlines():
  match=re.match(r'OBS timing ([0-9.]+) (\[.*?\]) (\[.*?\]) (\[.*?\])',s)
  if not match:continue
  a,b,c=map(ast.literal_eval,match.groups()[1:])
  if a[:2]!=[1920,1080] or any(c) or not a[5]:continue
  if name=='primelong' and out:
   while a[2]<out[-1][1]:a[2]+=40
  out.append([float(match[1]),*a[2:5],*b])
 return out
def report(name, start=0, end=-1):
 r=rows(name)
 if len(r)<2:return
 dt,media,total,drops,decoded,presented,painted=[b-a for a,b in zip(r[start],r[end])]
 if not dt or not total:return
 print(name,'from sample',start,'to',end,'%.3fs elapsed %.3fs media %d/%d dropped (%.2f%%) %.2f decoded %.2f presented %.2f painted fps'%(dt,media,drops,total,100*drops/total,decoded/dt,presented/dt,painted/dt))
report('accelhd')
report('prime40',0,-2)
report('primehd')
report('primehd',1)
for name in ['primeretry','primelong','primeuser']:
 if P('speed/web',name+'.log').exists():report(name)
