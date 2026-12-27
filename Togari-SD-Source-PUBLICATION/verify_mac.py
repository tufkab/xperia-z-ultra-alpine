from pathlib import Path as P
import re,zipfile,subprocess as sp
from privacy import screen
assert __debug__
def clean(data,name):
    lower=data.lower()
    screen(data,name)
    for pattern in [b'-----begin openssh private key-----',b'-----begin rsa private key-----',b'-----begin private key-----',b'ghp_',b'authorized_keys\n']:
        if pattern in lower:raise ValueError('sensitive marker in '+name+' index '+str(len(pattern)))
    assert not re.search(rb'\bTOGARI[0-9A-F]{10}\b',data),name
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
# Also screen encoded forms in the Mac-only build.
for name in items:
    value=zipf.read(name).lower()
    for token in (b'/users/',b'paired.py',b'pair.key',b'work/console',b'work/private',b'@serial@'):
        assert token not in value and token.decode().encode('utf-16le') not in value
