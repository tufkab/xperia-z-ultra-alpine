#!/usr/bin/python3 -IB
import gi,json,socket,threading,subprocess,os,resource
gi.require_version("Gtk","3.0")
from gi.repository import Gtk as G,Gio,GLib,Gdk,Pango
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def ask(q):
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(65)
        s.connect('/run/togari-net.sock')
        s.sendall(json.dumps(q).encode()+b'\n')
        return json.loads(s.makefile('rb').readline(131072))
def label(t,css=''):
    l=G.Label(label=t,xalign=0,ellipsize=Pango.EllipsizeMode.END)
    if css:l.get_style_context().add_class(css)
    return l
def button(t,f,css=''):
    b=G.Button(label=t)
    if css:b.get_style_context().add_class(css)
    b.connect('clicked',lambda *_:f())
    return b
def keyboard(show=True):
    action='Show' if show else 'Hide'
    cmd=['dbus-send','--session','--print-reply','--dest=org.onboard.Onboard','/org/onboard/Onboard/Keyboard','org.onboard.Onboard.Keyboard.'+action]
    if subprocess.run(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode and show:
        subprocess.Popen(['/usr/local/bin/togari-keyboard'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def box(v=False,sp=10):
    return G.Box(orientation=G.Orientation.VERTICAL if v else G.Orientation.HORIZONTAL,spacing=sp)
def add(b,x,expand=False):b.pack_start(x,expand,True,0)
def page():
    b=box(True,14)
    b.set_border_width(18)
    return b
def start(app):
    if app.get_active_window():app.get_active_window().present();return
    css=G.CssProvider()
    css.load_from_data(b'''
    * {font-family: Sans; font-size: 21px;}
    .title {font-weight: bold; font-size: 29px;}
    .name {font-weight: bold; font-size: 23px;}
    .small {font-size: 18px; opacity: 0.83;}
    .ok {color:#168360; font-weight:bold;}
    button, entry {min-height:48px; padding:5px 15px; border-radius:10px;}
    .join {color:white; background:#08685f; font-weight:bold;}
    .forget {color:#ad302c;}
    .row {padding:10px 14px; border-radius:0; border-width:0 0 1px 0;}
    ''')
    G.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),css,600)
    win=G.ApplicationWindow(application=app,title='Wi-Fi')
    win.set_icon_name('network-wireless')
    win.set_default_size(800,735)
    win.set_position(G.WindowPosition.CENTER)
    stack=G.Stack()
    win.add(stack)
    home=page();stack.add_named(home,'list')
    bar=box();add(home,bar)
    add(bar,label('Wi-Fi','title'),True)
    notice=label('Checking Wi-Fi…')
    add(home,notice)
    scroll=G.ScrolledWindow()
    scroll.set_policy(G.PolicyType.NEVER,G.PolicyType.AUTOMATIC)
    scroll.set_kinetic_scrolling(True)
    scroll.set_overlay_scrolling(False)
    listing=box(True,0);scroll.add(listing);add(home,scroll,True)
    busy=[False];known=[False];data=[{}]
    def draw(d):
        data[0]=d
        for c in listing.get_children():c.destroy()
        if d.get('active'):
            notice.set_text('Connected   ·   '+d['active']+'   '+d.get('address',''))
        else:notice.set_text('Choose a saved network' if known[0] else 'Choose a network')
        rows=d.get('rows',[])
        if known[0]:
            rows=[r for r in rows if r[4]]+[[name,'WPA2',-150,0,True,False] for name in d['saved'] if not any(r[0]==name and r[4] for r in rows)]
        if not rows:add(listing,label('No saved networks.' if known[0] else 'No networks found. Tap Scan again.'))
        for row in rows:
            name,sec,db,f,saved,active=row
            b=G.Button();b.get_style_context().add_class('row')
            h=box(False,18);b.add(h)
            strength='excellent' if db>=-55 else 'good' if db>=-67 else 'ok' if db>=-76 else 'weak'
            icon=G.Image.new_from_icon_name('network-wireless-signal-'+strength+'-symbolic' if f else 'network-wireless-offline-symbolic',G.IconSize.DIALOG)
            icon.set_pixel_size(37);add(h,icon)
            text=box(True,3);add(h,text,True);add(text,label(name,'name'))
            detail=sec+'   ·   '+(('5 GHz' if f>4000 else '2.4 GHz')+'   ·   '+str(db)+' dBm' if f else 'Out of range')
            add(text,label(detail,'small'))
            add(h,label('Connected' if active else 'Saved' if saved else '›' if sec!='Unsupported' else '','ok' if active else ''))
            b.connect('clicked',lambda w,r=row:detail_page(r))
            b.set_sensitive(sec!='Unsupported')
            add(listing,b)
        listing.show_all()
    def request(q):
        if busy[0]:return
        busy[0]=True
        listing.set_sensitive(False);bar.set_sensitive(False)
        notice.set_text({'list':'Checking Wi-Fi…','scan':'Scanning…','forget':'Forgetting network…','join':'Connecting and requesting an address…'}[q['op']])
        def done(d,msg):
            busy[0]=False
            listing.set_sensitive(True);bar.set_sensitive(True)
            if 'rows' in d:draw(d)
            if msg:notice.set_text(msg)
            elif 'error' in d:notice.set_text(d['error'])
            return False
        def work():
            try:
                d=ask(q);q.clear()
                msg=d.get('message',d.get('error'))
                if 'rows' not in d:d=ask({'op':'list'})
            except Exception:d={};msg='No response from Wi-Fi. Try Scan again.'
            GLib.idle_add(done,d,msg)
        threading.Thread(target=work,daemon=True).start()
    def switch():
        known[0]=not known[0];toggle.set_label('Nearby' if known[0] else 'Saved')
        if data[0]:draw(data[0])
        else:request({'op':'list'})
    toggle=button('Saved',switch)
    add(bar,toggle);add(bar,button('Scan',lambda:request({'op':'scan'}),'join'))
    def detail_page(row):
        name,sec,db,f,saved,active=row
        p=page()
        stack.add_named(p,'details')
        header=box();add(p,header)
        entry=G.Entry(visibility=False,placeholder_text='Use saved password' if saved else 'Wi-Fi password')
        entry.set_input_purpose(G.InputPurpose.PASSWORD);entry.set_max_length(64)
        def leave():
            entry.set_text('')
            keyboard(False)
            stack.set_visible_child(home)
            p.destroy()
        def submit(op):
            q=dict(op=op,name=name,security=sec,password=entry.get_text() if op=='join' else '')
            leave();request(q)
        add(header,button('‹ Back',leave))
        add(header,label(name,'title'),True)
        if saved:
            forget=button('Forget',lambda:submit('forget') if forget.get_label()=='Confirm' else forget.set_label('Confirm'),'forget')
            add(header,forget)
        if not f:add(p,label('Out of range. You can forget this saved network.'))
        elif sec=='Open':
            add(p,label('Open network. This connection is unencrypted.'))
            add(p,button('Connect once',lambda:submit('join'),'join'))
        else:
            add(p,label('WPA2 Personal   ·   Saved on this phone after connecting','small'))
            h=box();add(p,h);add(h,entry,True)
            show=button('Show',lambda:(entry.set_visibility(not entry.get_visibility()),show.set_label('Hide' if entry.get_visibility() else 'Show')))
            add(h,show)
            connect=button('Connect',lambda:submit('join'),'join')
            add(p,connect)
            def validate(*_):
                n=len(entry.get_text().encode())
                connect.set_sensitive((not n and saved) or 8<=n<=64)
            validate();entry.connect('changed',validate)
            entry.connect('activate',lambda *_:connect.clicked() if connect.get_sensitive() else None)
            entry.connect('button-press-event',lambda *_:keyboard(True))
        p.show_all();stack.set_visible_child(p)
        if f and sec=='WPA2':
            entry.grab_focus()
            if not saved:keyboard()
    win.connect('delete-event',lambda *_:keyboard(False) if stack.get_visible_child()!=home else False)
    win.show_all();request({'op':'scan'})
app=G.Application(application_id='org.togari.Wireless')
app.connect('activate',start);app.run(None)
