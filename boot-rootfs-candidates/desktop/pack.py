from packages import *
import shutil
paths=[P(p) for p in P('paths').read_text().splitlines()]
with tarfile.open('desktop.tar','w') as t:
 for p in paths:
  t.add(p,arcname='packages/'+p.name)
 t.add('../alpine-minirootfs-3.22.8-armv7.tar.gz',arcname='base.tar.gz')
print('Desktop bundle',P('desktop.tar').stat().st_size,hashlib.sha256(P('desktop.tar').read_bytes()).hexdigest())
a=get('novnc')
with tar(split(split(split(a.read_bytes())[1])[1])[0]) as t:
 for i in t:
  if not i.isfile() or not i.name.startswith('usr/share/novnc/') or '..' in i.name: continue
  f=P('web')/i.name.split('/',3)[3]
  if f.parts[1] not in ('core','vendor','LICENSE.txt','AUTHORS'):continue
  f.parent.mkdir(exist_ok=True,parents=True)
  f.write_bytes(t.extractfile(i).read())
