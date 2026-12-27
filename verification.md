# Evidence and limitations

[Project overview](README.md) · [Source map](artifacts.md)

The following results come from development reports, recorded test output and file checks for one C6806. Each checkpoint used a specific configuration. The hardware tests have not been independently repeated.

## Earlier checkpoints through microSD startup

| Checkpoint | Evidence and scope |
| --- | --- |
| 24 Dec · temporary Fastboot probe | Linux 6.13.2 reported ARMv7, memory, eMMC partitions, keys and thermal sensors over USB serial. A second probe read the Alpine version on ext4 without journal replay. Both ran the diagnostic initramfs. Neither demonstrated an Alpine login. |
| 24 Dec · USB viewer | Alpine and Xfce 4.20 ran on the handset. A computer supplied the viewer and input. Tests covered launching applications, typing, saving, exporting a test document and reconnecting. This build disabled the handset display. |
| 25 Dec · Sony kernel control | The original Sony kernel with a temporary RAM environment displayed a test pattern and tracked touch in all four quadrants. A local desktop followed. This established a working hardware reference. |
| 25 Dec · patched Linux 6.13.2 | The first display attempt produced a lit black panel despite valid framebuffer data. The second displayed an image and reported touch across all quadrants. The third corrected uneven lighting and passed an interactive Xfce menu test. |
| 25 Dec · temporary SD loader | Fastboot supplied the initial image. The desktop appeared after the cable was removed during the card read. The report recorded 105 touch interrupts and at least 100 pointer events. |
| 25 Dec · installed loader with card | The boot image readback matched all 13,099,008 image bytes. The check excluded unused partition space. A power-button start on battery reached Xfce with the card inserted. Touch was confirmed in an installed session. |

## Earlier Xvnc display and input

MSM DRM drives the panel through MDP5 and four DSI lanes. The working Novatek profile combines lane settings, PHY timing, low-power commands and a longer sleep-out delay. Several parameters changed together, so the evidence cannot isolate a single fix for the black screen.

A local ARM client reads Xvnc pixels over a Unix socket, draws them to the framebuffer and returns MAX1187X touch events as pointer input. This path uses software rendering. It needs no remote display server. The third build recorded 131 touch interrupts and at least 100 pointer events in its display test.

The PM8941 WLED correction changed the spacing between two-byte brightness writes. Both channels then agreed at all five test steps. Touch reset and firmware-query timeouts, a startup display underrun and a missing WLED overvoltage interrupt warning remained in the reports. No touch firmware update was performed.

## Storage and power limits

- Earlier writable SD tests produced five ext4 errors. After journal recovery, two 16 MiB files matched on direct reads. A later synchronized 16 MiB write took 43.6 seconds and added two timeouts even at 20 MHz. The cause remains unresolved. The successful archive load exercises a narrower, read-only workload.
- On computer USB, Linux reported charging and all 16 battery-current samples over 31 seconds were positive, with a median of 359 mA. The input current ceiling is separate from measured battery current. Treat the sensor readings as engineering estimates. Battery capacity, charging to full, thermal behavior over long sessions and standalone wall charging remain unverified.

## Installed results on internal storage

### Boot and persistence

The former Android userdata partition was formatted as ext4 and passed five filesystem checks. The initial installation contained Alpine 3.22.8 and 199 packages. Startup scripts and the display program passed readback checks. About 11 GiB remained free.

A temporary boot with the card removed reached Xfce. The subsequent boot partition write matched the image by readback. The installed session reported a clean, writable eMMC root and Xfce on the LCD at 26.59 seconds of kernel uptime. A file survived reboot with an identical SHA-256. A separate power-button start after shutdown reached Xfce with working touch and neither USB nor microSD connected. This establishes one persistence check and a standalone start. It does not establish long-term storage reliability.

### Desktop, radios and sound

| Feature | Reported evidence | Limit |
| --- | --- | --- |
| Touch and motion | Native portrait and landscape, BMA255 rotation, Onboard and typing in Firefox ESR. The installed build detected the accelerometer and Power listener. | The host mapping test covered four angles. Physical tests covered fewer orientations. |
| Sleep | Power sleep and wake worked in the touch trial. The graphics trial passed another 1,200 pixel checks after suspend-to-idle. | Deep suspend, overnight drain and lock-screen security were not established. |
| Wi-Fi | Installed WPA2 association on 2.4 GHz, DHCP, DNS and a checksum-verified download. The later touch snapshot reports reconnection after sleep. | 5 GHz scanning only. Channel 144 excluded. No enterprise, WPA3-only or roaming result. |
| Bluetooth | BlueZ and Blueman discovered peers while Wi-Fi was connected. Bluetooth started after reboot. | No peer pairing, A2DP playback or headset microphone test. |
| Built-in audio | A listener heard the speaker sweep. The microphone captured an ordered sweep through ALSA and PulseAudio at 48 kHz. After a clock fix, reboot verified service startup, silent playback and PCM suspension. | The audible and acoustic tests preceded the fix. One earlier SLIMbus warning remains relevant. No calibrated latency, long playback or wired headset result. |

See the [base validation notes](Togari-source/docs/validation.md) for measurement details. The optional acoustic test activates a speaker and microphone. The source snapshot includes no recordings.

### Installed Adreno 330 graphics

The installed image matched the temporary trial by SHA-256. After reboot, Xorg and Glamor ran Xfce at 1920 × 1080 using Mesa 25.1.9 Freedreno FD330. The test checked four pixels per draw across 300 shader draws. All 1,200 checks passed with zero SMMU faults. Wi-Fi associated, Bluetooth powered up and PulseAudio listed the speaker and microphone. Those service checks do not repeat acoustic or peer tests.

Mesa reported OpenGL 3.1 and OpenGL ES 3.0. Two startup MDP5 underruns were logged. Thermal cooling registration was observed. That test did not measure sustained throttling, browser acceleration or application performance. See the [graphics test and integration notes](Togari-Adreno-source/README.md).

## Camera previews in RAM

The installed Adreno image remained in place. A later temporary XZ build reached the desktop. Both front and rear sensors produced live previews confirmed on the handset. The quality and accelerated viewer changes were loaded into the running RAM session.

| Sensor mode | GPU preview throughput with sensor color bars |
| --- | ---: |
| Rear 1640 × 1232 | 24.45 fps |
| Front 1976 × 1200 | 17.70 fps |
| Rear 3280 × 2464 | 8.99 fps |

These are short measurements of processed preview frames. Capture and rendering changed together. Live scene rates varied with exposure. The 8 MP path used strips after a texture allocation failed and produced a reduced preview. These figures do not measure LCD refresh, saved images or video encoding.

An earlier capture attempt produced 7,688 cumulative fault interrupts. Later guarded runs with adjusted clocks and bandwidth added no further SMMU faults during the benchmark. An earlier camera test also froze the handset. Long-term safety and stability are unresolved. The last packaged camera image passed offline checks only and was never reported booted or flashed. Neither source archive contains this camera work.

Autofocus and photo saving remain unverified.

## Venus hardware decoding

**Temporary RAM trial.** VLC 3.0.21 and Togari Video were installed persistently, while the kernel providing Venus support ran from RAM. Togari Video rendered all 1,800 frames of a 60-second H.264 clip at 1920 × 1080 and 30 fps with stereo AAC. The report recorded zero dropped frames and zero decoder memory faults. VLC displayed video using software decoding, but forcing its V4L2 codec stalled playback.

**Later installed test.** Tool output from the main Xperia Codex chat recorded a successful boot write and reboot followed by automatic Venus startup. The internal playback check passed with 300 rendered frames of 1080p H.264 video and AAC audio. A separate check matched all 150 hardware-decoded frame checksums to the corresponding software reference checksums.

The [Venus results](venus-trial.md) cover one prepared handset. The one-minute run belongs to the RAM trial. Both prepared source archives predate the Venus and Togari Video work.

## Later browser, CPU and desktop checks

The [PRIME tests](prime-video.md) recorded hardware H.264 decoding in Firefox. A temporary boot passed two wake checks but failed the zero-stall criterion. After the later boot update, readback matched the written image and the startup checks passed. The installed browser recovered from a renderer timeout. Its 47.84 painted fps average came from a muted local pattern. The separate online decoder counts came from temporary sessions.

The [Krait policy](krait-scaling.md) reached 2,150,400 kHz on the first installed PRIME startup. The [touch session](touch-ui.md) later passed scripted keyboard checks in both orientations. File hashes identify the final runtime files. They cannot establish physical gesture reliability or prove that every earlier test used those revisions.

Other codecs, long-run stability and an independent clean rebuild remain unverified. Cellular service, GPS, other variants, repeated recovery cycles and Android rollback also remain unverified.
