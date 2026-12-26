from packages import *
apps='busybox-binsh ssl_client tigervnc xfce4-session xfce4-panel xfce4-settings xfwm4 xfdesktop xfce4-terminal thunar mousepad xfce4-appfinder xfce4-screenshooter xfce4-taskmanager dbus-x11 adwaita-icon-theme xauth xdotool xwininfo xdpyinfo xprop xrandr xwd xterm font-dejavu font-cursor-misc font-misc-misc tzdata xsetroot htop socat'.split()
pkgs=closure(apps.copy())
print(len(pkgs),'packages',sum(int(index[n]['S']) for n in pkgs)//1048576,'MB',sum(int(index[n]['I']) for n in pkgs)//1048576,'MB installed')
if 'fetch' in sys.argv:
 with concurrent.futures.ThreadPoolExecutor(8) as ex:
  paths=list(ex.map(get,pkgs))
  a=get('novnc')
  with tar(split(split(split(a.read_bytes())[1])[1])[0]) as t:
   print([i.name for i in t if i.name.endswith('rfb.js')])
 P('paths').write_text('\n'.join(map(str,paths))+'\n')
 print('Verified',len(paths),'packages and noVNC')
