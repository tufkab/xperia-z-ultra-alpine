"""Read only the locked desktop inputs. Checks signed APK controls before using data."""
from pathlib import Path as P
import hashlib as H,io,tarfile,subprocess as sp,zlib,base64,re,os,csv
from preflight import pin,regular,root
if not __debug__:raise SystemExit('Assertions required')
W=root()
B=P('build')
base=W/'alpine-minirootfs-3.22.8-armv7.tar.gz'
z=W/'kernel/zImage'
dt=B/'board/slow.dtb'
def sha(d):return H.sha256(d).hexdigest()
def parts(d):
    dec=zlib.decompressobj(31);body=dec.decompress(d)
    assert dec.eof
    return body,dec.unused_data
def tar(d):return tarfile.open(fileobj=io.BytesIO(d+bytes(1024)),mode='r:')
def signed(data,keys):
    blob,body=parts(data)
    sig=tar(blob);members=[m for m in sig if m.isfile()]
    assert len(members)==1
    f=members[0]
    assert re.fullmatch(r'\.SIGN\.RSA\.alpine-devel@lists\.alpinelinux\.org-[0-9a-f]+\.rsa\.pub',f.name)
    (B/'key.pub').write_bytes(keys.extractfile('./etc/apk/keys/'+f.name[10:]).read())
    (B/'signature').write_bytes(sig.extractfile(f).read())
    control,rest=parts(body)
    signedbody=body[:len(body)-len(rest)]
    sp.run(['openssl','dgst','-sha1','-verify',B/'key.pub','-signature',B/'signature'],check=True,input=signedbody,stdout=sp.DEVNULL)
    return tar(control),rest,signedbody
def collect():
    assert sha(base.read_bytes())=='a641f002abf617db94379110ffa798e0ed9903dbcec2bb1caa79df1fc7af8e8c'
    assert sha(z.read_bytes())=='641099be285f5afdea810a2c416d66d78953f5ed8df3b0d8fe0d50cf358d8b4e'
    assert sha(dt.read_bytes())=='804f74ae85681ba659701ecfaf5fb6437e0eaa6e91b271a9e338ba9d04fa0545'
    keys=tarfile.open(base)
    baseidx=keys.extractfile('./lib/apk/db/installed').read().decode()
    def index(text):
        for entry in text.split('\n\n'):
            d=dict(s.split(':',1) for s in entry.splitlines() if ':' in s)
            if 'P' in d:yield d
    rows=[r.split('\t') for r in P('locks/BASE.tsv').read_text().splitlines()[1:]]
    assert sorted([[d[k] for k in ('P','V','A','L','o','c')] for d in index(baseidx)])==sorted(rows)
    pins={n:s for s,n in (line.split('  ') for line in P('locks/input-pins.sha256').read_text().splitlines())}
    idx={};indexed=set()
    for repo in ('main','community'):
        name='desktop/'+repo+'/APKINDEX.tar.gz'
        if os.environ.get('TOGARI_INDEX')=='direct' and not (W/name).exists():
            print('DISCLOSED direct signature mode: missing historic index',repo,'— no index signature check for this repo')
            continue
        ar,rest,_=signed(pin(W,name,pins[name]).read_bytes(),keys)
        assert not rest
        indexed.add(repo)
        for d in index(ar.extractfile('APKINDEX').read().decode()):
            idx[repo+'/'+d['P']+'-'+d['V']+'.apk']=d
    files=P('src/packages.list').read_text().splitlines()
    locks=[x.split('\t') for x in P('locks/APORTS.tsv').read_text().splitlines()[1:]]
    assert len(set(files))==len(files)==190 and [l[0] for l in locks]==files
    libs={'libX11.so.6','libXtst.so.6','libglib-2.0.so.0','libgtk-3.so.0'}
    needed={'usr/bin/Xvnc','usr/bin/xfce4-session','usr/bin/xdpyinfo','usr/bin/xauth','usr/bin/dbus-run-session','usr/bin/xfce4-panel','usr/bin/xfdesktop'}
    # Static provider coverage, not a simulation of apk transaction semantics.
    providers=set()
    requirements=set()
    for d in index(baseidx):
        providers.update([d['P'],d['P']+'='+d['V'],*d.get('p','').split()])
    manifest=[]
    noarch=set(P('locks/noarch.list').read_text().splitlines())
    assert len(noarch)==19 and noarch.issubset(files)
    for name,arch,lic,hashcode,origin,commit in locks:
        assert arch in ['armv7','noarch']
        b=pin(W,'desktop/'+name,hashcode).read_bytes()
        meta,data,ctl=signed(b,keys)
        cfg=meta.extractfile('.PKGINFO').read().decode()
        values=dict(line.split(' = ',1) for line in cfg.splitlines() if ' = ' in line)
        pkg=values['pkgname']
        providers.add(pkg+'='+values['pkgver'])
        providers.update(line[11:] for line in cfg.splitlines() if line.startswith('provides = '))
        requirements.update(line[9:] for line in cfg.splitlines() if line.startswith('depend = '))
        assert pkg+'-'+values['pkgver']+'.apk'==P(name).name
        assert [values[k] for k in ('arch','license','origin','commit','datahash')]==['noarch' if name in noarch else arch,lic,origin,commit,sha(data)],name
        if name.split('/')[0] in indexed:
            info=idx[name]
            assert len(b)==int(info['S']) and [info[k] for k in ('A','L','o','c')]==[arch,lic,origin,commit]
            assert 'Q1'+base64.b64encode(H.sha1(ctl).digest()).decode()==info['C']
        manifest.append('\t'.join([name,arch,lic,sha(b)]))
        if pkg in ['libx11','libxtst','gtk+3.0','glib','tigervnc','xfce4-session','xfce4-panel','xfdesktop','dbus','xdpyinfo','xauth','dbus-x11']:
            raw,end=parts(data);assert not end
            ar=tar(raw)
            for m in ar:
                needed.discard(m.name)
                for so in tuple(libs):
                    if m.isfile() and m.name.startswith('usr/lib/'+so+'.'):
                        (B/so).write_bytes(ar.extractfile(m).read());libs.remove(so)
    assert not libs and not needed
    providers.update({p.split('=',1)[0] for p in providers})
    assert not (requirements-providers), sorted(requirements-providers)
    print('PASS static desktop dependency name and equality coverage. No apk transaction executed.')
    out='APK\tarchitecture\tlicense metadata\tSHA256\n'+'\n'.join(manifest)+'\n'
    assert out.encode()==P('locks/packages.tsv').read_bytes()
    P('out/packages.tsv').write_text(out)
    print('PASS 16 base records, 190 APK signatures, control metadata, data hashes and exact lock. Signed indexes:',sorted(indexed))
if __name__=='__main__':collect()
