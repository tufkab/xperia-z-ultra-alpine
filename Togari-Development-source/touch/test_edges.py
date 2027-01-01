"""Exercise the input decoder with phone-sized X button sequences."""
import sys,types
sys.modules['gi.repository']=types.SimpleNamespace(GLib=None)
from edges import Edges
class Mock(Edges):
 def __init__(self):
  self.docked=False;self.passing=False;self.press=None;self.w=1080;self.d=1;self.ids={i:s for i,s in enumerate(['left','right','top','bottom'])};self.output=[]
 def action(self,*args):self.output.append(args)
 def XNextEvent(self,d,e):
  e=e._obj;e.window,e.kind,e.rx,e.ry=self.q.pop(0);e.button=1
 def XPending(self,d):return len(self.q)
 def XTestFakeButtonEvent(self,d,b,down,t):
  if down:self.output.append(b)
 def XTestFakeMotionEvent(self,*_):pass
 def XUnmapWindow(self,*_):pass
 def raise_all(self):pass
 def forward(self):pass
 def gesture(self,i,x,y,a,b):
  self.q=[(i,4,x,y),(i,5,a,b)];self.output=[];self.event();return self.output
m=Mock()
for i,pts,want in [(0,(6,400,150,402),[('left',False)]),(0,(8,490,650,410),[('left',True)]),(1,(1070,400,950,413),[('right',False)]),(1,(1070,400,650,413),[('right',True)]),(1,(1060,701,1059,301),[5]*4),(1,(1060,301,1059,701),[4]*4),(2,(520,3,530,190),[('top',False)]),(3,(432,1917,456,1700),[('bottom',False)]),(0,(3,3,4,10),[1])]:
 assert m.gesture(i,*pts)==want
print('PASS short and long swipes, scroll directions, keyboard, pull-down and tap replay')

m.docked=True;m.floor=1295
assert m.gesture(3,430,1900,430,1900)==[]
assert m.gesture(3,430,1900,430,1600)==[]
assert m.gesture(1,1070,1785,1060,1500)==[]
assert m.gesture(1,1070,700,555,716)==[("right",True)]
print("PASS dock exclusion")
