import ctypes as c, struct, socket
libc=c.CDLL(None,use_errno=True)
s=socket.socket(42,socket.SOCK_DGRAM)
def check(n):
 if n<0:raise OSError(c.get_errno(),'qrtr')
 return n
def addr(node=1,port=0xfffffffe):return struct.pack('<H2xII',42,node,port)
a=c.create_string_buffer(12)
check(libc.bind(s.fileno(),addr(1,0),12))
check(libc.getsockname(s.fileno(),a,c.byref(c.c_int(12))))
_,node,port=struct.unpack('<H2xII',a.raw)
req=struct.pack('<5I',10,0,0,0,0)
check(libc.sendto(s.fileno(),req,len(req),0,addr(node),12))
s.settimeout(3)
for _ in range(90):
 data=s.recv(1024)
 if len(data)!=20:continue
 cmd,service,instance,remote,p=struct.unpack('<5I',data)
 if cmd!=4:continue
 if not service:break
 if (service,instance,remote)==(0x301,1,5) and 0<p<0xfffffffe:
  print(p)
  break
