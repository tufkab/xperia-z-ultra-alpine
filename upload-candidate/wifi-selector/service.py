#!/usr/bin/python3 -IB
"""Local Wi-Fi operations for the Xfce user. No credentials in arguments or logs."""
import fcntl,hashlib,json,os,re,socket,struct,time,tempfile,contextlib,resource
from pathlib import Path
CONF=Path('/etc/wpa_supplicant/togari.conf')
SOCK='/run/togari-net.sock'
HEADER='ctrl_interface=/run/wpa_supplicant\nupdate_config=0\n'
def profiles():
    text=CONF.read_text()
    result={}
    blocks=re.findall(r'network=\{([^}]+)\}',text)
    if re.sub(r'network=\{[^}]+\}\s*','',text).strip()!=HEADER.strip():
        raise ValueError()
    for block in blocks:
        f=dict(line.strip().split('=',1) for line in block.splitlines() if line.strip())
        if set(f)-{'ssid','key_mgmt','psk','proto','priority'} or f.get('key_mgmt')!='WPA-PSK' or f.get('proto')!='RSN' or not re.fullmatch('[a-fA-F0-9]{64}',f['psk']):raise ValueError()
        result[bytes.fromhex(f['ssid'])]=f['psk']
    if len(result)!=len(blocks):raise ValueError()
    return result
def persist(saved):
    text=HEADER
    for i,(name,key) in enumerate(saved.items()):
        text+='network={\n    ssid='+name.hex()+'\n    key_mgmt=WPA-PSK\n    proto=RSN\n    psk='+key+'\n    priority='+str(len(saved)-i)+'\n}\n'
    with tempfile.NamedTemporaryFile('w',dir=CONF.parent,delete=False) as f:
        f.write(text);f.flush();os.fsync(f.fileno())
    try:os.replace(f.name,CONF)
    finally:
        with contextlib.suppress(FileNotFoundError):os.unlink(f.name)
def ctrl(cmd):
    with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as c:
        c.settimeout(4)
        here='/run/togari-wpa-ui-'+os.urandom(6).hex()
        c.bind(here)
        try:
            c.connect('/run/wpa_supplicant/wlan0')
            c.send(cmd.encode('ascii'))
            return c.recv(65535).decode('ascii',errors='replace').rstrip('\n')
        finally:os.unlink(here)
def ok(cmd):
    if ctrl(cmd)!='OK':raise RuntimeError()
def unescape(s):
    return re.sub(rb'\\(x[\da-fA-F]{2}|[\\"nret])',lambda m:bytes.fromhex(m[1][1:].decode()) if m[1].startswith(b'x') else {b'n':b'\n',b'r':b'\r',b't':b'\t',b'e':b'\x1b'}.get(m[1],m[1]),s.encode())
def status():
    st=dict(l.split('=',1) for l in ctrl('STATUS').splitlines() if '=' in l)
    return (unescape(st.get('ssid','')),st.get('ip_address','')) if st.get('wpa_state')=='COMPLETED' else (b'','')
def scan():
    seen={}
    for row in ctrl('SCAN_RESULTS').splitlines()[1:]:
        try:
            mac,freq,power,flags,ssid=row.split('\t',4)
            raw=unescape(ssid)
            if not 1<=len(raw)<=32 or not raw.decode().isprintable():continue
            sec='WPA2' if re.search(r'\[(WPA2|RSN)-[^\]]*PSK',flags) else ('Open' if not re.search('WPA|WEP|RSN|SAE|OWE|DPP|EAP|PRIVACY',flags) and '[ESS]' in flags else 'Unsupported')
            item=(int(power),int(freq))
            if (raw,sec) not in seen or seen[raw,sec]<item:seen[raw,sec]=item
        except (ValueError,UnicodeError):continue
    return seen
def summary(refresh):
    if refresh:
        ctrl('SCAN');time.sleep(3)
    saved=profiles()
    current,ip=status()
    rows=[]
    for (raw,sec),(power,freq) in scan().items():
        rows.append([raw.decode(),sec,power,freq,raw in saved and sec=='WPA2',raw==current and (sec=='WPA2')==(raw in saved)])
    rows.sort(key=lambda r:(not r[5],not r[4],-r[2]))
    return dict(rows=rows,active=current.decode(errors='replace'),address=ip,saved=[s.decode(errors='replace') for s in saved])
def recover():
    ok('RECONFIGURE')
    ctrl('ENABLE_NETWORK all')
    ctrl('RECONNECT')
    ctrl('REASSOCIATE')
def change(q):
    raw=q['name'].encode()
    saved=profiles()
    if q['op']=='forget':
        del saved[raw]
        persist(saved);recover()
        return 'Network forgotten'
    sec=q['security']
    if sec not in ('WPA2','Open') or (raw,sec) not in scan():return 'Scan again to find this network.'
    key=None
    if sec=='WPA2':
        pw=q.get('password','').encode()
        if not pw and raw in saved:key=saved[raw]
        elif 8<=len(pw)<=63:key=hashlib.pbkdf2_hmac('sha1',pw,raw,4096,32).hex()
        elif re.fullmatch(rb'[0-9a-fA-F]{64}',pw):key=pw.decode()
        else:return 'Use 8–63 bytes or a 64-digit hex key.'
    elif raw in saved:return 'A protected network has this name. Choose the protected listing.'
    if status()[0]==raw and status()[1] and not q.get('password'):return 'Already connected'
    finished=False
    try:
        ok('DISCONNECT')
        time.sleep(3.6)
        n=ctrl('ADD_NETWORK')
        if not n.isdigit():raise RuntimeError()
        def field(x):ok('SET_NETWORK '+n+' '+x)
        field('ssid '+raw.hex())
        field('key_mgmt '+('WPA-PSK' if key else 'NONE'))
        if key:
            field('proto RSN');field('psk '+key)
        field('priority '+str(len(saved)+1))
        ok('SELECT_NETWORK '+n)
        ctrl('RECONNECT')
        for i in range(36):
            time.sleep(1)
            name,ip=status()
            if name==raw and ip:
                if key:
                    saved.pop(raw,None)
                    persist({raw:key,**saved})
                finished=True
                return 'Connected and saved' if key else 'Connected for this session'
        return 'Could not join. Check password or signal. Previous settings restored.'
    finally:
        if not finished:recover()
        else:
            # Restore auto-join for the other saved networks without disconnecting.
            for line in ctrl('LIST_NETWORKS').splitlines()[1:]:
                col=line.split('\t')
                if len(col)>=4 and col[0].isdigit() and col[0]!=n:
                    if unescape(col[1])==raw or unescape(col[1]) not in saved:ctrl('REMOVE_NETWORK '+col[0])
                    else:ctrl('ENABLE_NETWORK '+col[0])
def main():
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    os.umask(0o077)
    lock=open('/run/togari-net.lock','w')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    with contextlib.suppress(FileNotFoundError):os.unlink(SOCK)
    with socket.socket(socket.AF_UNIX) as server:
        server.bind(SOCK);os.chown(SOCK,0,1000);os.chmod(SOCK,0o660);server.listen(4)
        while True:
            s,_=server.accept()
            with s:
                s.settimeout(3)
                if struct.unpack('3i',s.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))[1]!=1000:continue
                try:
                    data=s.makefile('rb').readline(2048)
                    q=json.loads(data)
                    op=q['op']
                    if op in ('list','scan'):out=summary(op=='scan')
                    elif op in ('join','forget'):out={'message':change(q)}
                    else:raise ValueError()
                except Exception:out={'error':'Wi-Fi is unavailable. Try scanning again.'}
                finally:data=q=None
                with contextlib.suppress(OSError):s.sendall(json.dumps(out).encode()+b'\n')
if __name__=='__main__':main()
