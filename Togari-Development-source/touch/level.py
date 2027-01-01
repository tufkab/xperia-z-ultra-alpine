# Keep PulseAudio IPC off the GTK thread. At most one action in flight.
import os,re,subprocess,threading
from gi.repository import GLib
def pactl(*args):
    return subprocess.check_output(['/usr/bin/pactl',*args],text=True,stdin=subprocess.DEVNULL,
        timeout=1.4,stderr=subprocess.DEVNULL,env={**os.environ,'LC_ALL':'C'}).strip()
def control(action):
    sink=pactl('get-default-sink')
    if not re.fullmatch(r'[A-Za-z0-9._-]+',sink):raise ValueError()
    def get():
        m=re.search(r'(\d+)%',pactl('get-sink-volume',sink))
        if not m:raise ValueError()
        return int(m[1])
    volume=get()
    if action==0:pactl('set-sink-mute',sink,'toggle')
    elif action:
        if action not in (-5,5):raise ValueError()
        target=max(0,min(130,volume+action))
        if target!=volume and not (action>0 and volume>130):
            pactl('set-sink-volume',sink,str(target)+'%')
            volume=get()
    muted=pactl('get-sink-mute',sink).endswith('yes')
    return volume,muted

class Level:
    def __init__(self,display):
        self.display=display
        self.busy=False
    def request(self,action=None):
        if self.busy:return
        self.busy=True
        self.display(None,False,True)
        def worker():
            try:
                value,muted=control(action)
                result=(value,muted)
            except (OSError,subprocess.SubprocessError,ValueError):
                result=(None,False)
            GLib.idle_add(self.done,*result)
        threading.Thread(target=worker,daemon=True).start()
    def done(self,value,muted):
        self.busy=False
        self.display(value,muted,False)
        return False
