from pathlib import Path as P
import base64,hashlib,tarfile,io,subprocess,zlib,sys,re,concurrent.futures,functools
def split(b):
 d=zlib.decompressobj(31);s=d.decompress(b);assert d.eof;return s,d.unused_data
def tar(b):return tarfile.open(fileobj=io.BytesIO(b+b'\0'*1024))
index={};provided={}
for repo in ['main','community']:
 signature,payload=split(P(repo+'/APKINDEX.tar.gz').read_bytes())
 with tar(signature) as archive:
  sig=next(m for m in archive if m.isfile())
  key=P('../alpine-root/etc/apk/keys')/P(sig.name[10:]).name
  assert key.name.startswith('alpine-devel@lists.alpinelinux.org-') and key.name.endswith('.rsa.pub')
  P(repo+'/index.sig').write_bytes(archive.extractfile(sig).read())
 subprocess.run(['openssl','dgst','-sha1','-verify',key,'-signature',repo+'/index.sig'],check=True,input=payload,stdout=subprocess.DEVNULL)
 idx=tar(split(payload)[0]).extractfile('APKINDEX').read().decode()
 for r in idx.split('\n\n'):
  if 'P:' not in r:continue
  it=dict(x.split(':',1) for x in r.splitlines() if ':' in x)
  n=it['P'];it['repo']=repo
  index[n]=it
  for prov in it.get('p','').split():
   provided.setdefault(prov.split('=')[0],[]).append(n)
def show(names):
 for n in sorted(index):
  if re.fullmatch(names,n): print(n,index[n]['V'],index[n]['S'],index[n].get('D','')[:165])
if __name__=='__main__':show(sys.argv[1])
def closure(names):
 have=set()
 while names:
  n=names.pop()
  if n in have:continue
  have.add(n)
  for dep in index[n].get('D','').split():
   if dep.startswith('!'):continue
   d=re.split(r'[=<>~]',dep)[0]
   if d=='/bin/sh': d='busybox'
   if d in index:names.append(d)
   elif d in provided:
    opts=provided[d]
    if set(opts)&have:continue
    names.append(max(opts,key=lambda n:int(index[n].get('k','0'))))
   else: raise Exception((n,d))
 return sorted(have)
def verify(p,b):
 assert len(b)==int(p['S'])
 _,raw=split(b);ctl,data=split(raw)
 assert p['C']=='Q1'+base64.b64encode(hashlib.sha1(raw[:-len(data)]).digest()).decode()
 cfg=tar(ctl).extractfile('.PKGINFO').read().decode()
 assert 'datahash = '+hashlib.sha256(data).hexdigest() in cfg
def get(n):
 p=index[n];a=P(p['repo'])/(n+'-'+p['V']+'.apk')
 if not a.exists():
  u='https://dl-cdn.alpinelinux.org/alpine/v3.22/'+p['repo']+'/armv7/'+a.name
  subprocess.run(['curl','--retry','2','--max-time','65','-sSfL',u,'-o',str(a)+'.tmp'],check=True)
  verify(p,P(str(a)+'.tmp').read_bytes());P(str(a)+'.tmp').rename(a)
 else:verify(p,a.read_bytes())
 return a
