"""Inspect the credential-sensitive namespaces of packaged Alpine files, without extracting or running APK scripts."""
import sys,re,os,tarfile,hashlib,zlib,io,zipfile
from pathlib import Path as P
from inputs import parts,tar,sha,W
from preflight import pin
from privacy import screen
assert __debug__
flags=[]
vendor={}
locks={'packages/'+P(n).name:(n,h) for n,a,l,h in
       (row.split('\t') for row in P('locks/packages.tsv').read_text().splitlines()[1:])}
assert len(locks)==190
mine=P.home().name.lower().encode()
def personal(raw,tag,from_vendor=False):
    hits=screen(raw,tag,vendor=from_vendor)
    if hits:vendor[tag]=hits
    if b'-----BEGIN ' in raw and b'PRIVATE KEY-----' in raw:
        if re.search(rb'-----BEGIN [A-Z ]*PRIVATE KEY-----[\r\n]*[a-zA-Z0-9+/=\r\n]{48,}',raw):
            print('FLAG bundled PEM-like material',tag)
            flags.append(tag)
    assert not re.search(rb'\bTOGARI[0-9A-F]{10}\b',raw),tag
for item in P('out/Togari Remote SD.app').rglob('*'):
    if item.is_file():
        raw=item.read_bytes()
        personal(raw,item.name)
        for b in (mine,b'/users/',b'paired.py',b'pair.key',b'work/console',b'work/private',b'@serial@'):
            assert b not in raw.lower() and b.decode().encode('utf-16le') not in raw.lower()
count=0;control=0;paths=0
with open('out/persist/card.img','rb') as f:
    f.seek(1048576)
    t=tarfile.open(fileobj=io.BytesIO(f.read(128*1048576)))
    for p in t:
        if not p.name.endswith('.apk'):continue
        count+=1
        name,locked=locks.pop(p.name)
        archive=t.extractfile(p).read()
        assert archive==pin(W,'desktop/'+name,locked).read_bytes()
        _,raw=parts(archive)
        ctl,data=parts(raw)
        personal(ctl,p.name)
        for c in tar(ctl):
            if c.name not in ('.PKGINFO','.INSTALL'):
                control+=1
        data,end=parts(data);assert not end

        tar_data=tar(data)
        for entry in tar_data:
            if entry.isfile():personal(tar_data.extractfile(entry).read(),p.name+'/'+entry.name,True)
            paths+=1
            path=entry.name.removeprefix('./')
            assert not path.startswith('/') and '..' not in path.split('/')
            assert not re.search(r'^(?:home/|root/|etc/(?:shadow$|passwd$|machine-id|ssh/ssh_host|NetworkManager/system-connections/|wpa_supplicant/)|var/lib/(?:bluetooth/|dbus/machine-id))|/(?:\.ssh|\.gnupg|\.mozilla|authorized_keys|\.netrc|\.ash_history)(?:$|/)',path),p.name
assert flags==['packages/gnutls-3.8.14-r0.apk/usr/lib/libgnutls.so.30.43.0'], 'PEM inventory changed, review required'
assert not locks
print('Third-party path patterns in exact locked vendor data only:',len(vendor),'members,',sum(vendor.values()),'occurrences')
assert len(vendor)==34 and sum(vendor.values())==387
print('REVIEW OPEN',count,'APK data archives,',paths,'members,',control,'extra control members. No project path hits or account file replacements. Review third-party metadata and PEM findings.')
