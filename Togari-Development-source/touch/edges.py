"""Narrow X11 input-only windows. Let normal taps pass through to Xfce."""
import ctypes as c
from gi.repository import GLib
V,U,I=c.c_void_p,c.c_ulong,c.c_int
class Attr(c.Structure):
    _fields_=[('background_pixmap',U),('background_pixel',U),('border_pixmap',U),('border_pixel',U),('bit_gravity',I),('win_gravity',I),('backing_store',I),('backing_planes',U),('backing_pixel',U),('save_under',I),('event_mask',c.c_long),('do_not_propagate_mask',c.c_long),('override_redirect',I),('colormap',U),('cursor',U)]
class Event(c.Structure):
    _fields_=[('kind',I),('serial',U),('send',I),('display',V),('window',U),
              ('root',U),('sub',U),('time',U),('x',I),('y',I),('rx',I),('ry',I),
              ('state',c.c_uint),('button',c.c_uint),('extra',U*24)]
class Edges:
    def __init__(self,action):
        self.action=action
        self.X=c.CDLL('libX11.so.6')
        self.T=c.CDLL('libXtst.so.6')
        def bind(name,ret,*args):
            f=getattr(self.T if name.startswith('XTest') else self.X,name)
            f.argtypes=list(args)
            f.restype=ret
            setattr(self,name,f)
        bind('XOpenDisplay',V,V)
        bind('XDefaultRootWindow',U,V)
        bind('XConnectionNumber',I,V)
        bind('XCreateWindow',U,V,U,I,I,I,I,I,I,I,V,U,V)
        for name in ('XMapRaised','XUnmapWindow','XRaiseWindow'):bind(name,I,V,U)
        bind('XMoveResizeWindow',I,V,U,I,I,I,I)
        bind('XSelectInput',I,V,U,U)
        bind('XFlush',I,V)
        bind('XPending',I,V)
        bind('XNextEvent',I,V,c.POINTER(Event))
        bind('XTestFakeButtonEvent',I,V,I,I,U)
        bind('XTestFakeMotionEvent',I,V,I,I,I,U)
        self.d=self.XOpenDisplay(None)
        assert self.d
        self.root=self.XDefaultRootWindow(self.d)
        self.ids={}
        self.press=None
        self.active=True
        self.passing=False
        self.docked=False
        self.floor=0
        for side in ['left','right','top','bottom']:
            attr=Attr(override_redirect=1)
            win=self.XCreateWindow(self.d,self.root,0,0,1,1,0,0,2,None,1<<9,c.byref(attr))
            self.ids[win]=side
            self.XSelectInput(self.d,win,4|8)
        GLib.io_add_watch(self.XConnectionNumber(self.d),GLib.IO_IN,self.event)
    def resize(self,w,h):
        self.press=None
        self.w=w
        self.h=h
        self.layout(h)
    def layout(self,floor):
        self.floor=floor
        self.docked=floor<self.h
        h,w=floor,self.w
        t=36
        for i,(x,y,width,height) in zip(self.ids,[(0,t,t,h-2*t),(w-t,t,t,h-2*t),(0,0,w,t),(0,h-t,w,t)]):
            self.XMoveResizeWindow(self.d,i,x,y,width,height)
        self.raise_all()
    def raise_all(self):
        for i,side in self.ids.items():
            visible=self.active and not self.passing and not (self.docked and side=='bottom')
            (self.XMapRaised if visible else self.XUnmapWindow)(self.d,i)
        self.XFlush(self.d)
        return False
    def forward(self):
        # XTest events are asynchronous. Never re-map on the same iteration
        # as a forwarded tap, or our own handler can receive it again.
        self.passing=True
        self.XFlush(self.d)
        GLib.timeout_add(75,self.restore)
    def restore(self):
        self.passing=False
        return self.raise_all()
    def event(self,*_):
        e=Event()
        while self.XPending(self.d):
            self.XNextEvent(self.d,c.byref(e))
            if self.passing or e.window not in self.ids:continue
            if e.kind==4:
                self.press=(self.ids[e.window],e.rx,e.ry,e.button)
            elif e.kind==5 and self.press:
                side,x,y,b=self.press
                self.press=None
                dx,dy=e.rx-x,e.ry-y
                distance,other={'left':(dx,dy),'right':(-dx,dy),'top':(dy,dx),'bottom':(-dy,dx)}[side]
                if self.docked and y>=self.floor:continue
                if b==1 and distance>=76 and distance>abs(other)*1.12:
                    self.action(side,distance>=min(320,self.w*.23))
                elif b==1 and side=='right' and abs(dy)>68 and abs(dy)>abs(dx)*1.3:
                    # A vertical swipe in the narrow right gutter scrolls the
                    # window under it. Keep desktop drag selection elsewhere.
                    for i in self.ids:self.XUnmapWindow(self.d,i)
                    self.XTestFakeMotionEvent(self.d,0,self.w-66,y,0)
                    wheel=5 if dy<0 else 4
                    for _ in range(min(10,1+abs(dy)//106)):
                        self.XTestFakeButtonEvent(self.d,wheel,1,0)
                        self.XTestFakeButtonEvent(self.d,wheel,0,0)
                    self.XTestFakeMotionEvent(self.d,0,e.rx,e.ry,0)
                    self.forward()
                elif max(abs(dx),abs(dy))<42:
                    for i in self.ids:self.XUnmapWindow(self.d,i)
                    self.XTestFakeButtonEvent(self.d,b,1,0)
                    self.XTestFakeButtonEvent(self.d,b,0,0)
                    self.forward()
        return True
