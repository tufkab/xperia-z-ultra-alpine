# Togari Video on the Xperia Z Ultra

**The entire project was vibe-coded.** Upstream work retains its own authors, credits and licenses. These are observations from one prepared C6806 running internal Alpine and Xfce. See the [source inventory](artifacts.md) for the limits of the available material. The exact sources used to build the tested kernel and codec remain unverified.

## Which player ran?

| Touch menu | What it opens | Evidence |
| --- | --- | --- |
| Local player | The earlier GStreamer application for local H.264 files | A one-minute trial on a temporary kernel rendered 1,800 of 1,800 frames. After the earlier Venus installation, a shorter test rendered 300 of 300 with AAC and a separate hardware decode matched 150 software reference frames. |
| YouTube classic | The earlier **YouTube on Togari** Firefox profile | Venus decoded H.264, then the CPU converted NV12 for upload. Short playback worked. A later freeze was reported and its cause is unknown. |
| Togari Video | A separate, opt-in Firefox ESR profile using DRM PRIME | The later installation opened the YouTube homepage and played a generated local 1080p60 clip. A renderer lockup recovered during startup. |

The later boot check found automatic Venus startup and guarded [Krait scaling](krait-scaling.md). The browser, private codec and CPU module also need files on the internal filesystem. A kernel alone cannot reproduce this setup. The temporary USB preview and the installed launcher are different programs.

## What the browser measured

The final comparison used a muted, 32-second, 1920 × 1080 H.264 pattern at 60 frames per second. The launcher opened the homepage first and the test switched that tab to the local pattern. Each row includes startup and fullscreen transitions. Firefox reports painted, dropped and total frames independently.

| Configuration | Painted | Dropped out of 1,920 | Painted fps | New GPU lockups |
| --- | ---: | ---: | ---: | ---: |
| Temporary PRIME boot, cold launch | 1,849 | 72 | 57.78 | 0 |
| Same boot, after first wake | 1,796 | 123 | 56.12 | 1 |
| Same boot, after second wake | 1,744 | 177 | 54.50 | 0 |
| First installed PRIME boot | 1,531 | 372 | 47.84 | 1 |

**The zero-stall check failed.** Both wake checks passed on the temporary boot. The installed run recovered and painted 909 frames over its last 15.157 seconds with one more drop. That interval explains why playback could look smooth after a poor start. The full-run result is 47.84 painted fps. After exit, Venus and Adreno suspended automatically and 300 shader draws with 1,200 pixel checks passed.

### Online playback and image quality

Earlier temporary Firefox tests measured 58.18 and 58.72 painted fps in selected fullscreen intervals. Both encountered a player error around one minute. A later ordinary browser session progressed for 5 minutes 48 seconds. One 92.30-second sample counted 5,556 **decoded** frames, including possible queueing. These samples do not establish sustained installed YouTube performance, panel refresh or audio sync.

The color update reads explicit H.264 range and matrix information from an unambiguous sequence parameter set at startup. Five generated color cases passed, including a BT.601 control. Two X11 samples resolved single-pixel stripes at all 57,600 checked positions. These tests cover generated material in the temporary setup. Dark-scene blocking remained visible online. Midstream metadata changes, adaptive quality changes and the physical display need separate checks.

## How the pieces fit

Venus exports one DMA-BUF for both NV12 planes. FFmpeg holds the capture reference until release. Adreno imports the buffer through its translated address space while MDP5 keeps its physical scanout constraints. This avoids the earlier CPU conversion and texture upload. Compositing and scanout still take work. The installed test recorded the private codec in Firefox's decoder process, the Venus device open, 3 MiB buffers and advancing decoder interrupts.

The launcher requests a small initial window, ordered Freedreno draws with binning disabled and a short delay before navigation. A session service holds Venus awake and restores automatic power management on exit. These mitigations did not eliminate GPU hangs. Keep acceleration optional. Further tests should separate cold starts, repeated launches, wake cycles, local playback and online playback, with independent counters for each.
