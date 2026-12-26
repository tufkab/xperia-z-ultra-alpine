# Xperia boot and Alpine filesystem source map

**These 18 files are unverified source candidates for review.** They describe parts of several development builds. They do not install Alpine on a stock phone. The original internal installation erased Android user data. A complete recovery procedure and an independent clean build remain unverified.

## Three different boot paths

| Configuration | What the project reported | What is available here |
| --- | --- | --- |
| Early temporary probe | An ARMv7 kernel, appended board tree and small RAM environment were packaged with Android boot tools. The early report describes a successful round trip. | Generic Python tools. This precedes the later Sony-compatible QCDT layout. |
| Later microSD desktop | The boot loader started Linux. The card supplied the desktop archive, which was copied into RAM. Xfce ran without a persistent desktop root. | A historical init entry point, early display helpers, card settings and desktop package selection. The card loader and complete boot builder are missing. |
| Internal Alpine | The initial RAM filesystem checked an existing ext4 root, mounted it and handed control to Alpine. The desktop started from internal storage without a card. A test file survived a reboot. | The same desktop archive was an input to the initial filesystem construction. The internal loader, filesystem installation and subsequent graphics and media changes need separate recipes. |

## Candidate manifest

“Unknown” means no redistribution grant was established in the reviewed material. Keep all notices. The Android Open Source Project (AOSP) headers identify the upstream project but do not pin a revision. Confirm the source revision, local changes, license text and any required notices before distribution.

| File | Role | License evidence |
| --- | --- | --- |
| [boot-tools/python/mkbootimg.py](boot-tools/python/mkbootimg.py) | Early boot container writer | AOSP 2015, Apache-2.0 |
| [boot-tools/python/unpack_bootimg.py](boot-tools/python/unpack_bootimg.py) | Early component comparison tool | AOSP 2018, Apache-2.0 |
| [boot-tools/python/gki/generate_gki_certificate.py](boot-tools/python/gki/generate_gki_certificate.py) | Imported by the Python writer. No signing step was established for the early v0 build. | AOSP 2021, Apache-2.0 |
| [boot-tools/legacy-c/mkbootimg.c](boot-tools/legacy-c/mkbootimg.c) | Legacy writer with a separate device-tree input | AOSP 2007, Apache-2.0 |
| [boot-tools/legacy-c/bootimg.h](boot-tools/legacy-c/bootimg.h) | Legacy header layout | AOSP 2007, Apache-2.0 |
| [boot-tools/legacy-c/unpackbootimg.c](boot-tools/legacy-c/unpackbootimg.c) | Candidate source for the later component checker | Unknown. No license header found. |
| [boot-tools/legacy-c/mincrypt/sha.c](boot-tools/legacy-c/mincrypt/sha.c) | Legacy C tool dependency | AOSP 2013, three-clause BSD terms |
| [boot-tools/legacy-c/mincrypt/sha.h](boot-tools/legacy-c/mincrypt/sha.h) | Public interface for that dependency | AOSP 2005, three-clause BSD terms |
| [boot-tools/legacy-c/mincrypt/hash-internal.h](boot-tools/legacy-c/mincrypt/hash-internal.h) | Supporting declarations | AOSP 2007, three-clause BSD terms |
| [panel/panel.c](panel/panel.c) | Early framebuffer test pattern | Unknown |
| [panel/touch.c](panel/touch.c) | Early touch and framebuffer check using the ARM input ABI | Unknown |
| [panel/compile.sh](panel/compile.sh) | Historical static ARM hard-float build using Zig and the host file utility | Unknown |
| [port6/deploy/init](port6/deploy/init) | BusyBox startup for the older microSD configuration | Unknown |
| [port6/deploy/sd20.dtsi](port6/deploy/sd20.dtsi) | Removable slot settings already represented in base patch 0002. Avoid applying twice. | Unknown for this standalone copy |
| [desktop/packages.py](desktop/packages.py) | Alpine index checks, package selection and retrieval | Unknown |
| [desktop/fetch.py](desktop/fetch.py) | Requested applications and package list generation | Unknown |
| [desktop/paths](desktop/paths) | 190 distinct versioned APK filenames for the earlier desktop | Generated inventory. No package redistribution rights implied. |
| [desktop/pack.py](desktop/pack.py) | Desktop archive assembly and separate noVNC resource extraction | Unknown |

## How the components fit together

### Boot container and initial RAM filesystem

The later packager uses a compressed ARM kernel with the board tree appended **and** a separate QCDT v2 table. It builds a gzip-compressed newc archive, reuses an existing boot header and checks the assembled components. The generic tools do not supply a clean source for that header or the board-specific packaging rules. The legacy C utilities expect a C toolchain, POSIX headers and the included mincrypt headers. The Python tools require Python 3 and their original import layout.

The development RAM filesystem starts with Alpine 3.22.8 ARMv7 minirootfs contents, substitutes static BusyBox and a custom init arrangement, and adds device nodes, helpers and matching modules. The early panel programs assume a particular framebuffer and touch interface. They are separate from the later Xorg input helper. The build wrapper assumes an external Zig installation in the original relative layout.

The included SD init mounts virtual filesystems, sets up temporary storage, marks detected MMC disks read-only, waits for display, input and card devices, and calls other helpers. It refers to missing USB, power, card-loading and init resources. **Do not run it as a host setup script or substitute it for the internal loader.** The SD report describes a read-only ext4 mount without journal replay, followed by size and integrity checks on the archive copied into RAM. A volume label alone was insufficient.

For internal storage, the historical loader checked the storage device, geometry, partition name and filesystem identity. It kept other partitions read-only, checked the filesystem with e2fsck, validated the mounted system and moved the runtime mounts before BusyBox switched root. A failed check was intended to leave a diagnostic RAM environment. The original loader and check values are excluded. A fresh implementation must preserve the safeguards and reject an unexpected target.

### Alpine desktop and persistent root

1. **Package inputs.** The package helpers expect Alpine v3.22 ARMv7 main and community indexes, trusted Alpine public keys, Python 3, OpenSSL and curl. They expect a prepared directory layout. Importing the package module reads indexes, writes signature files and invokes OpenSSL. Fetching missing packages uses the network. These files are references for inspection.
2. **Package count.** The retained list contains 130 main and 60 community entries, including TigerVNC 1.15.0-r0 and Xfce Session 4.20.2-r0. The local Alpine 3.22.8 ARMv7 base package database lists 16 names. Seven also occur in the desktop list. **190 + 16 − 7 = 199 distinct package names**, matching the reported session count. The version comparison below explains why this is still insufficient to reproduce the installation.
3. **Archive contents.** The packer places the listed APKs under a packages directory and adds the Alpine 3.22.8 ARMv7 minirootfs as the base archive. It also retrieves noVNC for separate browser resources. A local comparison found the retained desktop archive and the SD payload byte-identical at 125,429,760 bytes. Neither archive is included. This comparison does not prove the scripts can regenerate them.
4. **Installing the filesystem.** The original flow unpacked the base, prepared device and virtual mounts, exposed the package directory inside a chroot and used offline APK installation. A compatible ARMv7 execution environment is needed. The private configuration stage added the desktop account, session, service startup and shutdown. The earlier desktop used local Xvnc. Later Xorg, touch, radio, audio and media packages are outside this list.

### Where the 199 names come from

Nine names occur only in the base database. They are `alpine-baselayout`, `alpine-baselayout-data`, `alpine-keys`, `alpine-release`, `apk-tools`, `ca-certificates-bundle`, `libapk2`, `musl-utils` and `scanelf`.

| Names shared by both inputs | ARMv7 base version | Desktop package version |
| --- | --- | --- |
| `busybox`, `busybox-binsh`, `ssl_client` | 1.37.0-r20 | 1.37.0-r24 |
| `libcrypto3`, `libssl3` | 3.5.9-r0 | 3.5.10-r0 |
| `zlib` | 1.3.2-r1 | 1.4-r0 |
| `musl` | 1.2.5-r13 | 1.2.5-r13 |

**Six of the seven overlapping names have different versions.** The arithmetic reconciles counts only. It does not show which versions the installer selected, prove the running system had exactly these names, or establish the package set for later builds. The development resolver discards version constraints and skips conflict entries. Fresh indexes can change its output. A clean rebuild still needs an authenticated input set and a comparison against the installed package names and versions.

## What a person still needs for a clean rebuild

- **Build inputs.** Pin the kernel, patches, board fragments, compiler, host utilities and source versions. Document how to obtain and authenticate the Alpine base and exact package set. Reconcile that set with a fresh installed package inventory.
- **Boot packaging.** Provide a clean header specification, board selection and memory layout, a complete RAM filesystem manifest with ownership and modes, matching modules, and independent checks for sizes, alignment, archive contents and extracted components.
- **Storage and recovery.** Provide separate temporary, SD and internal procedures. Document the failure path and test recovery before any internal changes. The project has no verified stock-to-Alpine installation or Android rollback guide.
- **Desktop integration.** Supply portable startup, identity checks and service configuration, with dependencies and permissions for each supported desktop. Retest the internal filesystem after the later graphics and media changes.
- **Acceptance evidence.** Rebuild in an empty workspace, compare the generated components, then separately verify temporary startup, SD isolation, internal persistence, shutdown and recovery. Record exact source revisions and test boundaries. None of those tests was performed during this review.

## Evidence behind the map

The project reports *Togari* (early boot), *Togari 6.13.2* (build and test details), *Togari SD startup* (card preparation and build references) and *Togari Internal* (verification and boot design) describe different checkpoints on one handset. The public setup and verification pages summarize those reports. The source names and package list connect the stages, but they do not identify the exact tested revisions. No original device state, ready-made system, provisioned loader or deployment utility is included.
