"""Summarize decoder progress independently of the web page."""
from pathlib import Path as P
import argparse,re
parser=argparse.ArgumentParser()
parser.add_argument('logs',nargs='+')
parser.add_argument('--skip',type=float,default=0,help='Start the measurement after this many seconds of startup or seeking')
args=parser.parse_args()
for f in args.logs:
 frames=[]; temperatures=[]; counters=[];exceptions=[]
 for l in P(f).read_text().splitlines():
  p=l.split()
  if p[:2]==['OBS','frames']:
   t=float(p[2]); n=int(p[3]); pos=float(p[5])
   if t<args.skip:continue
   if frames and (n-frames[-1][1]!=int(p[4]) or not re.search(r'\[\(16666, '+p[4]+r'\)\] fallback 0$',l)):
    exceptions.append(l)
   frames.append((t,n,pos))
  if p[:1]==['MON']:
   temperatures.append(int(p[3])); counters.append((int(p[6]),int(p[7])))
 if len(frames)<2:continue
 seconds,num,stream=(y-x for x,y in zip(frames[0],frames[-1]))
 print(f,frames[0],frames[-1])
 print('%.3f seconds, %.3f seconds progress, %d decoded frames, %.3f fps, peak %.1f C'%(seconds,stream,num,num/seconds,max(temperatures)/1000))
 print('Unexpected intervals',exceptions[:4], 'IRQ increases',[y-x for x,y in zip(counters[0],counters[-1])])
