"""Independent offline inspection of the output bytes. Run without -O."""
import struct as S,sys,pathlib,hashlib as H,gzip,zlib,tarfile,io,re,zipfile,subprocess as sp,os
from pathlib import Path as P
from preflight import root
from privacy import screen
assert __debug__
mode=sys.argv[1]; assert mode in ['ram','persist']
folder=P('out')/mode
M=1048576
def sha(d):return H.sha256(d).hexdigest()
def align(n,a):return (n+a-1)//a*a
def clean(data,name):
    lower=data.lower()
    screen(data,name)
    for pattern in [b'-----begin openssh private key-----',b'-----begin rsa private key-----',b'-----begin private key-----',b'ghp_',b'authorized_keys\n']:
        if pattern in lower:raise ValueError('sensitive marker in '+name+' index '+str(len(pattern)))
    assert not re.search(rb'\bTOGARI[0-9A-F]{10}\b',data),name
def accounts(files):
    shadow=files['etc/shadow'].splitlines()
    assert all(l.split(b':')[1] in (b'*',b'!',b'!!') for l in shadow)
    users=[l.split(b':') for l in files['etc/passwd'].splitlines()]
    assert [u[0] for u in users if int(u[2])==0]==[b'root']
    assert not any(1000<=int(u[2])<60000 or u[0]==b'owner' for u in users)
    assert not any(s.startswith(('home/','root/','etc/ssh/','etc/wpa_supplicant/','var/lib/bluetooth/','var/lib/dbus/')) or s in ['etc/machine-id','etc/hostid'] for s in files)
def cpior(d):
    files={};modes={};i=0
    while True:
        assert d[i:i+6]==b'070701'
        F=[int(d[i+6+8*j:i+14+8*j],16) for j in range(13)]
        i+=110;n=d[i:i+F[11]-1].decode();i=align(i+F[11],4)
        assert n not in files and not n.startswith('/') and '..' not in n.split('/')
        if n=='TRAILER!!!':break
        files[n]=d[i:i+F[6]];modes[n]=F[1];i=align(i+F[6],4)
    assert not any(d[i:])
    return files,modes
img=(folder/'boot.img').read_bytes()
assert img[:8]==b'ANDROID!' and len(img)<20*M
ks,ka,rs,ra,ss,sa,da,pg,ds,pad=S.unpack_from('<10I',img,8)
assert (ka,ra,ss,sa,da,pg,pad)==(32768,32*M,0,15*M,30*M,2048,0) and ds<ra-da
i=pg+align(ks,pg);j=i+align(rs,pg)
k=img[pg:pg+ks];r=img[i:i+rs];table=img[j:]
assert ds==len(table) and table[:4]==b'QCDT' and S.unpack_from('<II',table,4)==(2,3)
assert img[576:596]==H.sha1(b''.join(x+len(x).to_bytes(4,'little') for x in (k,r,b'',table))).digest()
for idx,rev in enumerate((0,131072,131074)):
    assert S.unpack_from('<6I',table,12+24*idx)==(126,8,0,rev,pg,len(table)-pg)
dt=table[pg:pg+S.unpack_from('>I',table,pg+4)[0]]
assert sha(dt)=='804f74ae85681ba659701ecfaf5fb6437e0eaa6e91b271a9e338ba9d04fa0545'
assert k.endswith(dt) and sha(k[:-len(dt)])=='641099be285f5afdea810a2c416d66d78953f5ed8df3b0d8fe0d50cf358d8b4e'
assert not any(x in dt for x in (b'local-mac-address\0',b'serial-number\0',b'bluetooth-address\0'))
clean(img,'boot')
kernel=zlib.decompress(k[k.index(b'\x1f\x8b\x08'):],31)
clean(kernel,'kernel')
assert b'Linux version 6.13.2-togari3 ' in kernel and ka+len(kernel)<da
assert re.search(rb'Linux version [^\0]+?\((?:root|build|builder)@(?:localhost|alpine|togari|\(none\))\)',kernel)
data=gzip.decompress(r);clean(data,'initramfs');files,modes=cpior(data);accounts(files)
for p in ['driver','boot','init','halt','usb','launch','remote.desktop']:
    n='stage/'+p if p!='init' else p
    assert files[n]==P('phone',p).read_bytes()
    if p!='remote.desktop':
        assert modes[n]&0o111
        sp.run(['sh','-n'],input=files[n],check=True)
assert b'getty' not in files['etc/inittab'] and b'::once:/stage/driver' in files['etc/inittab']
for n in ('lcd','receiver'):
    b=files['stage/'+n]
    assert b==P('build',n).read_bytes() and b[:5]==b'\x7fELF\x01' and b[18:20]==b'(\x00'
    if n=='receiver':
        assert b'/lib/ld-musl-armhf.so.1\0' in b and b'MOCK_FD' not in b
        assert all(x in b for x in (b'libgtk-3.so.0',b'libglib-2.0.so.0',b'libX11.so.6',b'libXtst.so.6'))
        assert b'Allow once' in b and b'/dev/ttyGS0' in b
for s in (b'adduser -D -u 1000',b'passwd -l',b'/home/owner',b'etc/shadow',b'--no-network'):
    assert s in files['stage/boot']
assert b'--allow-untrusted' not in files['stage/boot']
print('PASS boot header, three QCDT records, kernel, initramfs, ARM ABI, locked base and provisioning policy')
layout=dict(l.split('=') for l in files['stage/layout'].decode().splitlines())
assert layout['MODE']==mode and 0<int(layout['MIB'])<=128
card=folder/'card.img'
assert card.stat().st_size==(129 if mode=='ram' else 1153)*M
with card.open('rb') as f:
    mbr=f.read(512);assert mbr==files['stage/mbr'] and mbr[-2:]==b'\x55\xaa' and not any(mbr[:446])
    assert S.unpack_from('<B3xII',mbr,450)==(218,2048,262144)
    assert not any(f.read(M-512))
    payload=f.read(int(layout['MIB'])*M)
    assert sha(payload)==layout['DIGEST'] and not any(f.read(129*M-f.tell()))
    if mode=='ram':assert 'stage/marker' in files and not any(mbr[462:510]) and 'stage/ext-id' not in files
    else:
        assert S.unpack_from('<B3xII',mbr,466)==(131,264192,2097152)
        assert not any(mbr[478:510])
        with P('build/extracted.ext4').open('wb') as dst:
            for i in range(1024):
                b=f.read(M);assert len(b)==M
                if b.count(0)==M:dst.seek(M,1)
                else:dst.write(b)
            dst.truncate(1024*M)
        ext=P('build/extracted.ext4')
        with ext.open('rb') as ef:
            ef.seek(1128);assert ef.read(32)==files['stage/ext-id']
        e=P('build/e2fsprogs-1.47.4')
        sp.run([e/'e2fsck/e2fsck','-fn',ext],check=True)
        def debug(q):return sp.check_output([e/'debugfs/debugfs','-R',q,ext],stderr=sp.DEVNULL)
        assert debug('cat /.togari')==files['stage/marker']
        assert {l.split('/')[5] for l in debug('ls -p /').decode().splitlines() if l}=={'.','..','lost+found','.togari'}
        print('PASS extracted ext4 UUID, label, marker, root inventory and filesystem check')
t=tarfile.open(fileobj=io.BytesIO(payload))
assert P('out/packages.tsv').read_bytes()==P('locks/packages.tsv').read_bytes()
pinned=dict((row.split('\t')[0],row.split('\t')[-1]) for row in P('out/packages.tsv').read_text().splitlines()[1:])
assert len(pinned)==190 and len(t.getmembers())==191
assert all(x.isfile() and x.uid==x.gid==0 for x in t)
for n,digest in pinned.items():
    b=t.extractfile('packages/'+P(n).name).read()
    assert sha(b)==digest and b==(root()/'desktop'/n).read_bytes()
b=t.extractfile('base.tar.gz').read()
assert sha(b)=='a641f002abf617db94379110ffa798e0ed9903dbcec2bb1caa79df1fc7af8e8c'
ar=tarfile.open(fileobj=io.BytesIO(b));clean(gzip.decompress(b),'base')
base={m.name.removeprefix('./'):ar.extractfile(m).read() for m in ar if m.isfile()}
accounts(base)
assert all(files[n]==d for n,d in base.items() if n!='etc/inittab')
expected={m.name.removeprefix('./') for m in ar}
extra={'stage','dev/console','dev/null','init'}|{'stage/'+x for x in ('receiver','lcd','driver','boot','launch','remote.desktop','usb','halt','layout','mbr')}
extra.add('stage/marker')
if mode=='persist':extra.add('stage/ext-id')
assert set(files)-expected==extra
print('PASS exact SD payload, 190 cache files, unconfigured base accounts, initramfs additions allowlist')
if not (P('out')/'Togari Remote SD.app').exists():
    assert os.environ['TOGARI_PROFILE']=='sd'
    print('SD-only profile. Mac bundle omitted.')
    sys.exit(0)
app=P('out/Togari Remote SD.app')
sp.run(['codesign','--verify','--strict',app],check=True)
zipf=zipfile.ZipFile('out/Remote-macOS-arm64.zip')
assert zipf.testzip() is None
items={x.filename for x in zipf.infolist() if not x.is_dir()}
assert items=={str(f.relative_to('out')) for f in app.rglob('*') if f.is_file()}
assert {x.split('/Contents/')[1] for x in items}=={'_CodeSignature/CodeResources','Info.plist','Resources/bridge.py','Resources/Remote.icns','MacOS/TogariRemote'}
for name in items:
    content=zipf.read(name);assert content==P('out',name).read_bytes()
    clean(content,name)
assert (app/'Contents/Resources/bridge.py').read_bytes()==P('src/bridge.py').read_bytes()
print('PASS signed app, exact zip inventory, private marker scan, no legacy pairing resources')
