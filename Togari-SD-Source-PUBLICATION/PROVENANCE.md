# Rights register and lineage

The project owner authorizes publication of the project's own newly authored work in this revision to `tufkab/xperia-z-ultra-alpine`. This authorization does not grant permission to redistribute third-party material. No general downstream license has been selected. Existing third-party terms remain in force. This source review does not authorize distribution of device data, images or cached software.

The recorded authorization covers original project contributions only. Check inherited material separately, preserve all applicable notices and resolve any outstanding terms before distribution. The [Linux patch notices](kernel/NOTICES.md) identify the covered changes and link to the original license texts.

| Local paths | Origin and remaining review |
|---|---|
| phone/* and src/* | From the 26-file corrected marker handoff. Includes the framebuffer client, replacement receiver, adapted Swift UI, icon generation, bridge and package selection. Trace any outside material in the earliest framebuffer/RFB implementation (src/lcd.c), UI and keyboard table (src/main.swift), artwork (src/icon.swift) and bridge. API use alone does not establish copied code. Check SDK and system symbol terms separately. |
| arm.sh, e2.sh, mac.sh, run.sh, image.py, inputs.py, preflight.py, apk_audit.py, pem_check.py, test_marker.py, remote_test.py, verify.py | From the same 26-file baseline. Review inherited Linux/Android image format implementation, archive logic, scripts and tests. The initial source hashes are in locks/source.sha256 as a provenance reference only. The current hashes are in MANIFEST.sha256. |
| kernel/0001-6.13.2.patch, kernel/0002-SD-additions.patch, kernel/togari.config | The starting patches and config trace to Togari-source/kernel in local snapshot `2b092f0`. This revision adds patch preambles and dated source comments while preserving the code and configuration. See [dated modifications and upstream attribution](kernel/NOTICES.md). Retain the Linux identifiers, copyrights, author credits, license and warranty notices. Review board ancestry and hardware reference provenance separately. No generated panel command header is in this selection. |
| kernel/panel.py | Adapted from Togari-source/tools/panel.py to accept the selected private DTB on standard input. Identify the origin of the parent generator and any incorporated third-party text. Check rights to the Sony inputs and generated table separately. |
| kernel/build.py, privacy.py, manifest.py, plan.py, verify_mac.py, docs and metadata | Project-specific additions and adaptations for the SD handoff. No additional license is assigned here. No third-party grant is inferred from inclusion. |
| kernel/COPYING, kernel/LICENSES/*, kernel/NOTICES.md | Original kernel terms from the pinned archive and a project change record. The GPLv2 text and syscall note also match the retained local license evidence. |
| locks/*, src/packages.list | Derived from Alpine package metadata, local source baselines, Zig wheel metadata, Homebrew formula observations, GnuTLS release and Alpine recipes. Package license fields describe upstream packages. Review database, compilation and attribution obligations for the selection. |

## Handoff adaptations on 27 December 2026

The SD handoff adds offline locks, isolated input paths, explicit profile selection, direct package authentication, independent marker fixtures, source and privacy checks, a DTB recipe and a guarded full-kernel recipe. The twelve-fixture check adapts the local GnuTLS review. ARM and Mac application sources and phone behavior retain the corrected baseline. No APK, package index, stock DTB, generated panel table, kernel archive, binary, app, pairing, key, log or generated disk is included. The notice revision recorded in the public handoff preserved the executable source and every kernel pin. The cached handoff at `d2374ffe037a9361006da57e88f174612a1bade0` is the comparison baseline.

## In-source notices on 1 January 2027

Both patches carry change summaries and upstream credits. The applied files contain 11 dated comments across ten files, including a separate board DTS notice for each patch. The preambles and source notices changed both patch hashes in `locks/kernel.sha256`. All other kernel inputs and expected outputs retain their existing pins. The dates of the original patch files do not establish exact edit dates, authorship or ownership.

Upstream references for provenance review include msm8974-mainline/linux tag v6.13.2-msm8974, sonyxperiadev/kernel-copyleft branch 14.6.A.0.xxx, Alpine v3.22 main and community, aports/main/gnutls commit 1ea7ebc87c2ec9ee143e9fa0690bfbdc6690af16, GnuTLS 3.8.14, e2fsprogs 1.47.4 and ziglang 0.13.0. Keep the full applicable licenses with any future authorized deliverable. Source-only packaging does not resolve rights by itself.

## Future binary review

No binary is cleared here. Before considering an image or app release, establish matching corresponding source for the exact covered binaries, including the board, configuration, input generation and build and installation scripts. Resolve lawful access to required panel data. Check each delivered package, static and dynamic runtime, artwork and library for its own terms, notices, source and any applicable relinking or replacement requirements. Withhold binaries if required source or rights cannot be supplied.
