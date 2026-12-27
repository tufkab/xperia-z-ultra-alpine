"""No serial access, real X server or actual input events."""
import os,sys,subprocess,socket,threading,time
from src.bridge import session,receive
def launch():
    a,b=socket.socketpair()
    child=subprocess.Popen(['build/fake'],pass_fds=(b.fileno(),),env={'MOCK_FD':str(b.fileno())},stdout=subprocess.PIPE)
    b.close()
    return child,a
def line(s):
    return receive(s.fileno(),time.monotonic()+2)
def ready(s):
    assert line(s)==b'TOGARI-PAD-2'
    s.sendall(b'OFFER 012345\n')
    assert line(s)==b'ACCEPT'
    s.sendall(b'BEGIN\n')
    assert line(s)==b'READY'
def done(child,s):
    result=child.communicate(timeout=6)[0];s.close()
    return result
subprocess.run(['clang','-O1','-Wall','-Werror','-DMOCK','src/receiver.c','-o','build/fake'],check=True)
c,s=launch()
r,w=os.pipe();out=[]
def report(x):
    out.append(x)
    if x=='READY':
        os.write(w,b'#K 32 1\n#K 32 0\n#M 90 -5\n#B 1 1\n#B 1 0\n#B 4 1\n#B 4 0\n#R 0 0\n')
        os.close(w)
session(s.fileno(),r,report,'012345')
os.close(r)
assert out==['CODE 012345','READY'] and done(c,s)==b'K 33 1\nK 33 0\nM 90 -5\nB 1 1\nB 1 0\nB 4 1\nB 4 0\n'
print('PASS simulated bridge, keys, movement, click, scroll, EOF')
for request in (b'OFFER 111111\n',b'#M 1 2\n',b'OFFER 12345x\n',b'x'*41):
    c,s=launch();assert line(s)==b'TOGARI-PAD-2'
    s.sendall(request)
    assert done(c,s)==b'' and c.returncode==1
print('PASS denied, premature input, invalid code, oversized request')
for junk in (b'#R 0 0\n#Q 0 0\n',b'#M 9999 3\n',b'#K 0 1\n',b'#B 8 1\n',b'bad\n',b'',None):
    c,s=launch();ready(s);s.sendall(b'#K 32 1\n#K 32 1\n#B 2 1\n')
    if junk is None:s.shutdown(socket.SHUT_WR)
    else:s.sendall(junk)
    start=time.monotonic()
    assert done(c,s)==b'K 33 1\nB 2 1\nK 33 0\nB 2 0\n'
    if junk==b'':assert 3<time.monotonic()-start<5
print('PASS release, bounds, bad frame, missed heartbeat and disconnect cleanup')
