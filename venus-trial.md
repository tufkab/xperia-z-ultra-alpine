# Venus hardware video decoding on the Xperia Z Ultra

Tool output from the main Xperia Codex chat showed that **Venus started automatically after a boot update and reboot** on the project's Xperia Z Ultra. The 26 December installation report records the same result. The installed test followed an earlier temporary RAM trial on the same prepared phone. An independent build from the public sources remains unverified.

This page covers the local GStreamer player. The later [Firefox PRIME tests](prime-video.md) used a different application also called Togari Video. The [touch launcher](touch-ui.md) labels the GStreamer application **Local player**.

## Installed system after reboot

| Check | Result recorded in the main Xperia Codex chat |
| --- | --- |
| Installation and startup | The boot write and reboot succeeded. The automatic Venus startup check passed. |
| Internal playback | The 1080p H.264 playback check with AAC passed with 300 frames rendered. |
| Separate picture comparison | All 150 hardware-decoded frame checksums matched the corresponding 150 software reference checksums. |

The comparison used its own sample. It does not establish that every frame of the playback run was compared or that audio and video were synchronized.

## Earlier temporary RAM trial

The 26 December 2026 media report describes the following results while the earlier Adreno boot configuration remained installed. The player was present on the filesystem and used the Venus support provided by the temporary boot.

| Test | Reported result | What it tells you |
| --- | --- | --- |
| Decoded picture comparison | 150 H.264 frames matched the software reference. | The decoder produced the expected pictures for that sample. |
| Display path | Earlier attempts dropped frames. GLX with memory-mapped NV12 displayed all 150 frames at each of 720p and 1080p. | The choice of display path mattered. |
| Togari Video | The player rendered all 1,800 frames of a one-minute 1080p30 H.264 High Profile clip with stereo AAC. Opening, preroll and playback took 62.07 seconds in total. | This measured playback in the application. The decoder recorded zero IOMMU faults during the test. |

The sustained playback test included an audible sweep. Audio and video timing were not measured against each other. The one-minute run and the fault count above apply only to the temporary trial. Neither checkpoint establishes browser acceleration, support for other codecs or long-run stability.

## Using the tested applications

If you already have the trial environment, open a local H.264 MP4 in **Togari Video**. Tap **Full** for full screen. Tap the picture again to return to the controls. This player uses GStreamer and Venus.

VLC 3.0.21 displayed video using software decoding. Forcing its V4L2 codec stalled playback. Leave VLC on its default settings. A picture in VLC alone does not demonstrate hardware decoding.

## What a repeatable trial still needs

The public component bundles do not provide a complete Venus build. A reader still needs the exact kernel changes and configuration, matching modules and device tree, boot packaging, temporary testing and recovery instructions, and the installed startup and decoder permission rules. A human-followable guide also needs the GStreamer dependencies, player installation steps, test material or a generation recipe, and instructions for repeating the startup, playback and frame comparisons on a fresh build.

See [Owner prerequisites and rebuild gaps](owner-prerequisites.md) for the base system requirements.
