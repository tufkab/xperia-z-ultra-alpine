# Source inventory and publication review

[Project overview](README.md) · [Build limits](setup.md) · [Hardware evidence](verification.md)

The two source packages were prepared on 25 December 2026. Their folders are browsable copies of the archive contents. Use the base first. The addendum extends it and cannot build independently. The [camera candidates](camera-upload-candidate/MANIFEST.md), [later component sources](upload-candidate/SOURCE-MAP.md) and [boot and root filesystem candidates](boot-rootfs-candidates/SOURCE-MAP.md) are separate from the archives.

| Package | Archive size | Members | Integrity files |
| --- | ---: | ---: | --- |
| [Base source](Togari-source/README.md) · [ZIP](Togari-source.zip) | 1,077,186 bytes | 38 | [Archive SHA-256](Togari-source.zip.sha256) · [Member manifest](Togari-source/SHA256SUMS) |
| [Adreno addendum](Togari-Adreno-source/README.md) · [ZIP](Togari-Adreno-source.zip) | 942,849 bytes | 11 | [Archive SHA-256](Togari-Adreno-source.zip.sha256) · [Member manifest](Togari-Adreno-source/SHA256SUMS) |

The archive checksums match the supplied sidecars. Each member manifest covers every other file in its folder, including the screenshot. Both folders match their ZIPs byte for byte. These comparisons establish consistency with the supplied files. They do not authenticate an upstream release or validate a build.

## Component map

| Source | Contents and dependency |
| --- | --- |
| [Base kernel](Togari-source/kernel/) | Patches 0001–0004, ARM configuration and motion, radio and Q6 device-tree fragments. The radio template omits handset addresses. |
| [Audio](Togari-source/audio/) and [services](Togari-source/services/) | External sound driver, clock, microphone and control helpers, plus service examples for wireless, audio, rotation and the keyboard. These assume the tested filesystem layout. |
| [Desktop](Togari-source/ux/) and [tools](Togari-source/tools/) | Local Xvnc display client, power helper, mapping test, panel generator, audio build and acoustic test tools. |
| [GPU kernel](Togari-Adreno-source/kernel/) | Patches 0005–0007, replacement kernel configuration and GPU fragment. The kernel and modules must match. |
| [Xorg integration](Togari-Adreno-source/desktop/) and [pixel test](Togari-Adreno-source/tests/pixels.py) | Local Xorg configuration, input helper and an offscreen rendering check. |
| [Base desktop screenshot](Togari-source/docs/xfce.png) and [accelerated desktop screenshot](Togari-Adreno-source/renderer.png) | Two 1920 × 1080 captures from the project bundles. The first shows Xfce and system status. The second shows the FD330 renderer and graphics demo. |

## Provenance and licensing

The base targets the msm8974-mainline Linux tag `v6.13.2-msm8974`. The [base acknowledgments](Togari-source/README.md) identify Sony’s kernel tree as a hardware reference. The packaged first patch omits the stock panel command table found in an earlier development patch. [The generator](Togari-source/tools/panel.py) expects a matching local device tree. Keep the input and generated table private pending rights review.

The [Adreno notes](Togari-Adreno-source/README.md) identify the upstream MSM8974 IOMMU v2 mailing-list series. Patches 0005 and 0006 adapt patches 16 and 17. The GPU fragment draws on patch 18. Original attribution, public contact details, sign-offs, copyright notices and SPDX identifiers are preserved.

Some files carry GPL-2.0 or GPL-2.0-only notices. No project-wide license is asserted. Confirm redistribution terms for unmarked helpers, driver fragments, Sony-derived hardware settings and dependencies. Review rights to the screenshots and any visible artwork, icons and branding separately. Attribution and checksum verification alone do not grant redistribution rights.

## Evidence and exclusions

The internal installation, Wi-Fi, touch, audio and Adreno summaries draw on the corresponding project reports dated 25 December. The 26 December media report describes both temporary trials and an installed Venus test. The [base validation record](Togari-source/docs/validation.md) predates those trials. Raw reports and logs are excluded because they may contain private context.

The later [PRIME browser](prime-video.md), [Krait scaling](krait-scaling.md) and [Togari Touch](touch-ui.md) notes draw on separate deployment records, measurements and file checks. Neither ZIP contains those changes. The existing local player and Xorg input helper serve different roles from the accelerated browser and the touch shell.

No paired boot or recovery images, backups, radio identities, credentials, network profiles, firmware blobs, calibration files, device trees extracted from the handset, root filesystems, compiled modules, camera captures or microphone recordings are included. Firmware references in code and build notes identify external inputs.

Before wider distribution, resolve outstanding license questions, pin dependencies, document independent provisioning and reproduce the build on another host. There is no complete distribution image or tested Android rollback.
