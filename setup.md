# Setup and build limits

[Project overview](README.md) · [Hardware evidence](verification.md) · [Recovery](recovery.md)

## Installed configuration on the test handset

These notes describe an already prepared C6806. A stock phone cannot use these steps to install Alpine. Formatting the former Android userdata partition replaced the apps and user data there. The project provides no partitioning or flashing procedure.

1. The installed handset started with Power alone, without a USB cable or microSD. The initial RAM filesystem checked the internal device, geometry, partition name and filesystem identity before mounting the existing ext4 root read-write. A failed storage check led to a diagnostic RAM console.
2. The loader switched to Alpine on eMMC. The desktop account logged in automatically. Files in the home directory could persist while temporary files under `/tmp` and `/run` remained in RAM.
3. The touch build added Onboard, Firefox ESR, accelerometer rotation and Power-button suspend-to-idle. Sleep did not lock the session. The later graphics build used local Xorg with a dedicated touch helper. A tap acts as a pointer click.
4. Save work before shutdown or restart. USB power may trigger a restart after shutdown. Normal cable removal does not power off the phone.

## Building the development components

The [base build notes](Togari-source/docs/build.md) target `msm8974-mainline/linux` at `v6.13.2-msm8974`. The development environment used Alpine arm64, Clang 19.1.7, `ARCH=arm` and `LLVM=1` for the ARMv7 target. Work in a disposable kernel checkout. Some module steps replace symbol files.

- **Base system.** Patches 0001–0004 cover display and touch, SD and current measurement, Wi-Fi and MDP5 resume. Generate the panel header locally from a matching stock Novatek device tree. The radio fragment deliberately omits hardware addresses. Keep provisioned fragments and credentials private.
- **Desktop and audio.** The base client connects to a local Xvnc Unix socket. The service examples assume particular module paths, a desktop account, D-Bus, helper programs and matching DSP services. They require integration into an existing root filesystem.
- **Accelerated desktop.** Follow the [GPU notes](Togari-Adreno-source/README.md) after the base patches. Apply 0005–0007 in order, use the GPU configuration and fragment, and rebuild the kernel, device tree and all modules together. The release string alone cannot establish module compatibility. Xorg requires the dedicated input helper, local authorization and correct device permissions.

The build depends on independently supplied device firmware, calibration and panel inputs. Boot packaging, root filesystem construction, private console pairing, provisioning and full service integration remain outside the bundles. The complete sequence has not been replayed from the staged sources.

## Earlier microSD configuration

The following steps applied with the earlier SD loader image or its paired temporary rescue equivalent. Inserting a card alone does not switch the installed eMMC system to this configuration.

These steps assume a C6806 already prepared with the tested Linux boot image and matching microSD. A stock phone and an arbitrary ext4 card do not meet those conditions.

1. Start with the phone off and the prepared card inserted. With the earlier installed SD loader, press Power normally. Temporary rescue instead requires the paired Fastboot route. The reported cold start used battery power alone.
2. Allow a few minutes for the test pattern to give way to Xfce. The pattern appears before the desktop package has finished loading.
3. Tap the menu to check input. If the pattern persists, check the card and package through the paired diagnostic console as described in [Recovery](recovery.md). Decline any prompt to format the card.
4. Export anything worth keeping and check the external copy before shutting down. The earlier USB viewer had a tested export helper. An equivalent export workflow for this startup configuration remains unverified.
5. Use an orderly shutdown and wait until the phone is off before removing media. USB power was associated with a restart after shutdown. Disconnecting USB alone does not normally shut the phone down.

## What the loader expects

The test used a nominal 128 GB card with an ext4 first partition labeled `TOGARIROOT`. The file `/togari-desktop.tar` sits at the root of that filesystem. The loader checks the removable slot, capacity and volume identity. Matching the label alone is insufficient.

The loader mounts ext4 with `ro,noload,nodev,nosuid,noexec`, avoiding journal replay. It checks the archive size, copies the file to tmpfs, unmounts the card and checks the RAM copy against the expected SHA-256 before running the desktop setup. The reported archive was 125,429,760 bytes. The session contained 199 packages.

The card controller used **20 MHz, one data line and 3.3 V**. At 200 MHz SDR104, command and data timeouts occurred during the writable mount. At the reduced speed the filesystem passed read-only checks before and after staging, and the archive matched after remount. Large writes had still stalled in earlier testing. Keep a separate copy of important data.

