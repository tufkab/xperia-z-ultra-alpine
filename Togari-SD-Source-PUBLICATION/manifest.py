"""Exact-tree check. Start in a clean source directory. No dependencies or network."""
from pathlib import Path as P
import hashlib,re,sys
if not __debug__:sys.exit('Assertions must be enabled')
root=P(__file__).resolve().parent
mf=root/'MANIFEST.sha256'
if mf.is_symlink():sys.exit('Manifest must be a regular file')
expected={}
for line in mf.read_text().splitlines():
    digest,n=line.split('  ')
    if not re.fullmatch('[0-9a-f]{64}',digest) or n in expected:sys.exit('Bad manifest')
    expected[n]=digest
actual={}
for f in root.rglob('*'):
    p=f.relative_to(root)
    if p.parts[0]=='.git':continue
    if f.is_symlink():sys.exit('Unexpected symlink')
    if f.is_dir() or f==mf:continue
    if not f.is_file():sys.exit('Unexpected non-file')
    actual[p.as_posix()]=hashlib.sha256(f.read_bytes()).hexdigest()
if actual!=expected:
    sys.exit('Unexpected, missing or changed source files. Use a clean verified copy.')
print('PASS clean tree and SHA-256 of',len(actual),'manifest entries. Authenticate manifest separately.')
