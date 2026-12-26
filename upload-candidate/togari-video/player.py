#!/usr/bin/python3 -IB
import gi,os,sys,time
from pathlib import Path
os.environ.update(GST_GL_PLATFORM='glx',GST_GL_API='opengl',GST_GL_WINDOW='x11',GST_REGISTRY=os.environ['XDG_RUNTIME_DIR']+'/registry-venus.bin')
for x in ('Gst','GstVideo','Gtk','GdkX11'):gi.require_version(x,'1.0' if x.startswith('Gst') else '3.0')
from gi.repository import Gst as M,GstVideo,Gtk as G,GdkX11,GLib,Gdk
M.init(None)
def button(t,fn):
    b=G.Button(label=t)
    b.set_size_request(105,62)
    b.connect('clicked',lambda *_:fn())
    bar.pack_start(b,False,False,0)
    return b
def play():
    global paused
    if not player:return
    paused=not paused
    player.set_state(M.State.PAUSED if paused else M.State.PLAYING)
    toggle.set_label('Play' if paused else 'Pause')
def close(msg='Choose a local H.264 video'):
    global player
    if player:
        player.set_state(M.State.NULL)
        player.get_bus().remove_signal_watch()
        player=None
    toggle.set_label('Play');status.set_text(msg)
    area.queue_draw()
def done(bus,msg):
    if not player or player.get_bus()!=bus:return
    if msg.type==M.MessageType.ERROR:
        print('GStreamer error',msg.parse_error()[0].code,flush=True)
        close('Cannot play this file. Try VLC.')
    elif msg.type==M.MessageType.EOS:
        el=sink if sink.find_property('stats') else sink.iterate_sinks().next()[1]
        print('Finished',round(time.monotonic()-start,2),el.get_property('stats').to_string(),flush=True)
        close('Finished')
def setup(p,el):
    global mode
    fact=el.get_factory()
    if not fact:return
    name=fact.get_name()
    if name.startswith('v4l2') and name.endswith('dec'):
        el.set_property('capture-io-mode',2)
        mode='Venus'
        print('Decoder',name,flush=True)
    if name in ('fdkaacdec','pulsesink','mpg123audiodec'):print('Audio',name,flush=True)
def load(path):
    global player,sink,start,paused,mode
    close('Opening…')
    if not M.ElementFactory.find('v4l2h264dec') or not any('venus-decoder' in x.read_text() for x in Path('/sys/class/video4linux').glob('video*/name')):
        close('Venus unavailable on this boot. Use VLC.');return
    mode='Video';paused=False
    player=M.ElementFactory.make('playbin')
    player.connect('element-setup',setup)
    sink=M.ElementFactory.make('glimagesink')
    sink.set_property('qos',False);sink.set_property('max-lateness',-1)
    sink.set_property('handle-events',False)
    GstVideo.VideoOverlay.set_window_handle(sink,area.get_window().get_xid())
    player.set_property('flags',3)
    player.set_property('video-sink',sink)
    player.set_property('audio-sink',M.ElementFactory.make('pulsesink'))
    player.set_property('uri',Path(path).resolve().as_uri())
    bus=player.get_bus();bus.add_signal_watch();bus.connect('message',done)
    start=time.monotonic()
    player.set_state(M.State.PLAYING)
    toggle.set_label('Pause')
def choose():
    f=G.FileChooserDialog(title='Open video',transient_for=win,action=G.FileChooserAction.OPEN)
    f.add_buttons('Cancel',G.ResponseType.CANCEL,'Play',G.ResponseType.OK)
    f.set_local_only(True);f.set_current_folder(str(Path.home()/'Videos'))
    if f.run()==G.ResponseType.OK:
        name=f.get_filename();f.destroy()
        if name:load(name)
    else:f.destroy()
def skip(seconds):
    if not player:return
    ok,pos=player.query_position(M.Format.TIME)
    if ok:player.seek_simple(M.Format.TIME,M.SeekFlags.FLUSH|M.SeekFlags.KEY_UNIT,max(0,pos+seconds*M.SECOND))
def clock(t):
    t=int(max(t,0)/M.SECOND)
    return '%d:%02d'%(t//60,t%60)
def update():
    if player:
        ok,pos=player.query_position(M.Format.TIME)
        _,total=player.query_duration(M.Format.TIME)
        if ok:status.set_text(mode+'    '+clock(pos)+' / '+clock(total))
    return True
def fullscreen():
    global full
    full=not full
    if full:win.fullscreen();bar.hide()
    else:win.unfullscreen();bar.show()
def quit(*args):
    close();G.main_quit()
player=None;full=False
win=G.Window(title='Togari Video')
win.set_icon_name('video-x-generic')
win.set_default_size(940,640)
win.connect('destroy',quit)
win.connect('key-press-event',lambda w,e:fullscreen() if e.keyval==Gdk.KEY_Escape and full else False)
outer=G.Box(orientation=G.Orientation.VERTICAL)
area=G.DrawingArea()
area.set_double_buffered(False)
area.add_events(Gdk.EventMask.BUTTON_PRESS_MASK)
area.connect('button-press-event',lambda *_:fullscreen())
area.connect('draw',lambda w,c:False if player else (c.set_source_rgb(0.04,0.08,0.12),c.paint(),True)[2])
outer.pack_start(area,True,True,0)
bar=G.Box(spacing=7);bar.set_border_width(7);outer.pack_end(bar,False,False,0)
button('Open',choose)
toggle=button('Play',play)
button('−10 s',lambda:skip(-10));button('+10 s',lambda:skip(10))
status=G.Label(label='Choose a local H.264 video');status.set_ellipsize(3)
bar.pack_start(status,True,True,0)
button('Full',fullscreen);button('Stop',close)
win.add(outer);win.show_all();win.maximize()
GLib.timeout_add(450,update)
if len(sys.argv)>1:GLib.timeout_add(700,lambda:load(sys.argv[1]))
G.main()
