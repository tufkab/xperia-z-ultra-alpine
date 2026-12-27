# External dependency contract

Use a private directory outside the checkout. Set TOGARI_DEPS to its absolute path. The source contains no downloader. Run **python3 -IB plan.py** to print the target paths, SHA-256 pins and candidate public origins. Add **--kernel-tools** for the historical Linux host inventory. Availability of historic objects is unknown. Never use a different revision under a locked filename.

## Host

The historical packaging environment was Apple Silicon with Python 3.9.6, LibreSSL 3.3.6, Xcode command-line tools and Swift using Swift 5 language mode. The local review Mac reports macOS 27.2.1, Apple Clang 21.0.0 and Swift 6.4.4. Use a trusted compatible SDK with AppKit and CoreGraphics, Clang, bison, flex, patch, tar, gzip, make, sh, cmp, shasum, openssl, swift, swiftc, codesign, plutil and ditto. Use Python with lzma, zlib and standard modules, including /usr/bin/python3 on the Remote Mac. Exact SDK portability remains unproven.

The **mac** profile needs the development tools and Python, including Clang for the local receiver mock. It skips the external SD inputs. The following cache contract applies to **sd** and **all**.

## Private cache layout

| Cache path | Origin and check |
|---|---|
| alpine-minirootfs-3.22.8-armv7.tar.gz | Alpine v3.22 ARMv7 releases. Independently authenticate the base and signing keys before trusting them. Local pin and 16 installed records checked. |
| desktop/main and desktop/community | Put the exact files listed in locks/packages.tsv under these directories, without an additional armv7 level. The upstream URL includes armv7 even for noarch files. The order in src/packages.list is significant. |
| desktop/main/APKINDEX.tar.gz and desktop/community/APKINDEX.tar.gz | Strict default requires both original signed indexes. Local descriptions v3.22.8-176-gc975fdd547f and v3.22.8-172-g61a2af76338 respectively. Do not replace these with moving index contents. |
| kernel/linux.tar.gz | Exact msm8974-mainline tagged archive per KERNEL.md. Required for the DTB even when the exact kernel is already available. |
| kernel/zImage | Required private binary, locked by SHA-256. The earlier host assembly used the cached reference kernel. Recreating it with the Linux recipe remains unverified. No binary is included. kernel/slow.dtb in the pin file denotes a generated target. The packaging build always compiles it into build/board/slow.dtb. |
| cross/ziglang/ and cross/ziglang-0.13.0.dist-info/RECORD | PyPI ziglang-0.13.0-py3-none-macosx_12_0_arm64.whl. Authenticate the wheel separately, unpack into an empty cross directory without installing, preserve notices, ensure ziglang/zig is executable. No unverified compiler is run by preflight. |
| e2.tar.gz | e2fsprogs 1.47.4 official tar.gz. The digest recorded in locks/input-pins.sha256 matched the historical Homebrew core metadata. No host formula or installation is used. configure and make build local filesystem tools only. |
| review/ | Exact seven files in locks/review.sha256. The official GnuTLS 3.8.14 tar.xz, Alpine APKBUILD and five patches are read as data only. Their private-key fixtures are never printed. |

The old installed Zig RECORD contained machine-specific cache paths. The handoff locks only the 15,374 sorted ziglang/ payload records, excluding pyc. Each canonical row is path, URL-safe base64 RECORD hash field and byte size separated by tabs and terminated by LF. preflight.py checks the exact set of payload files and every byte digest. The original wheel archive digest is unavailable. This normalized lock is tied to the locally verified payload. Obtain and authenticate the exact upstream wheel before trusting it on another host.

## Repository drift and trust

The index and APK signature checks use the Alpine public keys read from `./etc/apk/keys/` inside the pinned minirootfs. A matching local hash alone cannot establish the independent authenticity of that base or its trust anchors. Verify the base and keys through a trusted channel before relying on these checks.

Strict mode requires signed indexes and verifies each package's own RSA signature, pinned SHA-256, control identity, origin, revision, data digest and matching index record. Where historical indexes genuinely cannot be obtained, **TOGARI_INDEX=direct sh run.sh all** explicitly omits verification of absent indexes only. This gives less repository snapshot evidence. It never accepts a changed index, new package revision or unverified APK. Keep any mismatched index outside the cache for investigation. No automatic retry or bypass occurs.

There are 130 main and 60 community inputs. Nineteen metadata records marked armv7 by the indexes have signed noarch controls. locks/noarch.list identifies them. locks/APORTS.tsv supplies the exact origin and revision for each desktop package. locks/BASE.tsv records the base. These metadata files do not contain APKs. Seven base entries overlap the desktop selection and six differ in version. The 199 distinct package names are an input count only. The checks compare static package names, equality requirements and metadata. The target apk transaction and package scripts have not run. Final installed versions and first-boot success remain unknown. If an APK is unavailable, seek the exact authenticated object from a trusted archive or conduct a separately reviewed dependency update. An aports revision alone cannot guarantee byte-identical packaging.

## Outstanding payload review

The earlier strict host build found **387 path-pattern occurrences across 34 vendor members**. The audit accepts those totals only for locked vendor payloads and still rejects specific host or pairing markers. These counts cannot establish what every string represents. Inspect the individual members before any payload release. Those vendor files are absent from this source selection. The source privacy review is separate.

The GnuTLS source archive and patches are checked against pinned recipe SHA-512 values and local file digests. The twelve constants in lib/crypto-selftests-pk.c match the exact signed Alpine library. Eight are newline-delimited and four are compact EC forms. The separate upstream OpenPGP signature has not been independently authenticated. Do not remove this dependency or lift release holds on the strength of this comparison alone.
