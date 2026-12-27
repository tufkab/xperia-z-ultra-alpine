"""Generate the C6806 command table from a local Sony Novatek DTB."""
import sys,hashlib
if not __debug__: raise RuntimeError("Checks require normal Python mode")
from pathlib import Path
import re,struct
def fields(data):
 assert data[:4]==b'\xd0\x0d\xfe\xed'
 size,pos,st=struct.unpack_from('>3I',data,4)
 assert pos<size<=len(data)
 names=[]
 out={}
 while pos<size:
  t,=struct.unpack_from('>I',data,pos);pos+=4
  if t==1:
   end=data.index(0,pos)
   names.append(data[pos:end].decode());pos=(end+4)&~3
  elif t==2:names.pop()
  elif t==4:continue
  elif t==9:break
  elif t==3:
   n,s=struct.unpack_from('>II',data,pos);pos+=8
   key=data[st+s:data.index(0,st+s)].decode()
   v=data[pos:pos+n];pos=(pos+n+3)&~3
   out['/'.join(names)+'/'+key]=v
  else:raise ValueError(t)
 return out

if len(sys.argv)!=3:
 raise SystemExit("usage: panel.py sony.dtb togari-commands.h")
d=fields(sys.stdin.buffer.read() if sys.argv[1]=='-' else Path(sys.argv[1]).read_bytes())
panel=next(k.rsplit('/',1)[0] for k,v in d.items() if k.endswith('panel-name') and v==b'default novatek 1080p video\0')

out=['/* Generated from the verified C6806 default Novatek video profile. */']
for name,key,count in [
 ('early','somc,mdss-dsi-cabc-early-on-command',18),
 ('init_seq','somc,mdss-dsi-init-command',384),
 ('on','qcom,mdss-dsi-on-command',1),
 ('off','qcom,mdss-dsi-off-command',2)]:
 data=d[panel+'/'+key]
 if name=='init_seq':
  assert hashlib.sha256(data).hexdigest()=='6d410c6eb57aef7919739a7dc5c4d4b5d9feee2960b7cbfef2734a399c028cba'
 out.append('static const struct togari_cmd '+name+'[] = {')
 i=0
 for _ in range(count):
  dt,last,vc,ack,wait,n=struct.unpack_from('>BBBBBH',data,i)
  assert last==1 and vc==ack==0 and (dt,n) in [(0x05,1),(0x15,2)]
  i+=7
  val=data[i:i+n].ljust(2,b'\0')
  out.append('\t{ %d, %3d, { 0x%02x, 0x%02x } },'%(n,wait,*val))
  i+=n
 assert i==len(data)
 out.append('};')
 print(name,count,i)
Path(sys.argv[2]).write_text('\n'.join(out)+'\n')
