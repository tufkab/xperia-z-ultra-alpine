"""Report standardized labels and counts only. Never emit or save the bytes."""
from inputs import *
import hashlib,resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
assert __debug__
pkg='gnutls-3.8.14-r0.apk'
def check():
    with open('out/persist/card.img','rb') as f:
        f.seek(1048576)
        card=tarfile.open(fileobj=io.BytesIO(f.read(128*1048576)))
    b=card.extractfile('packages/'+pkg).read()
    assert b==(W/'desktop/main'/pkg).read_bytes()
    sig,body=parts(b)
    st=tar(sig);m=next(x for x in st if x.isfile())
    assert re.fullmatch(r'\.SIGN\.RSA\.alpine-devel@lists\.alpinelinux\.org-[0-9a-f]+\.rsa\.pub',m.name)
    key=tarfile.open(base).extractfile('./etc/apk/keys/'+m.name[10:]).read()
    (B/'apk-key.pub').write_bytes(key)
    (B/'apk-signature').write_bytes(st.extractfile(m).read())
    ctl,data=parts(body)
    sp.run(['openssl','dgst','-sha1','-verify',B/'apk-key.pub','-signature',B/'apk-signature'],input=body[:-len(data)],check=True)
    assert 'datahash = '+sha(data)+'\n' in tar(ctl).extractfile('.PKGINFO').read().decode()
    payload=tar(parts(data)[0])
    lib=payload.extractfile('usr/lib/libgnutls.so.30.43.0').read()
    # Match complete static literals as public data only. Never emit key contents.
    archive=W/'review/gnutls-3.8.14.tar.xz'
    recipe=(W/'review/APKBUILD').read_text()
    pairs=re.findall(r'^([a-f0-9]{128})  ([A-Za-z0-9._-]+)$',recipe,re.M)
    assert len(pairs)==6 and pairs[0][1]==archive.name
    for expected,n in pairs:
        assert hashlib.sha512((W/'review'/n).read_bytes()).hexdigest()==expected
    with tarfile.open(archive,'r:xz') as t:
        src=t.extractfile('gnutls-3.8.14/lib/crypto-selftests-pk.c').read()
    pem=re.compile(rb'-----BEGIN ([A-Z0-9 ]*PRIVATE KEY)-----([a-zA-Z0-9+/=\r\n]+?)-----END \1-----')
    matches=list(pem.finditer(lib))
    for bound in (b'BEGIN',b'END'):
        assert len(re.findall(b'-----'+bound+rb' [A-Z0-9 ]*PRIVATE KEY-----',lib))==12
    unique={m.group() for m in matches}
    assert len(matches)==len(unique)==12
    assert sum(m[2].startswith(b'\n') for m in matches)==8
    for item in re.finditer(rb'static const char (\w+_privkey)\[\]\s*=([^;]+);',src):
        text=item[2]
        assert not re.sub(rb'\s+|"[^"]*"',b'',text)
        data=b''.join(re.findall(rb'"([^"]*)"',text)).replace(b'\\n',b'\n')
        assert b'\\' not in data and lib.count(data+b'\0')==1
        envelope=data.rstrip(b'\r\n')
        assert envelope in unique
        unique.remove(envelope)
    assert not unique
    print('PASS 12/12 public test constants, including four compact EC forms. Release hold remains.')
if __name__=='__main__':check()
