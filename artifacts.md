# Artifact inventory and release gaps

[Project overview](README.md) · [Test evidence](verification.md)

Paths below are relative to the original project root containing `outputs/` and `work/`. They identify local sources for review. Only the five Markdown pages belong to this draft. The original reports, code, images and test captures are excluded.

## Evidence map

| Topic | Report paths |
| --- | --- |
| Hardware and milestones | `outputs/Togari.md`, first native Linux boot report (`README.md`) |
| Android repair and unlock | `outputs/C6806-recovery.md`, `outputs/C6806-bootloader.md` |
| Fastboot diagnosis | `outputs/Togari-mode-diagnosis.md`, `outputs/Togari-GPIO81.md` |
| Early desktop and storage tests | `outputs/Togari-Alpine.md` |
| Sony kernel baseline and port assessment | `outputs/Togari-LCD.md`, `outputs/Togari-6.13-feasibility.md` |
| Patched kernel and local display | `outputs/Togari-6.13.2.md` |
| Card preparation, charging and installed loader | `outputs/Togari-SD-startup.md`, `outputs/Togari-Permanent.md` |

The last two reports distinguish the internal boot image used for microSD startup from the SD desktop payload. Earlier statements about an untouched Android boot partition or unavailable LCD apply only to their respective checkpoints.

**Internal installation in progress.** The [filesystem and readback results](verification.md) come from a separate progress update. The boot image for that installation is still being built. The planned card-free RAM test has no reported result.

## Source candidates for a separate review

| Component | Source paths | Review needed |
| --- | --- | --- |
| Kernel changes and configuration | `outputs/Togari-6.13.2.patch`, `outputs/Togari-SD-additions.patch`, `outputs/Togari-6.13.2.config` | Confirm exact base revision, preserve file notices and review generated panel data inside the first patch. Check configuration for host-specific settings. |
| Driver overlay and build | `work/port6/port/build.sh`, `work/port6/port/panel-sony-togari.c`, `work/port6/port/togari-display.dtsi`, `work/port6/port/togari-touch.dtsi`, `work/port6/port/max1187x.c`, `work/port6/port/qcom-wled.c` | Separate local changes from full upstream files. Reconcile the overlay with the exported patches and document toolchain dependencies. |
| Panel command generation | `work/port6/port/togari-commands.h`, `work/port6/commands.py`, `work/port6/src/sony-msm8974-rhine_togari_row.dtsi` | Hold pending provenance review. The report compares 384 initialization packets with a stock binary device tree. Establish rights for the source and generated table separately. |
| Display and input client | `work/port6/lcd.c`, `work/port6/start-lcd.py`, `work/port6/desktop6.py` | Confirm authorship and license. Document socket, input, framebuffer and backlight assumptions. Remove host and account dependencies. |
| Image construction and checks (including deployment tools) | `work/port6/image.py`, `work/port6/verify.py`, `work/port6/init`, `gen.py`, `pack.py` | Replace private pairing and machine-specific inputs with a documented local generation process. Test on a clean host. |
| Card startup | Deployment files `from-card`, `init`, `sd20.dtsi`, `work/port6/boot-card.sh` | Parameterize media checks and expected digests without weakening validation. Document package creation and failure behavior. |
| Desktop packaging and earlier viewer | `work/desktop/pack.py`, `work/desktop/packages.py`, `work/desktop/install.sh`, `work/desktop/Viewer.swift`, `work/desktop/save.py` | Separate the earlier host viewer from the on-device path. Audit packages, artwork, user defaults and export destinations. |
| Diagnostics | `work/port6/input-test.py`, `work/port6/backlight-test.py`, `work/port6/meter.py`, `work/port6/power-log.py` | Identify hardware-changing tests and separate them from observation tools. Replace raw output with anonymous summaries. |

## Keep out of the public tree

- **Private device material** includes pairing inputs, device identifiers, Trim Area records, backups, device dumps and unlock material. Exclude their checksums and all live-session records.
- **Firmware and executables** include stock firmware packages (FTF), recovery files, packaged tools, boot images, paired images and desktop archives. Also exclude root filesystem archives, APKs, compiled clients and modules.
- **Raw evidence and launchers** include screenshots, session text, logs, CSV traces, checksum manifests and host launchers. These may reveal accounts, paths, identifiers or local state. Use the summarized findings instead.
- **Internal installation artifacts** remain excluded. The reported checks cover the filesystem and selected files. They do not demonstrate startup, persistence across reboot or rollback.

## Before releasing source

Some kernel additions carry GPL-2.0 or GPL-2.0-only SPDX markers. These do not settle the rights to every embedded table, helper, asset or dependency. Preserve applicable notices, confirm the license for original contributions and document upstream revisions. Any future binary proposal needs a component inventory, redistribution review and corresponding source where required. No project-wide license is asserted here.

Remaining gaps include a sanitized source set, pinned package manifest, independent build and pairing instructions, a reproducibility test on another host and a demonstrated rollback. Review the final file list explicitly before any publication.
