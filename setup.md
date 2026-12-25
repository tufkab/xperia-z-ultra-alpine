# Setup and startup

[Project overview](README.md) · [Recovery](recovery.md)

## Starting the demonstrated microSD configuration

**Internal installation in progress.** The separate installation thread reports Alpine on reformatted Android userdata. Formatting is destructive and is not a step in the microSD procedure below. The internal boot image is still being built. A temporary RAM test with the card removed is planned. The following steps describe the earlier test configuration only.

These steps assume a C6806 already prepared with the tested Linux boot image and matching microSD. A stock phone and an arbitrary ext4 card do not meet those conditions.

1. Start with the phone off and the prepared card inserted. Press Power normally. The reported cold start used battery power alone.
2. Allow a few minutes for the test pattern to give way to Xfce. The pattern appears before the desktop package has finished loading.
3. Tap the menu to check input. If the pattern persists, check the card and package through the paired diagnostic console as described in [Recovery](recovery.md). Decline any prompt to format the card.
4. Export anything worth keeping and check the external copy before shutting down. The earlier USB viewer had a tested export helper. An equivalent export workflow for this startup configuration remains unverified.
5. Use an orderly shutdown and wait until the phone is off before removing media. USB power was associated with a restart after shutdown. Disconnecting USB alone does not normally shut the phone down.

## What the loader expects

The test used a nominal 128 GB card with an ext4 first partition labeled `TOGARIROOT`. The file `/togari-desktop.tar` sits at the root of that filesystem. The loader checks the removable slot, capacity and volume identity. Matching the label alone is insufficient.

The loader mounts ext4 with `ro,noload,nodev,nosuid,noexec`, avoiding journal replay. It checks the archive size, copies the file to tmpfs, unmounts the card and checks the RAM copy against the expected SHA-256 before running the desktop setup. The reported archive was 125,429,760 bytes. The session contained 199 packages.

The card controller used **20 MHz, one data line and 3.3 V**. At 200 MHz SDR104, command and data timeouts occurred during the writable mount. At the reduced speed the filesystem passed read-only checks before and after staging, and the archive matched after remount. Large writes had still stalled in earlier testing. Keep a separate copy of important data.

## Build record for developers

The tested port used the `msm8974-mainline/linux` tree at `v6.13.2-msm8974`. An Alpine arm64 build environment used Clang 19.1.7 with `ARCH=arm` and `LLVM=1` for the 32-bit target.

1. The reports give the patch order as `Togari-6.13.2.patch` followed by `Togari-SD-additions.patch`, with `Togari-6.13.2.config`. The local overlay build is a separate way to supply the driver sources. Avoid applying both the overlay and equivalent patch changes.
2. The first patch covers display, touch and backlight work. The second changes the removable controller configuration and signed current measurement. The tested SD package reused the display kernel binary with updated device trees and separate measurement modules.
3. The packer used an Android boot header, Qualcomm QCDT v2 entries and a paired initial RAM filesystem. Local checks covered the header, payloads, both device trees and RAM archive. The desktop archive was assembled separately.
4. Temporary Fastboot sessions exercised the display and card paths before the installed start. For the USB-fed desktop the host had to remain connected through transfer. For the SD-fed desktop the card supplied that payload.

The [source inventory](artifacts.md) identifies missing release inputs. A clean build on another host, independent pairing and a generic card preparation procedure have yet to be demonstrated. The build record alone cannot reproduce a working kit.
