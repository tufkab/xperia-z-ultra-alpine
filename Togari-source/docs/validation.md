# Hardware validation

One Xperia Z Ultra C6806 was tested. Other Z Ultra variants, panel revisions and battery conditions may differ.

## Display and storage

A standalone power-on reached Xfce on internal eMMC with no microSD or USB cable. The test user opened the menu by touch, rotated the device in both directions, typed in Firefox and used Power for sleep and wake. The host mapping test checks every pixel in all four orientations and holds the previous angle when flat.

The display needed Sony’s high-speed DSI timings. Correcting both WLED channels resolved a dark quadrant. The removable card bus uses one data line at up to 20 MHz after write errors at higher speed.

## Radio

The first Bluetooth scan found 24 devices. A second found 23 with the desktop manager running and Wi-Fi associated. BlueZ registered Audio Source and Audio Sink and kept the phone undiscoverable. No headset or speaker was available for pairing or A2DP playback. Headset microphone transport remains unverified. The SMD driver handles command and ACL packets.

## Audio

A listener confirmed a rising and falling sweep from the built-in loudspeaker. A separate one-second rising sweep was measured by the handset mic during a three-second capture in RAM. The test retained numerical summaries only.

| Frequency | Direct ALSA peak time | PulseAudio peak time |
| --- | ---: | ---: |
| 550 Hz | 520 ms | 960 ms |
| 1,250 Hz | 980 ms | 1,420 ms |
| 1,850 Hz | 1,380 ms | 1,820 ms |

These are times within each capture. They establish the order of the sweep. They do not measure calibrated latency or frequency response. Both paths handled 144,000 mono samples at 48 kHz. The driver mixes stereo playback into the single speaker.

One development run logged a SLIMbus power release warning. Two later playback cycles after suspend completed cleanly. On a subsequent reboot an active firmware clock prevented setup. The driver now requests and releases that clock through RPM, verifies it has stopped and only then configures the divider. A fresh reboot confirmed automatic startup, silent playback, closed PCM devices and zero active audio clock users.

## Repeatable checks

Run `python3 ux/test-mapping.py` from the project root with a C compiler. On an already configured phone, use `pactl list short sinks`, `pactl list short sources` and `bluetoothctl show` to inspect local state. Keep addresses private when sharing logs.

The optional `python3 tools/acoustic.py pa` test plays a sweep and samples the microphone. Run it only with permission in a quiet space, away from ears, with the built-in speaker selected and volume low. It prints metrics locally. Look for `PASS acoustic sweep`. The direct ALSA variant without `pa` bypasses desktop volume controls.

Long playback, wired headsets, cameras, cellular calls, GPS and deep sleep have no acceptance results in this snapshot.
