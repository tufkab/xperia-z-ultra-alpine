"""Local, explicit CDC ACM port. Only send events after a confirmed session."""
import os, sys, time, select, termios, tty, fcntl, secrets, signal, re, resource, stat

def receive(fd, deadline):
    data = bytearray()
    while len(data) < 40:
        remaining = deadline-time.monotonic()
        if remaining <= 0 or not select.select([fd], [], [], remaining)[0]:
            raise TimeoutError()
        b = os.read(fd, 1)
        if not b:
            raise EOFError()
        if b == b'\n':
            return bytes(data)
        data.extend(b)
    raise ValueError()

def send(fd, data):
    if os.write(fd, data) != len(data):
        raise IOError()

def session(fd, events, report, pin):
    if receive(fd,time.monotonic()+35)!=b'TOGARI-PAD-2':
        raise ValueError()
    report('CODE '+pin)
    send(fd,b'OFFER '+pin.encode()+b'\n')
    if receive(fd,time.monotonic()+23)!=b'ACCEPT':
        raise ValueError()
    send(fd,b'BEGIN\n')
    if receive(fd,time.monotonic()+3)!=b'READY':
        raise ValueError()
    try:
        report('READY')
        beat=0
        deadline=time.monotonic()+4
        while time.monotonic()<deadline:
            if time.monotonic()>=beat:
                send(fd,b'#P 0 0\n')
                beat=time.monotonic()+.65
            ready=select.select([events,fd],[],[],.2)[0]
            if fd in ready:
                if receive(fd,deadline)!=b'P':
                    return
                deadline=time.monotonic()+4
            if events in ready:
                data=os.read(events,2048)
                if not data:
                    return
                send(fd,data)
    finally:
        try: send(fd,b'#Q 0 0\n')
        except OSError: pass

def main(port):
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    if not re.fullmatch(r'/dev/cu\.usbmodem[A-Za-z0-9_.-]+',port):
        raise ValueError()
    fd=os.open(port,os.O_RDWR|os.O_NOCTTY|os.O_NONBLOCK|os.O_NOFOLLOW)
    try:
        if not stat.S_ISCHR(os.fstat(fd).st_mode) or not os.isatty(fd):
            raise ValueError()
        fcntl.ioctl(fd,termios.TIOCEXCL)
        prev=termios.tcgetattr(fd)
        try:
            tty.setraw(fd,termios.TCSANOW)
            termios.tcflush(fd,termios.TCIOFLUSH)
            session(fd,0,lambda msg:print(msg,flush=True),f'{secrets.randbelow(1000000):06d}')
        finally:
            termios.tcsetattr(fd,termios.TCSANOW,prev)
    finally:
        os.close(fd)
if __name__=='__main__':
    try: main(sys.argv[1])
    except PermissionError: print('ACCESS')
    except (ValueError,IndexError,OSError,EOFError,termios.error): print('OFFLINE')
