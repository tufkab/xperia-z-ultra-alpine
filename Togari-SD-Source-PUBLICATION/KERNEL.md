# C6806 private kernel and board recipe

Read the [patch notices, attribution and change dates](kernel/NOTICES.md) first. These steps apply to SD packaging. The Mac-only companion skips them.

All paths below refer to this source root or an external private cache. Keep generated files and owner inputs outside the checkout. The recipe does not read a handset or unpack a stock boot image.

## Inputs and trust

- msm8974-mainline/linux tag v6.13.2-msm8974, locally recorded commit c511d0e4f5fdfade0a310474dbea25af43aaa87b. Use the exact tagged source gzip archive in TOGARI_DEPS/kernel/linux.tar.gz. The URL in plan.py is a candidate. The required hash is authoritative for the current build. Its top-level name is linux-6.13.2-msm8974. Independently verify origin before compiling.
- Use the matching default Novatek 1080p video panel definition from a lawfully obtained owner input for this board. Supply a standalone flattened device tree or a QCDT v2 table with a single matching entry for platform 126, variant 8, subtype 0, revision 0x20002. No partition image or firmware bundle is accepted. Owner acquisition and independent stock recovery remain prerequisites outside this kit.
- The private generator validates command packet types, counts, a pinned initialization sequence and the complete generated header SHA-256. It reads only the selected DTB for the generation stage. Early, init, on and off counts must be 18, 384, 1 and 2. Only the generated header enters the private build tree. Do not publish it, the input, the kernel or resulting images without rights review.

## Host-side preparation

**Use both patches from the same trusted revision.** Authenticate `MANIFEST.sha256` independently, verify the handoff against it and check all four entries of `locks/kernel.sha256` relative to `kernel/`. Stop on any mismatch. File names and a successful exit status cannot establish that the pair matches.

The following failures were observed when mixing this revision with the patches at `d2374ff` or with versions that add notices only to the preambles.

- Applying 0001 from this revision with an older 0002 can succeed while omitting the 0002 notices in both the ADC driver and board DTS.
- Using an older 0001 with 0002 from this revision can fail after changing the ADC driver and removable SD settings. Applying 0002 alone can also leave a partially modified tree.

**Apply 0001 before 0002.** After any failure or suspected mix, stop. Verify the pair again and restart with 0001 on a fresh extraction of the pinned archive. Use a new output directory for `kernel/build.py`.

Run from this source directory with new output paths outside it. The following read-only digest checks assume you have already authenticated the manifest. Stop if either check fails.

```sh
shasum -a 256 -c MANIFEST.sha256 &&
  (cd kernel && shasum -a 256 -c ../locks/kernel.sha256)
```

The panel and prepare commands require a trusted local owner input. The dtb step needs only the locked archive and supplied source changes.

```sh
export TOGARI_DEPS=/absolute/path/to/private-cache
export PANEL_DTB=/absolute/path/to/private-owner-input.dtb
python3 -IB manifest.py
python3 -IB kernel/build.py panel "$TOGARI_DEPS" ../panel-check --owner "$PANEL_DTB"
python3 -IB kernel/build.py prepare "$TOGARI_DEPS" ../board-check --owner "$PANEL_DTB"
python3 -IB kernel/build.py dtb "$TOGARI_DEPS" ../dtb-check
```

prepare uses a selected source subset to exercise the patches, owner-supplied panel header generation and DTB assembly even on case-insensitive macOS. The independent dtb command is also invoked by the main runner. It compiles the kernel's own DTC from source with bison, flex and clang. No owner panel data is needed for the DTB itself. It sets one data line and a 20 MHz maximum on the removable SD controller. Expected DTB size is 50,295 bytes. Its exact hash is mandatory.

## Full Linux build • unverified

Use a fresh case-sensitive native Linux environment. The historical guest ran Alpine 3.22.8 aarch64. locks/kernel-tools.tsv records the 89 historical build package files and hashes, separate from the ARMv7 desktop. It describes the captured environment, not a complete guest provisioning script or a minimal dependency solution. Use a pre-provisioned trusted environment with Python 3.9+, GNU Make, tar, gzip, a patch tool supporting zero fuzz, Clang/LLVM/LLD 19.1.7 including llvm-objcopy, host compiler and headers, flex, bison, bc, Perl, OpenSSL and ELF development files. Check the recorded package versions. Make sure the LLVM 19 binaries are first in PATH.

```sh
export PATH=/usr/lib/llvm19/bin:$PATH
python3 -IB manifest.py
python3 -IB kernel/build.py linux "$TOGARI_DEPS" ../linux-result --owner "$PANEL_DTB"
```

The unverified Linux procedure extracts the full pinned archive in a new private directory. It applies only kernel/0001-6.13.2.patch followed by kernel/0002-SD-additions.patch with zero fuzz. It generates drivers/gpu/drm/panel/togari-commands.h privately, uses kernel/togari.config, runs olddefconfig and compares the entire result. No Wi-Fi, motion, audio, GPU or PRIME overlays are appended. The SD profile has no extra firmware or embedded initramfs in its config. ADC is modular and no separate ADC module is delivered by this profile.

The build sets ARCH=arm, LLVM=1 and uses the build version, timestamp and generic builder identity observed in the reference kernel banner. It requests qcom/qcom-msm8974-sony-xperia-rhine-togari.dtb and zImage, with the -togari3 suffix in the config. The recipe is a reconstruction. Historical incremental builds, guest tool versions, generated state, build paths or timestamps can affect exact equality.

On success only, place the verified linux-result/zImage at the external cache path kernel/zImage on the Mac. The verified reference hashes for both target files are in locks/input-pins.sha256. The SD packager regenerates the board tree. If the kernel does not match, keep the failure log private and compare config, toolchain, build metadata and stages. Do not disable a digest check or pass off a new kernel as the original build. A newly reviewed kernel would require a separate baseline and matching changes to all validators.
