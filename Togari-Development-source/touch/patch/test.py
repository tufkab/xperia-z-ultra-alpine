import sys,types,time,subprocess,threading,queue
q=queue.Queue()
sys.modules['gi.repository']=types.SimpleNamespace(GLib=types.SimpleNamespace(idle_add=lambda *a:q.put(a)))
import level
calls=[]
vol=130
muted=False
def test(command,name=None,v=None):
 global vol,muted
 calls.append(command)
 if command=='get-default-sink':return 'togari_speaker'
 assert name=='togari_speaker'
 if command=='get-sink-volume':return f'Volume: front-left: 85196 / {vol}%'
 if command=='set-sink-volume':vol=int(v[:-1])
 if command=='set-sink-mute':muted=not muted
 if command=='get-sink-mute':return 'Mute: '+('yes' if muted else 'no')
level.pactl=test
assert level.control(None)==(130,False)
assert level.control(5)==(130,False)
assert not any(x.startswith('set') for x in calls)
assert level.control(-5)==(125,False)
assert level.control(0)==(125,True)
assert level.control(5)==(130,True)
def unavailable(*args):
 time.sleep(.15)
 raise subprocess.TimeoutExpired('pactl',1.4)
level.pactl=unavailable
log=[]
c=level.Level(lambda *args:log.append(args))
start=time.monotonic()
for i in range(30):c.request(-5)
assert time.monotonic()-start<.12
f,*a=q.get(timeout=2)
f(*a)
assert log==[(None,False,True),(None,False,False)] and not c.busy
level.pactl=test
c.request()
f,*a=q.get(timeout=2)
f(*a)
assert log[-1]==(130,True,False)
print('PASS read without writes, volume limits, mute, 30 rapid taps, timeout and recovery')
