"""Feed synthetic histograms to the metering loop. No device or images."""
from auto import Auto
import struct
class Ctrl:
 def __init__(self):self.applied=[]
 def send(self,msg):
  assert msg[:1]==b'X'
  self.applied.append(struct.unpack('!HB',msg[1:]))
for key in (b'R',b'F'):
 for level in (0,22,175,1100,12000):
  for night in (False,True):
   ctrl=Ctrl()
   auto=Auto(key,('test',64,64,80),None,ctrl,False)
   for i in range(24):
    v=min(1023,round(64+level*(auto.exp/auto.maxlines)*256/(256-auto.gain)))
    hist=[0]*272
    hist[v//4]=1000
    hist[256]=1000
    hist[257]=1000 if v>=1002 else 0
    auto.update(hist,0,night,False,i)
    assert len(auto.lut)==3072
    assert 4<=auto.exp<=auto.maxlines and 0<=auto.gain<=(192 if night else 160)
    for j in (0,1024,2048):
     curve=auto.lut[j:j+1024]
     assert curve[64]==0 and list(curve)==sorted(curve)
   if level<30:assert auto.gain>0 and auto.exp==auto.maxlines
   if level>1000:
    # Rounding an exposure down to whole lines may leave a fractional line of gain.
    assert auto.exp<auto.maxlines//2 and auto.exp*auto.gain/(256-auto.gain)<1
   if 100<=level<=1100:assert 100<=v-64<=260
   print(key.decode(),night,level,'lines',auto.exp,'gain',auto.gain,'green level',v-64,'display',auto.lut[1024+v])
print('PASS synthetic metering and tone curves')
