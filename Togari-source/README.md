# Project Togari

A Sony Xperia Z Ultra C6806 running Alpine Linux and Xfce on its Snapdragon 800. Press Power and the desktop starts from internal storage. The microSD slot stays free.

![The Xperia’s Xfce desktop in landscape with the running kernel, root partition and audio devices](docs/xfce.png)

The screenshot comes from the phone. A terminal shows the live kernel, storage, PulseAudio devices and Bluetooth state.

## What works on the test handset

| Subsystem | Observed behavior |
| --- | --- |
| Boot | Linux 6.13.2-togari3, Alpine 3.22.8 armv7 and Xfce start from eMMC with no cable or card |
| Display and touch | 1920 × 1080 landscape and 1080 × 1920 portrait, aligned touch and even backlight |
| Motion and power | BMA255 rotation, Power button sleep and wake, USB charging observed |
| Desktop | Onboard keyboard, Firefox ESR and a local Xvnc session feeding the LCD |
| Wi-Fi | Association, DHCP and reconnection after sleep |
| Bluetooth | BlueZ, Blueman and discovery with Wi-Fi connected. Wireless audio and pairing need a peer test |
| Built-in audio | WCD9320 speaker and mic, 48 kHz through ALSA and PulseAudio. Both suspend at idle |

See the [hardware test record](docs/validation.md) for evidence and limits.

## Scope

This is a development snapshot for one C6806. It contains [kernel changes](kernel/), the [audio driver](audio/), [desktop and power code](ux/), [startup examples](services/) and [test tools](tools/). Start with the [build notes](docs/build.md).

The phone used for testing has a custom boot image and an ext4 filesystem in its former Android userdata partition. Reproducing that installation can erase data. This snapshot provides no installer or flash command. It omits the paired USB console, device addresses, credentials, Sony firmware, root filesystem and boot images.

## Acknowledgments

Based on [msm8974-mainline Linux](https://github.com/msm8974-mainline/linux/tree/v6.13.2-msm8974), with the [Sony kernel sources](https://github.com/sonyxperiadev/kernel-copyleft/tree/14.6.A.0.xxx) as a hardware reference. The desktop uses Alpine Linux, Xfce, TigerVNC, BlueZ and PulseAudio. Retain existing source notices and SPDX identifiers. This review snapshot makes no project-wide licensing decision.
