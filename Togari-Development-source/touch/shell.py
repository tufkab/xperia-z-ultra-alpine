#!/usr/bin/python3
"""Touch controls for Togari. Xfce and xfwm4 still own the session."""
import os,sys,signal,subprocess as sp,fcntl,re,time,datetime,math,traceback
from pathlib import Path
import gi
for m in ('Gtk','Gdk','Wnck'):gi.require_version(m,'3.0')
from gi.repository import Gtk,Gdk,Gio,GLib,Wnck,Pango,GdkPixbuf
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from edges import Edges
from level import Level
HOME=Path.home()
CONF=HOME/'.config/togari-touch'
RUN=Path(os.environ['XDG_RUNTIME_DIR'])
ANGLE=RUN/'togari-angle'
PROFILE=CONF/'pinned'
MINT='#80e5cf'
AMBER='#ff9867'
BG='#b0c5db'
V,H=Gtk.Orientation.VERTICAL,Gtk.Orientation.HORIZONTAL
FAV=['togari-browser','togari-prime','thunar','xfce4-terminal','org.xfce.mousepad','togari-wifi']
NAMES={'org.pulseaudio.pavucontrol':'Volume control','xfce4-appfinder':'Find apps','blueman-adapters':'Adapters','xfce4-mime-settings':'Defaults','xfce-mouse-settings':'Pointer','xfce4-accessibility-settings':'Accessibility','xfce4-settings-editor':'Settings editor','xfce4-terminal-settings':'Terminal setup','xfce-session-settings':'Session','xfce-wm-settings':'Windows','xfce-wmtweaks-settings':'Tweaks','xfce4-keyboard-settings':'Key bindings','xfce-keyboard-settings':'Key bindings','org.xfce.mousepad-settings':'Notes setup','thunar-settings':'Files setup','inputmethods-matchbox-keyboard':'Matchbox','xfce4-taskmanager':'Processes','xfce4-screenshooter':'Screenshot','togari-prime':'Togari Video','togari-video':'Local player','togari-youtube':'YouTube classic','togari-browser':'Browser','thunar':'Files','org.xfce.mousepad':'Notes','xfce4-terminal':'Terminal','blueman-manager':'Bluetooth','xfce-settings-manager':'Settings','org.pulseaudio.pavucontrol':'Sound','vlc':'VLC','togari-keyboard':'Keyboard'}
SYMBOLS={'org.pulseaudio.pavucontrol':('volume',MINT),'togari-prime':('play',AMBER),'togari-browser':('web','#7dbaff'),'thunar':('files','#ffd488'),'xfce4-terminal':('terminal',MINT),'org.xfce.mousepad':('edit','#d8b8ff'),'togari-wifi':('wifi',MINT),'togari-keyboard':('keys',MINT),'blueman-manager':('bt','#88bfff'),'xfce-settings-manager':('set','#bbd8f1'),'togari-video':('play','#8ad8ff')}

# 2027-01-01 source revision. Resolve installed resources only.
# The second column provides a compact label for missing theme entries.
CONTROLS = {
    'apps': ('view-app-grid', 'Apps'),
    'star': ('starred', 'Pins'),
    'tasks': ('view-grid', 'List'),
    'home': ('user-desktop', 'Desk'),
    'keys': ('input-keyboard', 'Keys'),
    'set': ('preferences-system', 'Set'),
    'down': ('pan-down-symbolic', 'v'),
    'close': ('window-close', 'X'),
    'pin': ('bookmark-new', 'Pin'),
    'help': ('help-browser', '?'),
    'prev': ('go-previous', '<'),
    'next': ('go-next', '>'),
    'hide': ('window-minimize', 'Min'),
    'expand': ('window-maximize', 'Max'),
    'power': ('system-shutdown', 'Off'),
    'wifi': ('network-wireless', 'WiFi'),
    'bt': ('bluetooth', 'BT'),
    'rotate': ('object-rotate-right', 'Rot'),
    'auto': ('view-refresh', 'Go'),
    'volume': ('audio-volume-high', 'Vol'),
    'minus': ('list-remove', '-'),
    'add': ('list-add', '+'),
    'play': ('media-playback-start', 'Play'),
    'web': ('web-browser', 'Web'),
    'files': ('folder', 'Dir'),
    'terminal': ('utilities-terminal', 'Term'),
    'edit': ('accessories-text-editor', 'Edit'),
}

def icon(name, size=40, color=None):
    """Keep the shell's call signature. The installed theme controls color."""
    theme_name, fallback = CONTROLS.get(name, ('application-x-executable', 'App'))
    try:
        if name.startswith('file:'):
            pixels = GdkPixbuf.Pixbuf.new_from_file_at_scale(name[5:], size, size, True)
        else:
            if name.startswith('theme:'):
                theme_name = name[6:]
            theme = Gtk.IconTheme.get_default()
            if theme is None:
                return Gtk.Label(label=fallback)
            pixels = theme.load_icon(theme_name, size, Gtk.IconLookupFlags.FORCE_SIZE)
        if pixels is not None:
            return Gtk.Image.new_from_pixbuf(pixels)
    except (GLib.Error, OSError, ValueError):
        pass
    return Gtk.Label(label=fallback)

def css(w,name):
    w.get_style_context().add_class(name)
    return w
def later(ms,f,*a):
    def call():f(*a);return False
    return GLib.timeout_add(ms,call)
def run(*cmd):
    return sp.Popen(cmd,stdin=sp.DEVNULL,stdout=sp.DEVNULL,stderr=sp.DEVNULL,start_new_session=True)
def out(*cmd):
    try:return sp.check_output(cmd,text=True,timeout=2,stderr=sp.DEVNULL).strip()
    except (OSError,sp.SubprocessError):return ''
def box(orient=H,space=12):return Gtk.Box(orientation=orient,spacing=space)
def put(b,w,expand=False):
    b.pack_start(w,expand,expand,0)
    return w
def label(s,kind='',align=.5,limit=0):
    l=Gtk.Label(label=s,xalign=align)
    if kind:css(l,kind)
    if limit:
        l.set_ellipsize(Pango.EllipsizeMode.END)
        l.set_max_width_chars(limit)
    return l
def btn(glyph,text,fn,kind='',size=38,color='#e5effa',width=0,vertical=False):
    b=Gtk.Button()
    b.set_focus_on_click(False)
    if width:b.set_size_request(width,-1)
    if kind:css(b,kind)
    inner=box(V if vertical else H,10)
    inner.set_halign(Gtk.Align.CENTER)
    inner.set_valign(Gtk.Align.CENTER)
    if glyph:put(inner,icon(glyph,size,color))
    if text:put(inner,label(text,'tile' if vertical else '',.5,15 if vertical else 0))
    b.add(inner)
    if fn:b.connect('clicked',lambda *_:fn())
    return b
def wipe(b):
    for c in b.get_children():c.destroy()
def read(p,default=''):
    try:return Path(p).read_text().strip()
    except OSError:return default
def active_angle():
    line=next((x for x in out('xrandr','--current').splitlines() if ' connected ' in x),'')
    part=line.split('(')[0].split()
    return next((i for i,x in enumerate(['normal','right','inverted','left']) if x in part),0)
def togglekeys():run('/bin/sh',str(HERE/'keyboard-toggle'))
class Shell:
    def __init__(self):
        self.screen=Gdk.Screen.get_default()
        self.wn=Wnck.Screen.get_default()
        self.wn.force_update()
        self.bar=self.window(True)
        css(self.bar,'bar')
        self.win=self.window(False)
        self.win.set_title('Togari Touch')
        self.win.set_skip_taskbar_hint(True)
        self.win.set_skip_pager_hint(True)
        self.win.set_keep_above(True)
        self.win.set_type_hint(Gdk.WindowTypeHint.UTILITY)
        self.win.connect('delete-event',lambda *_:self.hide() or True)
        self.win.connect('key-press-event',self.key)
        self.view=None
        self.recent=[]
        self.level=Level(self.volume_changed)
        self.edges=Edges(self.swipe)
        self.seen=None
        self.opened=0
        self.pins=read(PROFILE,' '.join(FAV)).split()
        self.apps={}
        self.loadapps()
        self.screen.connect('size-changed',lambda *_:later(160,self.resize))
        self.wn.connect('active-window-changed',self.active)
        self.wn.connect('window-opened',self.added)
        self.wn.connect('window-closed',self.closed)
        self.wn.connect('window-stacking-changed',self.stack)
        self.raiseid=None
        self.resize()
        self.wn.connect('window-opened',self.keyboard_opened)
        for w in self.wn.get_windows():self.keyboard_opened(self.wn,w)
        self.wn.connect('window-closed',lambda *_:later(65,self.exclude_keyboard))
        self.screen.get_display().get_monitor(0).connect('notify::workarea',lambda *_:self.exclude_keyboard())
        GLib.timeout_add_seconds(1,self.exclude_keyboard)
        self.active(self.wn,None)
        GLib.timeout_add_seconds(5,self.tick)
        GLib.timeout_add_seconds(2,self.status)
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT,signal.SIGUSR2,lambda:self.show('quick') or True)
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT,signal.SIGUSR1,lambda:self.show('apps') or True)
        GLib.unix_signal_add(GLib.PRIORITY_DEFAULT,signal.SIGTERM,lambda:Gtk.main_quit() or False)
        print('Touch ready',self.w,self.h,'dpi',self.screen.get_resolution(),flush=True)
    def window(self,popup):
        w=css(Gtk.Window(type=Gtk.WindowType.POPUP if popup else Gtk.WindowType.TOPLEVEL),'tg')
        w.set_decorated(False)
        w.set_resizable(True)
        w.set_border_width(0)
        return w
    def loadapps(self):
        self.apps={a.get_id()[:-8]:a for a in Gio.AppInfo.get_all() if a.get_id() and a.should_show() and a.get_id().endswith('.desktop') and a.get_id() not in ['togari-touch.desktop','togari-poweroff.desktop','togari-reboot.desktop','xfce4-session-logout.desktop','togari-classic.desktop']}
    def wins(self):
        ws=[w for w in self.wn.get_windows_stacked() if not w.is_skip_tasklist() and w.get_window_type() in (Wnck.WindowType.NORMAL,Wnck.WindowType.DIALOG) and w.get_name()!='Togari Touch']
        return sorted(reversed(ws),key=lambda w:self.recent.index(w.get_xid()) if w.get_xid() in self.recent else 9999)
    def active(self,screen,old):
        w=screen.get_active_window()
        if w and not w.is_skip_tasklist():
            xid=w.get_xid()
            self.recent=[xid]+[x for x in self.recent if x!=xid][:24]
        if self.view and w and w.get_name()!='Togari Touch' and not w.is_skip_tasklist() and time.monotonic()-self.opened>.6:
            self.hide()
        self.status()
        self.stack()
    def added(self,s,w):
        if not w.is_skip_tasklist():
            w.connect('state-changed',lambda *_:self.stack())
            later(700,self.fit,w)
        self.stack()
    def fit(self,w):
        if w not in self.wn.get_windows() or w.is_skip_tasklist() or w.is_fullscreen() or w.is_maximized():return
        if w.get_window_type()!=Wnck.WindowType.NORMAL:return
        x,y,ww,hh=w.get_geometry()
        if ww>self.w or hh>self.h-96 or x+ww>self.w+50 or y+hh>self.h+50:
            w.set_geometry(Wnck.WindowGravity.STATIC, Wnck.WindowMoveResizeMask(15),max(0,min(x,self.w-ww)),max(99,min(y,self.h-hh)),min(self.w,ww),min(self.h-99,hh))
    def closed(self,*_):
        if self.view=='tasks':later(180,self.refresh_tasks)
        self.stack()
    def refresh_tasks(self):
        if self.view=='tasks':self.show('tasks')
    def stack(self,*_):
        if self.raiseid is None:self.raiseid=later(110,self.restack)
    def restack(self):
        self.raiseid=None
        w=self.wn.get_active_window()
        if not self.view and w and w.is_fullscreen():self.bar.hide()
        elif not self.view:
            self.bar.show_all()
            self.bar.get_window().raise_()
            self.bar.get_display().flush()
        self.edges.raise_all()
    def status(self):
        w=self.wn.get_active_window()
        if hasattr(self,'appname'):
            title=(w.get_class_group_name() or 'Togari') if w and not w.is_skip_tasklist() else 'Togari'
            title={'Xfce4-terminal':'Terminal','Mousepad':'Notes','Thunar':'Files','Firefox-esr':'Firefox'}.get(title,title)
            self.appname.set_text(title)
        if not self.view and ((w and self.bar.get_visible()==w.is_fullscreen()) or (not w and not self.bar.get_visible())):self.stack()
        return True
    def tick(self):
        self.clock.set_text(datetime.datetime.now().strftime('%H:%M'))
        return True
    def keyboard_opened(self,screen,w):
        if (w.get_class_group_name() or '').lower()=='onboard':
            w.connect('geometry-changed',lambda *_:self.exclude_keyboard())
            self.exclude_keyboard()
    def exclude_keyboard(self):
        # Xfce reports the dock strut even before Onboard finishes moving.
        # A mapped window is also checked for full-screen / unreserved layouts.
        floor=self.h
        area=self.screen.get_display().get_monitor(0).get_workarea()
        if area.width==self.w and self.h//4<area.y+area.height<self.h-100:
            floor=area.y+area.height
        for win in self.wn.get_windows():
            if (win.get_class_group_name() or '').lower()!='onboard' or win.is_minimized():continue
            x,y,w,h=win.get_geometry()
            if w>=self.w*.8 and h>120 and self.h//4<y<self.h:floor=min(floor,y)
        if self.edges.floor!=floor:self.edges.layout(floor)
        return True
    def resize(self):
        self.w,self.h=Gdk.get_default_root_window().get_width(),Gdk.get_default_root_window().get_height()
        self.land=self.w>self.h
        self.edges.resize(self.w,self.h)
        self.exclude_keyboard()
        if self.bar.get_child():self.bar.get_child().destroy()
        row=box(H,8)
        row.set_border_width(8)
        self.bar.add(row)
        put(row,btn('apps','Apps' if self.land else '',lambda:self.show('apps'),'primary',40,width=105))
        put(row,btn('star','',lambda:self.show('dock'),'flat',41,MINT,98))
        put(row,btn('tasks','Windows' if self.land else '',lambda:self.show('tasks'),'flat',40,width=100))
        put(row,btn('home','',self.home,'flat',40,width=98))
        self.appname=put(row,label('Togari','title',.5,20 if self.land else 7),True)
        put(row,btn('keys','',togglekeys,'flat',46,width=108))
        quick=btn('set','',lambda:self.show('quick'),'flat',40,MINT)
        self.clock=put(quick.get_child(),label('','title'))
        put(quick.get_child(),icon('down',30))
        put(row,quick)
        self.tick()
        self.bar.move(0,0)
        self.bar.resize(self.w,99)
        self.bar.show_all()
        self.status()
        self.stack()
        if self.view:self.show(self.view)
        for w in self.wins():later(240,self.fit,w)
    def home(self):
        self.hide()
        self.wn.toggle_showing_desktop(not self.wn.get_showing_desktop())
    def activate(self,w):
        self.hide()
        if self.wn.get_showing_desktop():self.wn.toggle_showing_desktop(False)
        w.activate(Gtk.get_current_event_time() or GdkX11Time())
    def swipe(self,edge,long):
        if edge=='bottom':togglekeys();return
        if edge=='top':self.show('quick');return
        if edge=='left':self.show('apps' if long else 'dock');return
        ws=self.wins()
        if not long and len(ws)>1:self.activate(ws[1])
        else:self.show('tasks')
    def key(self,w,e):
        if e.keyval==Gdk.KEY_Escape:self.hide();return True
        return False
    def hide(self):
        self.view=None
        self.win.hide()
        self.stack()
    def show(self,mode):
        self.opened=time.monotonic()
        print('Sheet',mode,flush=True)
        self.view=mode
        self.bar.show_all()
        if self.win.get_child():self.win.get_child().destroy()
        body=box(V,22)
        body.set_border_width(32)
        self.win.add(body)
        self.body=body
        sizes={'quick':(980,852),'help':(990,870),'power':(865,470),'dock':(360,min(self.h-110,1120))}
        width,height=sizes.get(mode,(self.w,self.h-99))
        posx=0 if mode=='dock' else (self.w-width)//2
        posy=99 if mode in ('apps','dock','quick','tasks') else max(99,(self.h-height)//2)
        getattr(self,'draw_'+mode)()
        self.win.resize(width,height)
        self.win.move(posx,posy)
        self.win.show_all()
        self.win.present_with_time(GdkX11Time())
        if mode=='apps':self.search.grab_focus()
        self.stack()
    def header(self,title,extra=()):
        h=put(self.body,box(H,15))
        put(h,label(title,'heading',0),True)
        for b in extra:put(h,b)
        put(h,btn('close','',self.hide,'flat',40,width=86))
    def name(self,k):
        return NAMES.get(k,self.apps[k].get_display_name())
    def appico(self,k):
        if k in SYMBOLS:return SYMBOLS[k]
        i=self.apps[k].get_icon()
        if isinstance(i,Gio.FileIcon):
            path = i.get_file().get_path()
            if path:
                return 'file:'+path,MINT
        if isinstance(i,Gio.ThemedIcon):
            theme = Gtk.IconTheme.get_default()
            if theme is not None:
                for name in i.get_names():
                    if theme.has_icon(name):return 'theme:'+name,MINT
        return 'set',MINT
    def launch(self,k):
        if k=='org.pulseaudio.pavucontrol':
            self.show('quick')
            return
        self.hide()
        if k in ('togari-keyboard','onboard'):togglekeys();return
        try:
            a=self.apps.get(k) or Gio.DesktopAppInfo.new(k+'.desktop')
            a.launch([],Gdk.Display.get_default().get_app_launch_context())
        except Exception:
            run('notify-send','Togari','Could not launch this application.')
    def draw_dock(self):
        self.body.set_spacing(10)
        self.body.set_border_width(16)
        row=put(self.body,box())
        put(row,label('Pinned','title',0),True)
        put(row,btn('close','',self.hide,'flat'))
        if not self.pins:put(self.body,label('Hold an app to pin','small'),True)
        for k in self.pins[:6]:
            if k not in self.apps:continue
            g,c=self.appico(k)
            put(self.body,btn(g,self.name(k),lambda k=k:self.launch(k),'',36,c),True)
        put(self.body,btn('apps','All apps',lambda:self.show('apps'),'primary'),True)
    def draw_apps(self):
        self.loadapps()
        self.edit=False
        self.page=0
        self.editbtn=btn('pin','Edit',self.pinning)
        self.header('Apps',[self.editbtn,btn('help','',lambda:self.show('help'),'flat')])
        tools=put(self.body,box())
        self.search=put(tools,Gtk.SearchEntry(),True)
        self.search.set_placeholder_text('Find an app')
        self.search.connect('search-changed',lambda *_:self.filter())
        self.search.connect('activate',lambda *_:self.launch(self.matches[0]) if self.matches else None)
        put(tools,btn('keys','',lambda:(self.search.grab_focus(),togglekeys()),width=98))
        self.grid=put(self.body,Gtk.Grid(column_homogeneous=True,row_homogeneous=True,column_spacing=16,row_spacing=16),True)
        self.foot=put(self.body,box(H,18))
        self.prev=put(self.foot,btn('prev','',lambda:self.change(-1),width=102))
        self.note=put(self.foot,label('','small',.5,42),True)
        self.next=put(self.foot,btn('next','',lambda:self.change(1),width=102))
        self.filter()
    def pinning(self):
        self.edit=not self.edit
        self.editbtn.get_child().get_children()[1].set_text('Done' if self.edit else 'Edit')
        self.tiles()
    def filter(self):
        if self.view!='apps':return
        self.page=0
        term=self.search.get_text().casefold()
        first=self.pins+['blueman-manager','togari-video','vlc','xfce-settings-manager','togari-keyboard','xfce4-taskmanager']
        self.matches=[k for k in dict.fromkeys(first+sorted(self.apps,key=lambda k:self.name(k).casefold())) if k in self.apps and term in (self.name(k)+' '+k+' '+self.apps[k].get_display_name()).casefold()]
        self.tiles()
    def change(self,step):
        self.page+=step
        self.tiles()
    def tiles(self):
        wipe(self.grid)
        cols,rows=(6,3) if self.land else (4,5)
        count=cols*rows
        pages=max(1,math.ceil(len(self.matches)/count))
        self.page=max(0,min(self.page,pages-1))
        self.prev.set_sensitive(self.page>0)
        self.next.set_sensitive(self.page<pages-1)
        self.note.set_text(('Pin up to six apps  ·  ' if self.edit else '')+f'{self.page+1}  /  {pages}' if self.matches else 'No matching apps')
        for i,k in enumerate(self.matches[self.page*count:(self.page+1)*count]):
            g,c=self.appico(k)
            pinned=k in self.pins
            b=btn(g,self.name(k),None,'tile',62,c,vertical=True)
            name=b.get_child().get_children()[1]
            name.set_max_width_chars(12 if not self.land else 16)
            name.set_line_wrap(True)
            name.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
            name.set_lines(2)
            name.set_justify(Gtk.Justification.CENTER)
            if pinned and self.edit:css(b,'selected')
            self.flick(b,lambda k=k:self.choose(k),lambda dx,dy:self.change(-1 if dx>0 else 1) if abs(dx)>abs(dy) else None,lambda k=k:self.pin(k))
            self.grid.attach(b,i%cols,i//cols,1,1)
        self.grid.show_all()
    def choose(self,k):
        if self.edit:self.pin(k)
        else:self.launch(k)
    def pin(self,k):
        if k in self.pins:self.pins.remove(k)
        elif len(self.pins)<6:self.pins.append(k)
        else:self.note.set_text('Six pinned  ·  Unpin an app first');return
        PROFILE.write_text(' '.join(self.pins))
        self.tiles()
        self.note.set_text(self.name(k)+(' pinned' if k in self.pins else ' unpinned'))
    def flick(self,b,tap,drag,hold=None):
        def down(widget,e):
            if e.button==1:widget.start=(e.x_root,e.y_root,time.monotonic())
        def up(widget,e):
            if e.button!=1 or not hasattr(widget,'start'):return
            x,y,t=widget.start
            dx,dy=e.x_root-x,e.y_root-y
            if max(abs(dx),abs(dy))>65:later(1,drag,dx,dy)
            elif hold and time.monotonic()-t>.65:later(1,hold)
            else:later(1,tap)
        b.connect('button-press-event',down)
        b.connect('button-release-event',up)
        b.connect('key-release-event',lambda _,e:tap() if e.keyval in (Gdk.KEY_Return,Gdk.KEY_space) else None)
    def draw_tasks(self):
        self.header('Windows',[btn('home','Desktop',self.home)])
        self.taskpage=0
        self.cards=put(self.body,Gtk.Grid(column_homogeneous=True,row_homogeneous=True,column_spacing=22,row_spacing=22),True)
        self.tasknav=put(self.body,box())
        self.task_tiles(0)
    def task_tiles(self,step):
        wipe(self.cards)
        wipe(self.tasknav)
        wins=self.wins()
        cols=3 if self.land else 2
        pages=max(1,math.ceil(len(wins)/6))
        self.taskpage=max(0,min(pages-1,self.taskpage+step))
        if not wins:
            empty=box(V,28)
            empty.set_valign(Gtk.Align.CENTER)
            put(empty,icon('tasks',95,MINT))
            put(empty,label('No open windows','title'))
            put(empty,btn('apps','Open apps',lambda:self.show('apps'),'primary'))
            self.cards.attach(empty,0,0,1,1)
            empty.set_halign(Gtk.Align.CENTER)
        for j,w in enumerate(wins[self.taskpage*6:(self.taskpage+1)*6]):
            item=css(box(V,12),'group')
            top=btn('',None,None,'flat')
            inner=top.get_child()
            inner.set_orientation(V)
            img=w.get_icon()
            if img:put(inner,Gtk.Image.new_from_pixbuf(img.scale_simple(60,60,GdkPixbuf.InterpType.BILINEAR)))
            put(inner,label(w.get_class_group_name() or 'Window','title',.5,18))
            put(inner,label(w.get_name() or '', 'small',.5,22))
            put(item,top,True)
            self.flick(top,lambda w=w:self.activate(w),lambda dx,dy,w=w:self.dismiss(w) if dy< -95 and -dy>abs(dx) else None)
            ops=put(item,box())
            put(ops,btn('hide','',lambda w=w:(w.minimize(),self.hide())),True)
            put(ops,btn('expand','',lambda w=w:self.maximize(w)),True)
            put(ops,btn('close','',lambda w=w:self.dismiss(w),'danger'),True)
            self.cards.attach(item,j%cols,j//cols,1,1)
        if wins:
            a=put(self.tasknav,btn('prev','',lambda:self.task_tiles(-1),width=100))
            a.set_sensitive(self.taskpage>0)
            put(self.tasknav,label(f'Swipe a card up to close   ·   {self.taskpage+1} / {pages}','small'),True)
            b=put(self.tasknav,btn('next','',lambda:self.task_tiles(1),width=100))
            b.set_sensitive(self.taskpage+1<pages)
        self.cards.show_all()
        self.tasknav.show_all()
    def dismiss(self,w):
        self.hide()
        w.close(GdkX11Time())
    def maximize(self,w):
        if w.is_maximized():w.unmaximize()
        else:w.maximize()
        self.activate(w)
    def draw_quick(self):
        self.header('Quick settings',[btn('help','',lambda:self.show('help')),btn('power','',lambda:self.show('power'),'',40,AMBER)])
        usb=read('/sys/class/power_supply/smbb-usbin/online')=='1'
        put(self.body,label(datetime.date.today().strftime('%A, %d %B')+('     ·     USB connected' if usb else '     ·     On battery'),'small',0))
        for row in [
            [('wifi','Wi-Fi',lambda:self.launch('togari-wifi')),('bt','Bluetooth',lambda:self.launch('blueman-manager'))],
            [('rotate','Unlock rotation' if ANGLE.exists() else 'Lock rotation',self.lock),('auto','Turn 90°',self.turn)],
            [('keys','Keyboard',lambda:(self.hide(),togglekeys())),('set','Settings',lambda:self.launch('xfce-settings-manager'))]]:
            r=put(self.body,box(H,18),True)
            r.set_homogeneous(True)
            for g,t,fn in row:put(r,btn(g,t,fn,'selected' if g=='rotate' and ANGLE.exists() else '',42,MINT),True)
        r=put(self.body,box(H,16),True)
        self.mute=put(r,btn('volume','Mute',lambda:self.level.request(0),width=200))
        self.minus=put(r,btn('minus','',lambda:self.level.request(-5),width=100))
        self.vol=put(r,label('','title'),True)
        self.plus=put(r,btn('add','',lambda:self.level.request(5),width=100))
        put(r,btn('auto','Refresh',lambda:self.level.request()))
        self.vol.set_text('…')
        for b in [self.minus,self.plus,self.mute]:b.set_sensitive(False)
        self.level.request()
        r=put(self.body,box(H,16),True)
        put(r,label('Text size','',0),True)
        for dpi in (154,193,231):
            put(r,btn('',str(round(dpi/154*100))+'%',lambda dpi=dpi:self.dpi(dpi),'selected' if abs(self.screen.get_resolution()-dpi)<1 else '',width=160))
    def dpi(self,n):
        out('xfconf-query','-c','xsettings','-p','/Xft/DPI','-s',str(n))
        later(250,self.show,'quick')
    def lock(self):
        if ANGLE.is_file():ANGLE.unlink()
        else:
            ANGLE.write_text(str(active_angle()))
            (RUN/"touch-lock").touch()
        self.show('quick')
    def turn(self):
        ANGLE.write_text(str((active_angle()+1)%4))
        (RUN/"touch-lock").touch()
        self.hide()
    def volume_changed(self,value,muted,busy):
        if self.view!='quick':return
        for b in [self.minus,self.plus,self.mute]:b.set_sensitive(not busy and value is not None)
        if busy:return
        self.vol.set_text('Offline' if value is None else str(value)+'%')
        self.mute.get_child().get_children()[1].set_text('Unmute' if muted else 'Mute')
    def draw_power(self):
        self.header('Power')
        put(self.body,label('Save your work before closing all apps.','small',0))
        r=put(self.body,box(H,16),True)
        for g,t,s in [('auto','Restart','reboot'),('power','Shut down','poweroff')]:
            put(r,btn(g,t,lambda s=s:(self.hide(),run('/usr/local/bin/togari-power',s)),'danger'),True)
        put(self.body,btn('','Cancel',self.hide))
    def classic(self):
        self.hide()
        result=sp.run(['/bin/sh',str(HERE/'settings'),'restore'])
        if result.returncode==0:
            run('notify-send','Classic desktop','Open Togari Touch in Applications to switch back.')
            Gtk.main_quit()
    def draw_help(self):
        self.header('Touch guide',[btn('','Classic desktop',self.classic)])
        for g,t,desc in [
            ('star','Swipe in from the left','Short for pinned apps, farther for all apps.'),
            ('tasks','Swipe in from the right','Short for last app, farther for all windows.'),
            ('down','Scroll on the right edge','Slide up or down along the right edge.'),
            ('set','Swipe down from the top','Sound, Wi-Fi, rotation and text size.'),
            ('keys','Swipe up from the bottom','Show or hide the keyboard.'),
            ('pin','Make it yours','Hold an app to pin or unpin it. Swipe to page.')]:
            r=put(self.body,box(H,25),True)
            put(r,icon(g,48,MINT))
            v=put(r,box(V,4))
            v.set_valign(Gtk.Align.CENTER)
            put(v,label(t,'title',0));put(v,label(desc,'small',0))
        put(self.body,btn('apps','Open apps',lambda:self.show('apps'),'primary'))
def GdkX11Time():
    return Gtk.get_current_event_time() or (int(time.monotonic()*1000)&0xffffffff)
if __name__=='__main__':
    CONF.mkdir(parents=True,exist_ok=True)
    lock=(RUN/'togari-touch.pid').open('a+')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:
        lock.seek(0)
        if '--apps' in sys.argv:os.kill(int(lock.read()),signal.SIGUSR1)
        elif '--sound' in sys.argv:os.kill(int(lock.read()),signal.SIGUSR2)
        sys.exit(0)
    lock.seek(0);lock.truncate();lock.write(str(os.getpid()));lock.flush()
    style=Gtk.CssProvider()
    style.load_from_path(str(HERE/'style.css'))
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),style,Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    shell=Shell()
    if '--apps' in sys.argv:later(300,shell.show,'apps')
    if '--sound' in sys.argv:later(300,shell.show,'quick')
    Gtk.main()
