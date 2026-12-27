"""Offline C6806 kernel and board recipe. Never writes a device."""
import argparse,hashlib,os,platform,re,shutil,struct,subprocess as sp,sys,tarfile
from pathlib import Path as P
if not __debug__:sys.exit('Assertions required')
here=P(__file__).resolve().parent
board='qcom-msm8974-sony-xperia-rhine-togari'
dts='arch/arm/boot/dts/qcom'
target='drivers/gpu/drm/panel'
def digest(file):
    h=hashlib.sha256()
    with file.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def check(path,expected):
    if not path.is_file() or path.is_symlink() or digest(path)!=expected:
        sys.exit('Missing or mismatched '+path.name+' — blocked')
def run(*args,**kw):sp.run(args,check=True,**kw)
def panel(owner,out):
    # Accept a single FDT or a QCDT v2 table, never an entire boot image.
    if not owner.is_file() or not 40<=owner.stat().st_size<=16777216:sys.exit('Owner DTB or QCDT required')
    data=owner.read_bytes()
    if data[:4]==b'QCDT':
        version,n=struct.unpack_from('<II',data,4)
        assert version==2 and 0<n<=256 and 12+n*24<=len(data)
        entries=[struct.unpack_from('<6I',data,12+24*i) for i in range(n)]
        matches=[entry for entry in entries if entry[:4]==(126,8,0,0x20002)]
        if len(matches)!=1:sys.exit('Missing or ambiguous C6806 panel entry')
        off,size=matches[0][4:]
        assert off>=12+n*24 and off+size<=len(data)
        data=data[off:off+size]
    assert len(data)>=40 and data[:4]==bytes.fromhex('d00dfeed')
    length=struct.unpack_from('>I',data,4)[0]
    assert 40<=length<=len(data)
    # No device data in a release. Do not print parser failures containing raw fields.
    p=sp.run([sys.executable,'-IB',here/'panel.py','-',out],input=data[:length],stderr=sp.PIPE,timeout=15)
    if p.returncode:sys.exit('Owner panel unsupported or malformed')
    check(out,'c5dcd988d3a23c01a7f427414cff450f405a4bd1113feb83f6f1da9bfd2a7d11')
    print('PASS generated private command table')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['panel','dtb','prepare','linux'])
    parser.add_argument('deps',type=P)
    parser.add_argument('output',type=P)
    parser.add_argument('--owner',type=P)
    a=parser.parse_args()
    os.umask(0o077)
    out=a.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    for record in (here.parent/'locks/kernel.sha256').read_text().splitlines():
        sha,name=record.split('  ');check(here/name,sha)
    if a.action!='dtb':
        if not a.owner:parser.error('--owner is required for panel, prepare and linux')
        panel(a.owner,out/'togari-commands.h')
        if a.action=='panel':return
    full=a.action=='linux'
    if full and platform.system()!='Linux':sys.exit('Full zImage build requires Linux and a case-sensitive filesystem')
    src=out/'linux';src.mkdir()
    if full and (out/'LINUX').exists():sys.exit('Case-sensitive workspace required')
    archive=a.deps.resolve()/'kernel/linux.tar.gz'
    check(archive,'979243be1945ddfa77e432df2832a25e7dd2cf8d5bc83d3e9018113e9de0a27c')
    patchfiles=[here/'0001-6.13.2.patch',here/'0002-SD-additions.patch']
    selection=['scripts/dtc',dts,'include/dt-bindings','include/uapi/linux/input-event-codes.h']
    for p in patchfiles:
        selection.extend(n for n in re.findall(r'^--- a/(\S+)',p.read_text(),re.M) if not n.startswith(dts+'/'))
    # Avoid case-collisions on the default macOS filesystem in the DT-only path.
    run('tar','-xzf',archive,'--strip-components=1',*[] if full else ['linux-6.13.2-msm8974/'+n for n in selection],cwd=src)
    for p in patchfiles:
        run('patch','-f','-F0','-p1',input=p.read_bytes(),cwd=src)
    shutil.copyfile(here/'togari.config',src/'.config')
    if a.owner and a.action!='dtb':shutil.copyfile(out/'togari-commands.h',src/target/'togari-commands.h')
    if full:
        env=dict(os.environ,ARCH='arm',LLVM='1',LC_ALL='C',TZ='UTC',KBUILD_BUILD_VERSION='5',
            KBUILD_BUILD_USER='root',KBUILD_BUILD_HOST='(none)',KBUILD_BUILD_TIMESTAMP='Fri Dec 25 20:17:42 UTC 2026')
        for tool in ['clang','ld.lld','llvm-objcopy']:
            if b'19.1.7' not in sp.check_output([tool,'--version'],env=env):sys.exit(tool+' 19.1.7 required')
        run('make','olddefconfig',cwd=src,env=env,stdin=sp.DEVNULL)
        check(src/'.config',digest(here/'togari.config'))
        run('make','-j6','qcom/'+board+'.dtb','zImage',cwd=src,env=env)
        built=src/'arch/arm/boot/zImage'
        print('Candidate zImage SHA256',digest(built),flush=True)
        check(built,'641099be285f5afdea810a2c416d66d78953f5ed8df3b0d8fe0d50cf358d8b4e')
        shutil.copyfile(built,out/'zImage')
        shutil.copyfile(src/dts/(board+'.dtb'),out/'slow.dtb')
    else:
        dtc=src/'scripts/dtc'
        run('bison','-d','-o','dtc-parser.tab.c','dtc-parser.y',cwd=dtc)
        run('flex','-o','dtc-lexer.lex.c','dtc-lexer.l',cwd=dtc)
        names='dtc flattree fstree data livetree treesource srcpos checks util dtc-lexer.lex dtc-parser.tab'.split()
        run('clang','-O2','-I.','-Ilibfdt','-DNO_YAML',*[n+'.c' for n in names],'-o','dtc',cwd=dtc)
        run('clang','-E','-nostdinc','-Iinclude','-undef','-D__DTS__','-x','assembler-with-cpp',
            dts+'/'+board+'.dts','-o',out/'board.dts',cwd=src)
        run(dtc/'dtc','-q','-I','dts','-O','dtb','-o',out/'slow.dtb',out/'board.dts',cwd=src)
    check(out/'slow.dtb','804f74ae85681ba659701ecfaf5fb6437e0eaa6e91b271a9e338ba9d04fa0545')
    print('PASS exact DTB',a.action,'(full Linux build)' if full else '(zImage not built)')
if __name__=='__main__':main()
