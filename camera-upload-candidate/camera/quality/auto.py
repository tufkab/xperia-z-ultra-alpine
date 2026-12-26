"""Local raw metering. No frame or pixel statistics written out."""
import ctypes as C
import math
import time
import struct
from pathlib import Path
def clip(lo,x,hi):
 return min(hi,max(lo,x))
class Engine:
 def __init__(self,libpath):
  lib=C.CDLL(str(libpath))
  self.process=lib.render
  self.process.argtypes=[C.c_void_p,C.c_void_p,C.c_char_p]+[C.c_int]*6+[C.c_void_p]
  self.process.restype=None
  self.meter=lib.meter
  self.meter.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_void_p]
  self.meter.restype=None
  # Synthetic RAW10 checks verify reconstruction, channel order and all rotations.
  src=C.create_string_buffer((bytes([40,40,40,40,0,0,0,0])+bytes([40,40,40,40,0,0,0,0]))*2)
  out=C.create_string_buffer(12)
  tmp=C.create_string_buffer(12)
  for rot in range(4):
   self.process(src,out,bytes([120])*1024+bytes([96])*1024+bytes([72])*1024,4,4,8,rot,0,0,tmp)
   assert out.raw==bytes([124,96,67])*4
class Auto:
 def __init__(self,key,mode,engine,channel,bars):
  self.engine,self.channel,self.bars=engine,channel,bars
  self.name,self.w,self.h,self.stride=mode
  self.maxlines=1210 if key==b'F' else 2500
  self.exp=self.maxlines
  self.gain=0
  self.red,self.blue=1.62,1.50
  self.lift=1.1
  self.last=-1
  self.skip=0
  self.hist=(C.c_uint32*272)()
  self.tmp=C.create_string_buffer(self.w*self.h*3//4)
  self.rgb=C.create_string_buffer(self.w*self.h*3//4)
  self.lut=None
  self.settings=None
 def update(self,hist,ev,night,neutral,now):
  n=hist[256]
  if not n:return
  # Preserve bright detail while letting small lights clip in a dark scene.
  accum=0
  mid=high=0
  for i,v in enumerate(hist[:256]):
   accum+=v
   if accum*100>=n*52 and mid==0:mid=max(1,i*4-62)
   if accum*100>=n*96:
    high=max(1,i*4-62)
    break
  if hist[261]>n//45 and not self.bars:
   r,g,b=hist[258:261]
   # Blend plausible neutral patches with a prior to protect coloured subjects.
   target_r=clip(1.0,0.82*g/max(1,r)+0.18*1.62,2.95)
   target_b=clip(0.92,0.82*g/max(1,b)+0.18*1.5,2.85)
   self.red+=.22*(target_r-self.red)
   self.blue+=.22*(target_b-self.blue)
  target=(205 if night else 152)*2**ev
  ratio=min(target/max(1,mid), (890 if night else 790)*2**(0.6*ev)/max(1,high))
  if hist[257]>n*.08 and ev<=0:ratio=min(ratio,0.65)
  limit=192 if night else 160
  current=self.exp*256/(256-self.gain)
  if not self.bars and self.skip==0 and abs(math.log2(max(.001,ratio)))>.20:
   desired=clip(4,current*clip(.20,ratio**.78,3.25),self.maxlines*256/(256-limit))
   lines=min(self.maxlines,round(desired))
   gain=clip(0,round(256*(1-lines/desired)),limit)
   if (lines,gain)!=(self.exp,self.gain):
    self.channel.send(b'X'+struct.pack('!HB',lines,gain))
    self.exp,self.gain=lines,gain
    self.skip=2
  elif self.skip:self.skip-=1
  extra=clip(.9,(target/max(12,mid))**.58,3.3 if night else 1.8)
  if self.exp<self.maxlines or self.gain<limit-5:extra=min(extra,1.25)
  self.lift+=.33*(extra-self.lift)
  a,b=(1.62,1.5) if neutral else (self.red,self.blue)
  values=tuple(round(x*40) for x in (a,b,self.lift))+ (night,ev)
  if values!=self.settings:
   self.settings=values
   scale=(1.16 if night else 1.02)*self.lift*2**(.28*ev)
   # Smooth shoulder, soft black toe and a mild shadow lift for indoor use.
   def curve(i,gain):
    x=max(0,i-64)/959*gain*scale
    y=x*(1.0+0.30*x)/(1+0.64*x)
    return min(255,round(255*((y+.002)**(.455 if night else .485)-.002**(.455 if night else .485))*1.06))
   self.lut=bytes(curve(i,g) for g in (a,1,b) for i in range(1024))
 def draw(self,frame,rot,zoom,ev,night,neutral):
  src=(C.c_ubyte*len(frame)).from_buffer(frame)
  now=time.monotonic()
  if self.lut is None or now-self.last>.20:
   self.engine.meter(src,self.w,self.h,self.stride,self.hist)
   self.update(self.hist,ev,night,neutral,now)
   self.last=now
  self.engine.process(src,self.rgb,self.lut,self.w,self.h,self.stride,rot,int(zoom),2 if night else 5,self.tmp)
  x,y=self.w//2,self.h//2
  if zoom:x,y=x//2,y//2
  if rot%2:x,y=y,x
  return x,y,C.string_at(self.rgb,x*y*3)
