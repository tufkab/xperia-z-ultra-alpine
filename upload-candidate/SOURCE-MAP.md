# Xperia development sources

**All 11 source revisions are unverified candidates.** The project reports describe working features on one prepared handset. No comparison establishes that these files produced the tested binaries. This collection cannot build or install a complete system.

## File manifest

The paths below are relative to this folder. “Unknown” means redistribution permission has not been established. Keep all original copyright and license notices. No collection-wide license is asserted.

| File | Purpose | License evidence |
| --- | --- | --- |
| [wifi-selector/ui.py](wifi-selector/ui.py) | GTK network chooser | Unknown |
| [wifi-selector/service.py](wifi-selector/service.py) | Privileged local connection service | Unknown |
| [wifi-selector/wifi.desktop](wifi-selector/wifi.desktop) | Xfce application entry | Unknown |
| [venus-kernel/core.c](venus-kernel/core.c) | Decoder clocks and bandwidth | GPL-2.0-only · Linux Foundation and Linaro |
| [venus-kernel/msm8974.c](venus-kernel/msm8974.c) | Video interconnect route | GPL-2.0 · Brian Masney, Linux Foundation and Linaro |
| [venus-kernel/togari-iommu.c](venus-kernel/togari-iommu.c) | Qualcomm IOMMU startup control | GPL-2.0-only · ARM Limited and Red Hat |
| [venus-kernel/video.dtsi](venus-kernel/video.dtsi) | Decoder device-tree fragment | Unknown |
| [togari-video/player.py](togari-video/player.py) | Local video player | Unknown |
| [togari-video/venus.desktop](togari-video/venus.desktop) | Player launcher | Unknown |
| [togari-remote-mac/main.swift](togari-remote-mac/main.swift) | Mac input window and controls | Unknown |
| [togari-remote-mac/icon.swift](togari-remote-mac/icon.swift) | AppKit icon drawing source | Unknown |
| `SOURCE-MAP.md` | This source map and manifest | No additional grant |

## What each component needs

**Wi-Fi selector.** The desktop uses Python 3, PyGObject, GTK 3, Xfce and a session bus. Onboard supports touch entry. The local service relies on the base wireless services, wpa_supplicant and DHCP. A live join was reported. A startup socket check cannot verify panel use after reboot. A portable installation still needs account and socket permissions, service ordering, a panel launcher and a fresh connection test.

**Venus kernel.** The project credits Dmitry Baryshkov's MSM8974 IOMMU series. These files depend on an already modified ARM kernel, compatible board definitions, a reserved memory region and matching media modules. A rebuild needs the exact base and patch order, configuration, boot packaging, a generic startup service and decoder access rules. The original startup and deployment helpers are withheld.

**Togari Video.** The player uses Python 3, PyGObject, GTK 3, X11, GLX, GStreamer, V4L2 H.264 decoding and PulseAudio. A one-minute RAM trial rendered 1,800 frames. Later tool output in the main Xperia Codex chat recorded automatic startup after reboot, 300 frames with AAC and a separate 150-frame match to a software reference. Repeating this requires the correct plugins, a documented test clip and independent playback and comparison checks. Other codecs and browser acceleration remain unverified.

**Togari Remote.** The Mac front end uses Swift, AppKit, CoreGraphics and a separate Python USB bridge. The phone receiver depends on a desktop X11 session and XTEST. The report describes input tests on the phone. Those tests do not establish a complete Mac build. The bridge, receiver and deployment tools are withheld. A reader still needs portable session setup, app packaging and signing instructions, and end-to-end tests of input, focus changes and disconnect recovery.
