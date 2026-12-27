"""Only writes regular images in out/ and build/. No device arguments."""
import struct as S,gzip,os,shutil,sys,uuid
from inputs import *
assert __debug__ and sys.argv[1:] in (['ram'],['persist'])
mode=sys.argv[1]
OUT=P('out')/mode;OUT.mkdir(exist_ok=True)
E=B/'e2fsprogs-1.47.4'
os.environ['MKE2FS_CONFIG']=str((E/'misc/mke2fs.conf').resolve())
def pad(b,n=2048):return b+bytes(-len(b)%n)
M=1<<20
def pkg(name):
    assert re.fullmatch(r'(main|community)/[a-zA-Z0-9._+~-]+\.apk',name)
    return W/'desktop'/name
def payload():
    check={l.split('\t')[0]:l.split('\t')[-1] for l in P('out/packages.tsv').read_text().splitlines()[1:]}
    assert len(check)==190
    stream=io.BytesIO()
    with tarfile.open(fileobj=stream,mode='w',format=tarfile.USTAR_FORMAT) as t:
        def add(name,b):
            h=tarfile.TarInfo(name);h.size=len(b);h.mode=0o644;t.addfile(h,io.BytesIO(b))
        add('base.tar.gz',base.read_bytes())
        for name in P('src/packages.list').read_text().splitlines():
            f=pkg(name);b=f.read_bytes();assert sha(b)==check[name]
            add('packages/'+f.name,b)
    return pad(stream.getvalue(),M)
def mbr():
    def entry(kind,at,count):return S.pack('<B3sB3sII',0,b'\xfe\xff\xff',kind,b'\xfe\xff\xff',at,count)
    table=entry(0xda,2048,262144)
    if mode=='persist':table+=entry(0x83,264192,2097152)
    return bytes(446)+table.ljust(64,b'\0')+b'\x55\xaa'
def ext4():
    path=B/'store.ext4'
    assert not path.is_symlink() and not path.exists()
    with path.open('wb') as f:f.truncate(1024*M)
    sp.run([E/'misc/mke2fs','-q','-t','ext4','-F','-m','1','-b','4096','-U',str(uid),'-L','TOGARI-SD','-E','lazy_itable_init=0,lazy_journal_init=0,root_owner=0:0,nodiscard',path],check=True)
    (B/'marker').write_bytes(marker)
    sp.run([E/'debugfs/debugfs','-w','-R','write build/marker /.togari',path],check=True)
    assert sp.check_output([E/'debugfs/debugfs','-R','cat /.togari',path])==marker
    sp.run([E/'e2fsck/e2fsck','-fn',path],check=True)
    with path.open('rb') as f:
        f.seek(1128);assert f.read(32)==extid
    return path
def ramdisk():
    a=bytearray();seen=set()
    def add(n,m,v=b'',major=0,minor=0,uid=0,gid=0):
        assert n not in seen and '..' not in n.split('/') and not n.startswith('/')
        seen.add(n);name=n.encode()+b'\0'
        fields=(len(seen),m,uid,gid,1,0,len(v),0,0,major,minor,len(name),0)
        a.extend(pad(b'070701'+b''.join(('%08x'%i).encode() for i in fields)+name,4)+pad(v,4))
    ar=tarfile.open(base)
    for h in ar:
        n=h.name.removeprefix('./').rstrip('/')
        if n in ('','.','etc/inittab'):continue
        if h.isdir():add(n,0o040000|h.mode,uid=h.uid,gid=h.gid)
        elif h.issym():add(n,0o120777,h.linkname.encode())
        else:
            assert h.isfile()
            add(n,0o100000|h.mode,ar.extractfile(h).read(),uid=h.uid,gid=h.gid)
    add('dev/console',0o020600,b'',5,1)
    add('dev/null',0o020666,b'',1,3)
    add('etc/inittab',0o100600,b'::once:/stage/driver\n::shutdown:/stage/halt\n')
    add('stage',0o40700)
    for n in ['init','driver','boot','halt','launch','usb','remote.desktop']:
        b=P('phone',n).read_bytes()
        if n!='remote.desktop':sp.run(['/bin/sh','-n'],check=True,input=b)
        add(n if n=='init' else 'stage/'+n,0o100644 if n.endswith('desktop') else 0o100755,b)
    for n in ('receiver','lcd'):add('stage/'+n,0o100755,(B/n).read_bytes())
    add('stage/layout',0o100600,('MODE=%s\nMIB=%d\nDIGEST=%s\n'%(mode,len(data)//M,sha(data))).encode())
    add('stage/mbr',0o100600,mbr())
    if mode=='persist':
        add('stage/ext-id',0o100600,extid)
    add('stage/marker',0o100600,marker)
    add('TRAILER!!!',0)
    return gzip.compress(pad(bytes(a),512),mtime=0)
def boot():
    k=z.read_bytes();d=dt.read_bytes()
    assert S.unpack_from('<I',k,36)[0]==0x16f2818 and S.unpack_from('<I',k,44)[0]==len(k)
    assert S.unpack_from('>II',d)==(0xd00dfeed,len(d))
    assert all(s+b'\0' in d for s in (b'Sony Xperia Z Ultra',b'sony,xperia-togari',b'sony,togari-novatek',b'maxim,max1187x_tsc'))
    table=pad(S.pack('<4sII',b'QCDT',2,3)+b''.join(S.pack('<6I',126,8,0,rev,2048,len(pad(d))) for rev in (0,131072,131074)))+pad(d)
    kernel=k+d;rd=ramdisk()
    h=bytearray(2048)
    S.pack_into('<8s10I',h,0,b'ANDROID!',len(kernel),0x8000,len(rd),0x2000000,0,0xf00000,0x1e00000,2048,len(table),0)
    cmd=b'console=ttyMSM0,115200,n8 msm.vram=192m msm.allow_vram_carveout=1 rdinit=/init panic=15'
    h[64:64+len(cmd)]=cmd
    h[576:596]=H.sha1(b''.join(x+S.pack('<I',len(x)) for x in (kernel,rd,b'',table))).digest()
    result=bytes(h)+pad(kernel)+pad(rd)+table
    assert len(result)<20*M and len(table)<2*M
    return result
collect()
data=payload();assert len(data)<=128*M
ident=sha(data+b''.join(P('phone',x).read_bytes() for x in ['init','driver','boot','halt','launch','usb','remote.desktop'])+(B/'lcd').read_bytes()+(B/'receiver').read_bytes())
uid=uuid.uuid5(uuid.NAMESPACE_URL,'togari-sd-v1/'+ident)
extid=uid.bytes+b'TOGARI-SD'.ljust(16,b'\0')
marker=('TOGARI-SD-v1 '+ident+'\n').encode()
image=boot()
assert not any(f.is_symlink() for f in (OUT, OUT/'card.img',OUT/'boot.img'))
with (OUT/'card.img').open('wb') as f:
    f.write(mbr());f.seek(M);f.write(data);f.truncate(129*M)
    if mode=='persist':
        f.seek(129*M)
        with ext4().open('rb') as src:
            for chunk in iter(lambda:src.read(M),b''):
                if chunk.count(0)==len(chunk):f.seek(len(chunk),1)
                else:f.write(chunk)
        f.truncate(1153*M)
(OUT/'boot.img').write_bytes(image)
print(mode,'boot',len(image),'payload MiB',len(data)//M,'card MiB',(OUT/'card.img').stat().st_size//M)
