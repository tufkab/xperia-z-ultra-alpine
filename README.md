# Alpine Linux on the Sony Xperia Z Ultra

**C6806 · Togari · ARMv7 · Progress snapshot**

One Xperia Z Ultra reached an interactive Xfce desktop on its own screen after a battery-only power-on. **The prepared microSD card was present and supplied Alpine.** The phone needed no computer for that start. Booting a complete Alpine system from internal storage alone remains unverified.

This snapshot combines the 24–25 December 2026 reports with a later update from the installation thread. It describes specific checkpoints and does not independently establish the handset’s current partition contents. This draft contains documentation only. It provides no installer or ready-to-boot image.

## Internal installation in progress

The installation thread reports that Android userdata was reformatted as ext4 and passed five filesystem checks. Alpine 3.22.8 and 199 packages were installed there. The startup scripts and display program passed readback checks. About 11 GiB remained free.

The boot image for this installation is being built. A temporary RAM test with the microSD removed is planned. **Card-free startup, persistence across reboot and Android rollback remain unverified.**

## Where the system ran during the demonstrated microSD start

| Location | Role in the demonstrated startup |
| --- | --- |
| Internal boot partition | Starts Linux 6.13.2-togari3 and the initial RAM filesystem with its card loader. |
| Removable microSD | Supplies a checked archive containing the Alpine 3.22.8 desktop environment. |
| RAM | Holds the unpacked desktop, applications, files and settings. Changes disappear at shutdown. |

Once the desktop was running, both storage devices were read-only and unmounted. Removing the card before startup does **not** select Android. Save important work outside the RAM session before powering off.

## What worked

- The 1080 × 1920 LCD displayed Xfce with even backlighting. A tap opened the desktop menu.
- The loader read the archive from the card and checked it before starting the desktop. A separate temporary boot also reached Xfce after USB was disconnected during loading.
- The battery accepted charge in a short test on a computer USB port. Full-cycle and wall-charger behavior remain open questions.

## Read next

- [Setup and startup](setup.md) explains the tested configuration, the boot sequence and what a new build would require.
- [Evidence and limitations](verification.md) distinguishes the early probes, desktop tests and outstanding work.
- [Recovery](recovery.md) covers temporary rescue, the earlier Android repair and the limits of rollback evidence.
- [Artifact inventory](artifacts.md) maps source candidates to relative project paths and records release gaps.

The results apply to one C6806 and its panel configuration. Other variants, reliable writable storage and everyday phone functions have no demonstrated support here.
