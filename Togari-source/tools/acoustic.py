"""Transient in-memory acoustic measurement. Never print or store sample data."""
import array, math, subprocess as sp, time,sys,os
pa='pa' in sys.argv
k=48000
def make():
 b=array.array('h')
 for i in range(k):
  # Single rising sweep, with a 20 ms taper.
  t=i/k
  val=int(min(1,t*50,(1-t)*50)*11700*math.sin(2*math.pi*(500*t+750*t*t)))
  b.extend((val,val))
 return b.tobytes()
sound=make()
rec=['arecord','-q','-D','hw:Togari','-c','1','-d','3','-t','raw','-f','S16_LE','-r','48000']
play=['aplay','-q','-D','hw:Togari','-c','2','-t','raw','-f','S16_LE','-r','48000']
if pa:
 rec=['parec','-d','togari_mic','--channels=1','--rate=48000','--format=s16le','--latency-msec=60']
 play=['pacat','-d','togari_speaker','--channels=2','--rate=48000','--format=s16le','--latency-msec=75']
import threading
r=sp.Popen(rec,stdout=sp.PIPE)
buf=array.array('h')
def collect():
 try:buf.fromfile(r.stdout,k*3)
 except EOFError:pass
th=threading.Thread(target=collect)
th.start()
try:
 time.sleep(.78)
 if r.poll()!=None:raise SystemExit('capture did not start')
 out=sp.run(play,input=sound,timeout=5)
 th.join(3)
finally:
 if r.poll() is None:r.terminate()
 try:r.wait(1)
 except sp.TimeoutExpired:r.kill();r.wait()
 th.join(1)
print('Captured locally:',len(buf),'samples. Playback exit',out.returncode,flush=True)
if len(buf)<2*k:raise SystemExit('Too few samples')
# Ten 100 ms bins. Compare dominant bins at the start and end of the sweep.
measure=[]
for a in range(0,len(buf)-4800+1,4800):
 x=buf[a:a+4800]
 peak=max(map(abs,x))
 rms=int(math.sqrt(sum(t*t for t in x)/len(x)))
 measure.append((peak,rms))
print('Peak per 0.5s:',[max(y[0] for y in measure[i:i+5]) for i in range(0,len(measure),5)])
print('RMS per 0.1s:',[y[1] for y in measure])
# Find the best matched sweep using local projections at 550, 1250 and 1850 Hz.
sc=[]
for f in [550,1250,1850]:
 step=2*math.pi*f/k
 c=2*math.cos(step)
 def power(i):
  a=b=0.
  for v in buf[i:i+1440]: a,b=v+c*a-b,a
  return int(math.sqrt(max(0,a*a+b*b-c*a*b))/720)
 spec=[power(i) for i in range(0,len(buf)-1440,960)]
 j=max(range(len(spec)),key=spec.__getitem__)
 sc.append((j*20,spec[j],sorted(spec)[len(spec)//2]))
print('Frequency peak time in ms, amplitude and baseline:',sc)
if all(p>max(4,4*b) for _,p,b in sc) and 300<sc[1][0]-sc[0][0]<640 and 260<sc[2][0]-sc[1][0]<540:print('PASS acoustic sweep')
