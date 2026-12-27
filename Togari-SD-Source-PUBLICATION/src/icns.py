import sys,struct,pathlib as pl
def chunk(tag,b):
    return tag.encode()+struct.pack('>I',len(b)+8)+b
items=[]
for n,tag,retina in [(16,'icp4','ic11'),(32,'icp5','ic12'),(128,'ic07','ic13'),(256,'ic08','ic14'),(512,'ic09','ic10')]:
    for scale,kind in [(1,tag),(2,retina)]:
        data=pl.Path('Remote.iconset/icon_%dx%d%s.png'%(n,n,'@2x' if scale==2 else '')).read_bytes()
        assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',data,16)==(n*scale,)*2
        items.append(chunk(kind,data))
pl.Path(sys.argv[1]).write_bytes(chunk('icns',b''.join(items)))
