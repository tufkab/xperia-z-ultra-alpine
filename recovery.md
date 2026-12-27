# Recovery boundaries

[Project overview](README.md) · [Setup](setup.md)

**Android rollback remains untested.** The reported internal installation reformatted Android userdata as an Alpine root filesystem. Neither removing the card nor restoring the original boot image returns the handset to its former state.

## Linux recovery options

The installed Adreno build retains an Xvnc fallback for failed graphics startup. The earlier audio build is a private fallback candidate. No complete downgrade test is documented. A failed internal storage check can leave a RAM console. The paired temporary SD loader can run a separate RAM desktop while leaving the internal root unmounted. These options depend on previously prepared private materials.

The early media experiments used temporary images. Two superseded gzip builds overlapped the device tree during kernel relocation. Do not use them. A later XZ trial reached Linux. The final bundled camera preview image was checked offline only.

The later [Venus](venus-trial.md) and [PRIME](prime-video.md) installations changed the boot configuration. PRIME also depends on matching files on internal storage. Its recorded boot readback and automatic startup checks do not demonstrate a downgrade or recovery procedure.

## If Xfce fails to appear during microSD startup

- **Test pattern remains visible.** A missing or rejected desktop archive can leave the diagnostic display and paired USB console available. Check the removable slot, volume identity, archive location, length and digest against the matching build. Preserve the card if reads time out. Do not accept a format prompt.
- **The installed loader cannot start the desktop.** The documented temporary route starts with the phone off and USB disconnected. Hold Volume Up while connecting USB, then release at the blue LED. Confirm Fastboot recognizes the intended C6806 before considering any image. A software reboot did not reliably reach this mode.
- **Fastboot is available.** The project retained a paired temporary SD loader for use with the prepared card and a USB-fed RAM desktop that can run without it. Both rely on private local inputs. A temporary boot leaves the installed boot selection in place. Neither route establishes a tested recovery from damaged storage.
- **Only Sony S1 Service appears.** Stop the Fastboot procedure. The two modes use different protocols. Volume Down during USB connection was the expected S1 route, but the reports do not confirm a retest after the boot-mode change.

## Why this handset was unusual

The bootloader investigation confirmed a change from Sony S1 `ROOTABLE` to `ROOTED` across fresh connections. Here the latter means bootloader unlocked. Android superuser access and DRM key retention were not established. Unlocking may erase data and permanently lose DRM keys.

Even after unlock, the handset repeatedly entered S1. Fastboot became accessible following a handset-specific Trim Area configuration change involving a GPIO 81 service trigger. The underlying electrical fault was never measured. This history supplies no general repair procedure. Do not transfer Trim Area records between devices.

## What the Android repair proved

On 24 December, before the Linux boot installation, Flashtool 0.9.36.0 completed an S1 repair using C6806 Customized US build `14.6.A.1.236` (1276-1569 R2D). The run processed the loader, cache, FOTA kernel, kernel and system. It excluded bootloader delivery, partition layout, radio, userdata and bundled Trim Area resets. Android subsequently started and the report records retained user data.

The archive passed integrity checks and 5,404 available system files matched a partial comparison. Unreadable files and other partitions were outside that comparison. No independent Sony checksum for the complete package was available. This single result provides no guarantee of data retention or recovery from a broken boot chain.

## Untested rollback

The earlier S1 repair retained data at that time. The subsequent ext4 format replaced Android apps and userdata and did not securely erase every unused sector. Keep all storage captures private.

The earlier microSD loader report described a possible boot-only rollback using the same handset’s verified original 20 MiB boot image. That proposal assumed the remaining Android partitions were intact. The reported userdata format means that assumption no longer holds. Verify the partition layout and backup integrity independently before considering recovery. Restoring boot alone cannot undo the format or recover erased userdata.

The report records Fastboot 37 stalling on metadata and 34.0.5 completing the Linux boot write. The loader supplied no usable partition size. That history does not validate an Android restore. If device identity, partition layout, backup integrity or service access is uncertain, stop before writing. This draft includes no restore images or flash commands.
