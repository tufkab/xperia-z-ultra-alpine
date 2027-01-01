"""Exercise user preferences and rollback without connecting to the Xperia."""
from pathlib import Path as P
import tempfile,os,subprocess,shutil
base=P(__file__).resolve().parent
with tempfile.TemporaryDirectory() as name:
 d=P(name)
 env={**os.environ,'HOME':name,'XDG_RUNTIME_DIR':name,'PATH':name+':'+os.environ['PATH']}
 for cmd,source in [('xfconf-query','''#!/bin/sh
set -eu
f="$HOME/$2-$(basename "$4")"
shift 4
if test "$#" = 0;then cat "$f"
elif test "$1" = -r;then unlink "$f"
else while test "$1" != -s;do shift;done; echo "$2" > "$f";fi
'''),('gsettings','''#!/bin/sh
if test "$1" = get;then cat "$HOME/$2";else echo "$4" > "$HOME/$2";fi
''')]:
  f=d/cmd;f.write_text(source);f.chmod(0o755)
 files={}
 for line in (base/'settings').read_text().split("<<'END'\n")[1].split('\nEND')[0].splitlines():
  c,p,v=line.split('|')
  f=d/('org.onboard.window.'+p if c=='g' else c+'-'+P(p).name)
  f.write_text('prior\n')
  files[f]=v
 def call(*args):subprocess.run(['sh',base/'settings',*args],env=env,check=True)
 call();call()
 assert all(f.read_text().strip()==v for f,v in files.items())
 call('restore')
 assert all(f.read_text().strip()=='prior' for f in files)
 assert not (d/'thunar-misc-single-click').exists() and not (d/'.config/togari-touch/started').exists()
 custom=d/'.config/gtk-3.0/gtk.css'
 custom.write_text('user file')
 call();call('restore')
 assert custom.read_text()=='user file'
 print('PASS double apply, restore, preserve existing GTK CSS')
