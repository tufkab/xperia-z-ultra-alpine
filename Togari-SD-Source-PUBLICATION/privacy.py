"""Portable path and account markers for local artifact screening."""
from pathlib import Path
import re
def screen(data,where,vendor=False):
    low=data.lower()
    host=Path.home().name.lower().encode()
    # Reject home paths, allowing only the documented generic runtime home.
    detected=re.findall(rb'/users/[a-z0-9_.-]+/|/home/(?!owner(?:/|\x00|\s|$))[a-z0-9_.-]+/',low)
    if detected and not vendor:
        raise ValueError('Unexpected host/user path in '+where)
    for pattern in (b'/users/'+host+b'/',b'/home/'+host+b'/',b'/documents/codex/',b'/work/console/',b'pair.key',b'paired.py',
                    b'serial-id',b'@serial@',b'@digest@',b'/work/private/'):
        if pattern in low:raise ValueError('Private path or pairing marker in '+where)
    return len(detected)
