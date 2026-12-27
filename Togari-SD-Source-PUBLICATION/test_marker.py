"""Run from this copy. Only exercise cp and cmp on local fixtures, never phone scripts."""
import gzip, hashlib, struct, tempfile, subprocess
from pathlib import Path

assert __debug__
new = Path('out')
def entries(folder,mode):
    boot = (folder/mode/'boot.img').read_bytes()
    assert boot[:8] == b'ANDROID!'
    kernel, _, length = struct.unpack_from('<III', boot, 8)
    page = struct.unpack_from('<I',boot,36)[0]
    start = (1+(kernel+page-1)//page)*page
    archive = gzip.decompress(boot[start:start+length])
    offset, items = 0, {}
    while True:
        header = archive[offset:offset+110]
        assert header[:6]==b'070701'
        fields = [int(header[x:x+8],16) for x in range(6,110,8)]
        offset += 110
        name = archive[offset:offset+fields[11]-1].decode()
        if name == 'TRAILER!!!': break
        offset=(offset+fields[11]+3)&~3
        assert name not in items
        items[name]=(fields,archive[offset:offset+fields[6]])
        offset=(offset+fields[6]+3)&~3
    assert items['stage/layout'][1].startswith(('MODE='+mode+'\n').encode())
    assert items['stage/boot'][1] == Path('phone/boot').read_bytes()
    assert ('stage/ext-id' in items)==(mode=='persist')
    return items

def setup(items,expect_success):
    script = items['stage/boot'][1].decode()
    assert script.startswith('#!/bin/sh\nset -eu\n')
    line = 'cp /stage/marker etc/togari-release'
    assert line in script.split('if [ "$fresh" = 1 ]; then\n')[1].split('\nfi\n')[0]
    assert 'cmp /stage/marker "$root/etc/togari-release"' in script
    # Reproduce only the checked command, with the absolute path redirected into a fixture.
    with tempfile.TemporaryDirectory(dir='build') as path:
        tmp = Path(path)
        (tmp/'stage').mkdir()
        (tmp/'etc').mkdir()
        if 'stage/marker' in items:
            (tmp/'stage/marker').write_bytes(items['stage/marker'][1])
        result = subprocess.run(['/bin/sh','-ec','/bin/cp stage/marker etc/togari-release\n:'],cwd=tmp,capture_output=True)
        release = tmp/'etc/togari-release'
        assert (result.returncode==0)==expect_success and release.exists()==expect_success
        if not expect_success:
            assert b'stage/marker' in result.stderr
            return
        if 'stage/ext-id' in items:
            def matches():
                return subprocess.run(['/usr/bin/cmp','-s','stage/marker','etc/togari-release'],cwd=tmp).returncode==0
            assert matches()
            release.write_bytes(b'unrelated')
            assert not matches()
            release.unlink()
            assert not matches()

for mode in ('ram','persist'):
    after=entries(new,mode)
    absent=dict(after)
    del absent['stage/marker']
    setup(absent,False)
    setup(after,True)
    assert 'stage/marker' in after
    fields,marker=after['stage/marker']
    assert fields[1:4]==[0o100600,0,0]
    print('PASS',mode,'fresh copy and absent marker regression')
    if mode=='persist':print('PASS persistent release mismatch and missing-file tests')
    layout=dict(i.split('=',1) for i in after['stage/layout'][1].decode().splitlines())
    n=int(layout['MIB'])*1048576
    digest=hashlib.sha256()
    with (new/mode/'card.img').open('rb') as card:
        card.seek(1048576)
        for i in range(0,n,1048576):
            block=card.read(1048576)
            assert len(block)==1048576
            digest.update(block)
    assert digest.hexdigest()==layout['DIGEST']
    for n in ('init','driver','boot','halt','launch','usb','remote.desktop','lcd','receiver'):
        digest.update(after['init' if n=='init' else 'stage/'+n][1])
    assert marker==b'TOGARI-SD-v1 '+digest.hexdigest().encode()+b'\n'
    print('PASS',mode,'payload digest matches, marker content and root-only permissions correct')
