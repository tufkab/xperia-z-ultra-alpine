"""Print the offline input plan, never download or install. Run in the source directory."""
from pathlib import Path as P
from urllib.parse import quote
import sys
if not __debug__:sys.exit('Remove -O')
def read(file):return (P('locks')/file).read_text().splitlines()
def emit(name,pin,where):print(name,pin,where,sep='\t')
print('cache_path','sha256_or_check','candidate_location_or_action',sep='\t')
alpine='https://dl-cdn.alpinelinux.org/alpine/v3.22/'
meta={name:sha for sha,name in (s.split('  ') for s in read('input-pins.sha256'))}
base='alpine-minirootfs-3.22.8-armv7.tar.gz'
emit(base,meta[base],alpine+'releases/armv7/'+base)
for repo in ('main','community'):
    key='desktop/'+repo+'/APKINDEX.tar.gz'
    emit(key,meta[key],alpine+repo+'/armv7/APKINDEX.tar.gz')
for entry in read('packages.tsv')[1:]:
    n,arch,license,sha=entry.split('\t')
    repo,file=n.split('/')
    emit('desktop/'+n,sha,alpine+repo+'/armv7/'+quote(file))
emit('kernel/linux.tar.gz',meta['kernel/linux.tar.gz'],'https://codeload.github.com/msm8974-mainline/linux/tar.gz/refs/tags/v6.13.2-msm8974')
emit('kernel/zImage',meta['kernel/zImage'],'Generated privately by kernel/build.py linux with owner input')
emit('e2.tar.gz',meta['e2.tar.gz'],'https://downloads.sourceforge.net/project/e2fsprogs/e2fsprogs/v1.47.4/e2fsprogs-1.47.4.tar.gz')
emit('cross/', 'normalized-payload:'+read('zig-payload.sha256')[0], 'https://pypi.org/project/ziglang/0.13.0/#files ziglang-0.13.0-py3-none-macosx_12_0_arm64.whl')
for line in read('review.sha256'):
    sha,file=line.split('  ')
    origin='https://gitlab.alpinelinux.org/alpine/aports/-/raw/1ea7ebc87c2ec9ee143e9fa0690bfbdc6690af16/main/gnutls/'
    if file.endswith('.tar.xz'):origin='https://www.gnupg.org/ftp/gcrypt/gnutls/v3.8/'
    emit('review/'+file,sha,origin+file)
if '--kernel-tools' in sys.argv:
    for line in read('kernel-tools.tsv')[1:]:
        name,arch,sha,origin,commit=line.split('\t')
        emit('historical-linux-tools/'+name,sha,alpine+'main/aarch64/'+quote(name))
