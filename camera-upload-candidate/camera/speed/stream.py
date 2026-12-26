"""ARMv7 Linux V4L2 capture, one packed Bayer plane. Process newest buffer only."""
import ctypes as C
import os,fcntl,struct,mmap,time,select,errno
def ioctl(fd,n,data,mode=3):
 return fcntl.ioctl(fd,(mode<<30)|(len(data)<<16)|(86<<8)|n,data,True)
def off(fd):
 try:ioctl(fd,19,bytearray(struct.pack('I',9)),1)
 except OSError as e:
  if e.errno!=errno.EINVAL:raise
class Stream:
 def __init__(self,fd,size):
  if C.sizeof(C.c_void_p)!=4:raise RuntimeError('ARMv7 buffers required')
  self.fd=fd
  self.buffers=[]
  self.size=size
  self.skip=3
  self.dropped=0
  req=bytearray(struct.pack('5I',4,9,1,0,0))
  ioctl(fd,8,req)
  n=struct.unpack_from('I',req)[0]
  if not 3<=n<=6:raise RuntimeError('camera buffer count')
  self.plane=(C.c_uint*15)()
  self.buf=bytearray(68)
  for i in range(n):
   self.op(9,i)
   if self.plane[1]<size or self.plane[1]>size+65536:raise RuntimeError('camera plane size')
   self.buffers.append(mmap.mmap(fd,self.plane[1],mmap.MAP_SHARED,mmap.PROT_READ|mmap.PROT_WRITE,offset=self.plane[2]))
   self.op(15,i)
  ioctl(fd,18,bytearray(struct.pack('I',9)),1)
 def op(self,cmd,index=0):
  self.plane[0]=0
  self.plane[1]=self.size
  self.plane[2]=0
  self.plane[3]=0
  # 32-bit v4l2_buffer with native kernel timeval (not libc time64).
  struct.pack_into('17I',self.buf,0,index,9,*([0]*10),1,C.addressof(self.plane),1,0,0)
  ioctl(self.fd,cmd,self.buf)
  return struct.unpack_from('I',self.buf)[0]
 def next(self):
  idx=None
  for _ in range(len(self.buffers)-1):
   try:i=self.op(17)
   except BlockingIOError:break
   if self.plane[0]!=self.size or self.plane[3]!=0 or self.buf[12]&64 or self.skip:
    self.op(15,i)
    if self.skip:self.skip-=1
    continue
   if idx is not None:
    self.op(15,idx)
    self.dropped+=1
   idx=i
  return idx
 def close(self):
  off(self.fd)
  for buf in self.buffers:buf.close()
  self.buffers.clear()
if __name__=='__main__':
 import subprocess as sp
 from pathlib import Path
 assert Path('/sys/module/tgcam/parameters/preview').read_text().strip()=='N'
 sp.run(['sh','route','rear'],check=True)
 sp.run(['v4l2-ctl','-d','/dev/video0','--set-fmt-video=width=1640,height=1232,pixelformat=pBAA'],check=True)
 fd=os.open('/dev/video0',os.O_RDWR|os.O_NONBLOCK)
 try:
  s=Stream(fd,2056*1232)
  print('Mapped',len(s.buffers),'buffers',flush=True)
  t0=time.monotonic();n=0
  while n<45 and time.monotonic()-t0<5:
   if not select.select([fd],[],[],1)[0]:break
   idx=s.next()
   if idx is None:continue
   n+=1
   if n==1:t=time.monotonic()
   s.op(15,idx)
  print('Capture',n,'frames',s.dropped,'skipped', round((n-1)/(time.monotonic()-t),1) if n else 0,'fps')
  s.close()
 finally:os.close(fd)
