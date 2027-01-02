# Togari touch and video development tools

Disclaimer: The entire project was vibe-coded.

**Experimental source only. Do not flash. A second-device installation remains unverified and is not documented in the records reviewed here.** These files do not install Alpine or reproduce a complete build. The exact revisions used in earlier hardware tests remain unverified.

## Touch helpers

The [earlier touch interface](../touch-ui.md) describes a different installation. This **untested source revision** includes the [X11 shell](touch/shell.py), launcher, shortcut and mixer helpers. The shell looks up installed theme and application icons and falls back to short labels. It omits the earlier drawings and custom icon colors. The [ten file checksums](touch/files.sha256) are relative to the touch directory and exclude four historical tests.

**Do not run these files on a live desktop.** The helpers assume a per-user layout under `~/.local/lib/togari-touch`. `activate` writes application, mixer and autostart entries. Its desktop commands assume paths without spaces or special characters. `togari-touch` can apply settings before the shell starts. Switching back to Classic desktop can leave shortcuts behind. The shell can replay input, close windows and request restart or shutdown through a separate power helper.

The shell expects Python 3, PyGObject, GTK 3, GdkPixbuf, Wnck, X11 with XTest, Xfce, a session bus and PulseAudio tools. The shortcuts also depend on existing applications and device-specific rotation and power helpers. The historical tests do not verify this revision, login behavior, restoration or physical gestures.

**The keyboard fallback is untested.** The [toggle](touch/keyboard-toggle) requests a visibility change over D-Bus when Onboard already owns its bus name. Otherwise it starts the system launcher directly. The former Python wrapper and its slow-Space adjustment are absent. The four-tap test requires an already running keyboard and cannot establish cold-start behavior.

The settings helper changes Xfce and Onboard preferences and can link a GTK stylesheet. It assumes particular panel and plugin numbers. The keyboard test sends synthetic input to an X11 session. Review these files before using a disposable desktop. The mock sound test expects the parent touch directory on the Python import path.

## Media and performance

| Files | Use and limits |
|---|---|
| `firefox/cc` and `firefox/config` | ARM musl compiler wrapper and configure options. They expect a separate Zig toolchain and unpacked FFmpeg 6.1.2 source. The modified codec and its complete build sequence are absent. |
| `speed/permanent/` | Three launcher files from the [accelerated video experiment](../prime-video.md). They assume UID 1000, a FIFO service, compatible Venus device access, a private codec build, preferences and an installed icon. The player writes a dedicated Firefox profile and opens YouTube. The supporting service and installer are absent. |
| `speed/color/`, `speed/steady/` and `speed/zero/` | Color calculations, observation checks and frame-counter readers. The original logs and browser state are excluded. |
| `speed/clock.c` and `speed/all.c` | Serial and parallel ARM cycle probes using Linux performance counters. They do not implement [Krait scaling](../krait-scaling.md). |

On one prepared internal installation, the browser painted 47.84 frames per second over a 32-second local 1080p60 trial, with 372 dropped frames and a recovered GPU lockup. That result belongs to the earlier installation. This subset includes neither kernel nor FFmpeg patches, images, firmware or recovery material.

See [credits and distribution scope](NOTICES.md).
