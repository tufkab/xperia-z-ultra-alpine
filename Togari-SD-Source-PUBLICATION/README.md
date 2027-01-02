# Project Togari • C6806 SD developer handoff

**Experimental source only. A second-device installation has not happened and is not verified. Neither image pair has been tested on a handset. Host checks do not validate installation or recovery.**

Disclaimer: The entire project was vibe-coded.

**Do not flash.** Keep the [kernel terms, credits and dated changes](kernel/NOTICES.md) with the patches. No general project license or binary clearance is implied.

This subset targets the Sony Xperia Z Ultra C6806, MSM8974, default Novatek panel and Maxim touch. Given the required external inputs, the host tools assemble Android-format temporary boot files, raw SD media and an optional Apple Silicon Mac USB input client. The display client scales a 1280 × 800 Xvnc Xfce session onto the LCD. The full later internal desktop, hardware acceleration, Wi-Fi, Bluetooth, camera, audio, on-screen keyboard and power integration are outside this profile.

## Evidence and limits

| Stage | Available evidence |
|---|---|
| Historical packaging on macOS | A clean working copy of the earlier source selection passed the `all` profile with both original indexes, 190 APKs and an existing SHA-256-pinned zImage. It regenerated the DTB, built the ARM clients and Mac app, and checked both SD layouts and simulated Remote input. |
| Earlier notice revision | The SD handoff README in `d2374ff` records changes only to notices, documentation and the manifest. It cites the earlier source selection’s manifest SHA-256 `c65643545c7672003fc6a8080014d36befcaee2f5c4f68ceef3aa55399c37bf0`. No full build was repeated for that notice revision. |
| Comparison baseline | All 57 files in the original `Togari-SD-Source-PUBLICATION` snapshot match the corresponding files in the cached tree for `tufkab/xperia-z-ultra-alpine` commit `d2374ffe037a9361006da57e88f174612a1bade0`. The publication manifest has SHA-256 `4fc5d04e108546818620173994e21528fb452658d81a5307d7b9e4c58156a2f5`. The offline review did not check the live branch or authenticate the signing key. |
| In-source notices, 2027-01-01 | Both patches now include preambles. Applying them adds 11 dated comments across ten source files. The update also revises documentation, the two patch pins and the manifest. The kernel code, configuration and expected output hashes are unchanged. |
| DTB evidence | An earlier build record reports a DTB rebuild with these in-source notices. The cached DTB matches its pin. The subsequent wording and patch-pairing updates preserve the applied source files byte for byte. No new DTB, zImage, SD image or handset result accompanies those updates. |
| Historical kernel checks | The earlier handoff reported separate private panel preparation and DTB checks. Recreating the exact zImage on Linux remains unverified. The historical host inventory is incomplete as a provisioning recipe. |
| Hardware | No ARM package installation, first boot, persistence, recovery or second-device test of these pairs has occurred. Earlier results on a different deployment do not validate these artifacts. |

Both SD modes require an unlocked compatible C6806 and a host to send the matching boot file with **`fastboot boot` on every startup**. The RAM pair is temporary. The persistent pair is intended to keep changes on SD after provisioning. Neither is a standalone installer.

**Keep the patch pair together.** Before applying either patch, verify `MANIFEST.sha256` and `locks/kernel.sha256` from the same trusted revision. Combining 0001 from this revision with 0002 from `d2374ff` or a version that adds notices only to the preamble can succeed while omitting both 0002 source notices. Follow the [patch order and recovery instructions](KERNEL.md#host-side-preparation).

## Start here

1. Review [rights and source provenance](PROVENANCE.md) and [exact external requirements](INPUTS.md). For `sd` or `all`, prepare the external dependency directory on trusted media. Running the build never fetches packages. Use a new disposable working copy of this entire source directory and an absolute cache path. Keep the original source snapshot untouched.
2. Authenticate the manifest independently. In the working copy run the following checks. The plan prints candidate locations only. This recipe does not acquire anything.

```sh
python3 -IB manifest.py
python3 -IB plan.py --kernel-tools
```

3. Choose one profile per clean copy. For the Mac client alone, run `sh run.sh mac` and stop here. This profile uses Clang to compile the simulated receiver. It skips the SD cache and kernel steps.
4. For **sd** or **all**, follow [the private kernel procedure](KERNEL.md). No kernel binary, image, app, APK, panel dump or generated panel command table accompanies this source. If a matching kernel cannot be built, **stop the SD workflow**. Preserve the differing candidate privately and diagnose the mismatch. No generic kernel substitution or automatic re-pinning is supported.
5. For **all** on an Apple Silicon Mac, use the following in a fresh copy, replacing the path. For **sd**, substitute `sh run.sh sd` for the build command. Output and caches go inside that disposable copy. Avoid whitespace in toolchain paths. Do not use Python optimization flags.

```sh
export TOGARI_DEPS=/absolute/path/to/private-cache
sh run.sh all
(cd out && shasum -a 256 -c SHA256SUMS)
```

The default **all** includes both SD modes, the Mac app and checks. **sd** omits the Mac bundle, retains the phone receiver and runs the mock input checks. This cache targets macOS arm64 even in SD mode. No iOS, Intel or Linux host port of the Mac client is claimed. The script refuses reused output directories. Inspect build/e2.log and build/dtb.log for local errors. Never invoke phone scripts on the build host.

## Outputs and boundaries

| Relative location | Meaning |
|---|---|
| out/ram/boot.img and out/ram/card.img | Temporary RAM prototype. The 129 MiB whole-card image carries the package payload. Changes vanish at power-off. |
| out/persist/boot.img and out/persist/card.img | Temporary kernel with a 1,153 MiB SD layout. First boot is intended to populate an initially empty marked 1 GiB ext4 filesystem. Provisioning has not run. |
| out/Togari Remote SD.app and out/Remote-macOS-arm64.zip | Locally ad-hoc signed app with Python bridge. No notarization or Developer ID. |
| out/packages.tsv and out/SHA256SUMS | Observed target input inventory and checksums for that run. |

Neither card boots independently. A host must provide the matching boot image every startup. There is no permanent boot partition update, Android conversion or eMMC installer. See [owner trial and recovery](TRIAL.md) before considering hardware. Keep card pairs together. Full card hashes can change with ext4 creation metadata. Mac signatures and ZIP metadata can also change. Kernel, DTB, package and release-marker checks remain mandatory.

## Verification scope

In the full profile the runner checks source membership, locked dependencies, APK signatures, metadata, dependency names and exact version requirements in the desktop inputs, ELF format, shell syntax, image/QCDT sections, account policy, SD table and payload, a read-only check of the extracted ext4 filesystem, matching release data, privacy indicators and the 12 identified GnuTLS self-test constants. See [trust assumptions and open payload findings](INPUTS.md) for the signing keys, vendor path counts and remaining authentication gaps. The marker regression uses a missing-entry fixture made in memory and local cp/cmp operations. No previous images are needed. The Remote test uses local sockets and a mock input backend. No phone or serial device is queried.

These checks cannot establish runtime package resolution, package script effects, ARM execution, LCD and touch, thermal safety, hardware recovery, persistence, real USB permissions, confidentiality or suitability for personal data. There is no release clearance. Do not copy an entire development or build workspace into Git.
