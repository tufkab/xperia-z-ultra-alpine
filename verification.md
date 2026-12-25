# Evidence and limitations

[Project overview](README.md) · [Source map](artifacts.md)

The table summarizes the 24–25 December 2026 project reports. The later internal installation update is recorded separately below. Each row describes a different test configuration. A successful test in one row does not establish the same behavior in another.

## From the first probe to a standalone display

| Checkpoint | Evidence and scope |
| --- | --- |
| 24 Dec · temporary Fastboot probe | Linux 6.13.2 reported ARMv7, memory, eMMC partitions, keys and thermal sensors over USB serial. A second probe read the Alpine version on ext4 without journal replay. Both ran the diagnostic initramfs. Neither demonstrated an Alpine login. |
| 24 Dec · USB viewer | Alpine and Xfce 4.20 ran on the handset. A computer supplied the viewer and input. Tests covered launching applications, typing, saving, exporting a test document and reconnecting. This build disabled the handset display. |
| 25 Dec · Sony kernel control | The original Sony kernel with a temporary RAM environment displayed a test pattern and tracked touch in all four quadrants. A local desktop followed. This established a working hardware reference. |
| 25 Dec · patched Linux 6.13.2 | The first display attempt produced a lit black panel despite valid framebuffer data. The second displayed an image and reported touch across all quadrants. The third corrected uneven lighting and passed an interactive Xfce menu test. |
| 25 Dec · temporary SD loader | Fastboot supplied the initial image. The desktop appeared after the cable was removed during the card read. The report recorded 105 touch interrupts and at least 100 pointer events. |
| 25 Dec · installed loader with card | The boot image readback matched all 13,099,008 image bytes. The check excluded unused partition space. A power-button start on battery reached Xfce with the card inserted. Touch was confirmed in an installed session. |

## Display and input

MSM DRM drives the panel through MDP5 and four DSI lanes. The working Novatek profile combines lane settings, PHY timing, low-power commands and a longer sleep-out delay. Several parameters changed together, so the evidence cannot isolate a single fix for the black screen.

A local ARM client reads Xvnc pixels over a Unix socket, draws them to the framebuffer and returns MAX1187X touch events as pointer input. This path uses software rendering. It needs no remote display server. The third build recorded 131 touch interrupts and at least 100 pointer events in its display test.

The PM8941 WLED correction changed the spacing between two-byte brightness writes. Both channels then agreed at all five test steps. Touch reset and firmware-query timeouts, a startup display underrun and a missing WLED overvoltage interrupt warning remained in the reports. No touch firmware update was performed.

## Storage and power limits

- Earlier writable SD tests produced five ext4 errors. After journal recovery, two 16 MiB files matched on direct reads. A later synchronized 16 MiB write took 43.6 seconds and added two timeouts even at 20 MHz. The cause remains unresolved. The successful archive load exercises a narrower, read-only workload.
- On computer USB, Linux reported charging and all 16 battery-current samples over 31 seconds were positive, with a median of 359 mA. The input current ceiling is separate from measured battery current. Treat the sensor readings as engineering estimates. Battery capacity, charging to full, thermal behavior over long sessions and standalone wall charging remain unverified.

## Internal installation in progress

The separate installation thread reported these results for the Android userdata partition.

- The partition was formatted as ext4 and passed five filesystem checks.
- Alpine 3.22.8 and 199 packages were installed there. About 11 GiB remained free.
- The startup scripts and display program passed readback checks. Those checks confirm file contents only. They do not demonstrate that the programs ran from internal storage.

The boot image for this installation is being built. The next planned step is a temporary RAM test with the microSD removed.

## Planned or unverified

No card-free boot, persistence across reboot or Android rollback has been demonstrated. Further checks include confirming that the loader selects the intended partition by name, verifying writes by readback, checking filesystem integrity after clean shutdown and repeating cold starts without a card or USB. A saved file and setting should survive those starts. Copying an archive into internal storage would not by itself demonstrate persistence. Formatting userdata puts existing Android data at risk.

Other open questions include recovery after installation, repeated power cycles, suspend and resume, accelerated graphics, other LCD variants and long-term stability. The reviewed tests establish no support claim for Wi-Fi, Bluetooth, cellular service, audio, cameras or GPS.
