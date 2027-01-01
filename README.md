# Alpine Linux on the Sony Xperia Z Ultra

**C6806 · Togari · ARMv7 · Progress snapshot, 26 December 2026**

Disclaimer: The entire project was vibe-coded.

One Xperia Z Ultra cold-started Alpine 3.22.8 and Xfce from internal eMMC on battery alone, with the microSD removed. A test file survived a reboot with the same checksum. A later installed build ran the desktop on the Adreno 330 GPU. Both cameras also produced live previews in a **temporary RAM session**.

This is a collection of development sources and hardware test results. There is no installer, bootable distribution image or independently reproduced build. The installation replaced Android userdata. Restoring the original boot partition alone cannot recover that data.

## Which configuration was tested?

| Configuration | Result |
| --- | --- |
| Earlier microSD startup | The internal boot partition supplied Linux and the loader. The card supplied a desktop archive. Xfce ran in RAM and lost session changes at shutdown. |
| Internal Alpine installation | Linux mounted the reformatted userdata partition read-write as the root filesystem. Xfce started with no card or cable. The first desktop used local Xvnc. |
| Installed graphics upgrade | Xorg, Glamor and Mesa Freedreno rendered the 1920 × 1080 desktop on FD330. Xvnc remained available as a fallback. |
| Temporary camera and video trials | Both cameras produced live previews in RAM. A separate temporary Venus trial played a one-minute H.264 clip while the earlier Adreno installation remained in place. |
| Later installed Venus test | Tool output from the main Xperia Codex chat showed automatic Venus startup after a boot update and reboot. The player rendered 300 frames of 1080p H.264 with AAC. A separate comparison matched all 150 hardware-decoded frames to the software reference. |
| Installed PRIME and Krait test | The opt-in Firefox launcher opened YouTube, then played a muted local 1080p60 pattern. Firefox painted 47.84 fps over 32 seconds with 372 drops and one recovered GPU lockup. Guarded CPU scaling started automatically. |
| Togari Touch session | A per-user Xfce launcher added edge gestures and an Onboard keyboard adjustment. Simulated presses passed after the adjustment. A fresh login with the final files remains unverified. |

The reports cover different builds of one handset. A result on an earlier build does not certify every later configuration or another panel revision.

## Explore the project

- [Setup and build limits](setup.md) explains the storage layout, startup behavior and component dependencies.
- [Hardware evidence](verification.md) separates installed checks, RAM trials and open questions.
- [Venus playback results](venus-trial.md) separates the two video tests. [Owner prerequisites](owner-prerequisites.md) lists what a person still needs to rebuild the system.
- [Firefox and PRIME](prime-video.md) distinguishes the local player, classic profile and accelerated browser. [Krait scaling](krait-scaling.md) covers the hardware limits and earlier failures.
- [Togari Touch](touch-ui.md) describes the gestures, keyboard changes and session checks.
- [Touch and video development tools](Togari-Development-source/README.md) include experimental source and tests. The keyboard fallback is untested.
- [Recovery](recovery.md) explains the rescue options and why Android rollback remains unverified.
- [Source inventory and licensing](artifacts.md) lists the archives, checksums, provenance and exclusions.
- [Later source candidates](upload-candidate/SOURCE-MAP.md) and [camera candidates](camera-upload-candidate/MANIFEST.md) are unverified and do not provide a complete rebuild.
- [Boot and rootfs candidates](boot-rootfs-candidates/SOURCE-MAP.md) are unverified and do not provide a complete installation.
- [Experimental SD source handoff](Togari-SD-Source-PUBLICATION/README.md) is source only and requires external inputs and host-assisted Fastboot at each startup. Its images have not been handset-tested or installed on a second device; do not flash.

Start with the [base source](Togari-source/README.md) for kernel patches 0001–0004, the original display path, audio and service examples. The [Adreno addendum](Togari-Adreno-source/README.md) builds on it with patches 0005–0007 and the Xorg input helper. The base README describes the earlier Xvnc configuration.
