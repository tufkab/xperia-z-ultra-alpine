"""Check only the explicit offline cache. Does not execute target or package code."""
import base64,csv,hashlib as h,sys,os,re
from pathlib import Path as P
if not __debug__:sys.exit('Use normal Python mode')
def root():
    value=os.environ.get('TOGARI_DEPS')
    if not value or not P(value).is_absolute():sys.exit('Set TOGARI_DEPS to an absolute cache path')
    return P(value).resolve(strict=True)
def digest(p):
    s=h.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):s.update(b)
    return s.hexdigest()
def regular(root,n):
    assert '..' not in P(n).parts and not P(n).is_absolute()
    f=root/n
    if not f.is_file() or f.resolve()!=f:raise SystemExit('Missing or linked input: '+str(n))
    return f
def pin(root,n,sha):
    f=regular(root,n)
    if digest(f)!=sha:sys.exit('Digest mismatch: '+str(n))
    return f
def wheel(w):
    # Match only the canonical wheel payload. pip adds machine-local paths to installed RECORD.
    folder=w/'cross'
    record=regular(folder,'ziglang-0.13.0.dist-info/RECORD')
    rows=sorted((n,code,size) for n,code,size in csv.reader(record.open()) if n.startswith('ziglang/') and not n.endswith('.pyc'))
    raw=''.join('\t'.join(row)+'\n' for row in rows).encode()
    assert len(rows)==15374 and h.sha256(raw).hexdigest()==P('locks/zig-payload.sha256').read_text().strip()
    expected={n for n,_,_ in rows}
    found={p.relative_to(folder).as_posix() for p in (folder/'ziglang').rglob('*') if p.is_file() or p.is_symlink()}
    assert expected==found and len(expected)==len(rows)
    for n,code,size in rows:
        f=regular(folder,n)
        assert f.stat().st_size==int(size) and code=='sha256='+base64.urlsafe_b64encode(bytes.fromhex(digest(f))).decode().rstrip('='),n
    if not os.access(folder/'ziglang/zig',os.X_OK):sys.exit('Zig must be executable')
    print('PASS 15,374 Zig files and normalized payload lock')
def verify(w):
    for d in ['build','cache','out']:
        p=P(d)
        if p.is_symlink() or p.exists() and any(p.iterdir()):sys.exit('Use a fresh build directory: '+d)
    pins={n:s for s,n in (line.split('  ') for line in P('locks/input-pins.sha256').read_text().splitlines())}
    for name in ['alpine-minirootfs-3.22.8-armv7.tar.gz','e2.tar.gz','kernel/linux.tar.gz','kernel/zImage']:
        pin(w,name,pins[name])
    for line in P('locks/review.sha256').read_text().splitlines():
        chk,n=line.split('  ');pin(w,'review/'+n,chk)
    rows=P('locks/packages.tsv').read_text().splitlines()[1:]
    assert len(rows)==190 and [r.split('\t')[0] for r in rows]==P('src/packages.list').read_text().splitlines()
    for r in rows:
        n,arch,lic,sha=r.split('\t')
        assert re.fullmatch(r'(main|community)/[a-zA-Z0-9._+~-]+\.apk',n)
        pin(w,'desktop/'+n,sha)
    for name in ['desktop/main/APKINDEX.tar.gz','desktop/community/APKINDEX.tar.gz']:
        if (w/name).exists() or os.environ.get('TOGARI_INDEX')!='direct':pin(w,name,pins[name])
    wheel(w)
    print('PASS input locks, including all 190 target APK SHA-256 values')
if __name__=='__main__':verify(root())
