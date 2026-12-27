# Krait CPU scaling on one C6806

The [PRIME installation](prime-video.md) loaded a separate CPUFreq module and selected schedutil. On the first verified boot the active frequency reached 2,150,400 kHz at about 29 seconds, with the thermal guard enabled and the fault flag clear. This was a point-in-time reading. Neither sustained operation at that speed nor suitability for another unit has been established.

## How the result changed

| Stage | Observation |
| --- | --- |
| Before scaling | Short pinned cycle-count tests estimated about 956 MHz on CPU 0 and 797 MHz on the other three cores. No active frequency policy was visible. |
| Earlier RAM builds | A fault limited the policy to 729.6 MHz during one browser investigation. The second build recorded a rejected CX power-domain request after wake and rolled back. |
| Third CPU RAM build | Three suspend cycles completed. The final check showed 3,022 transitions, six late replies without a waiting request and no latched fault. This was a separate trial from PRIME. |
| Final PRIME RAM build | Two more wake checks retained the desktop and scaling. One browser renderer stall recovered. |

The revised power messaging code matches replies to pending request IDs. The driver bounds retries for a previously established domain and retains rollback. The later observations do not establish what caused the earlier failure. The graphics stalls remain a separate unresolved problem.

## Hardware boundary

The experimental driver targets a narrow MSM8974 revision, speed and voltage bin and initial power state. It coordinates four cores, a shared rail, L2, memory bandwidth and thermal limits. Its header cites Sony's clock and board sources at `e12b9019f7bfbc472b33baffcc6fc8c9e9862e79`. The associated device tree and interconnect changes belong to the same experiment.

This is review material. A clean kernel and external module build, compatible symbols, a portable guarded startup service and independently tested recovery remain outstanding. Do not generalize the operating points to other phones or bypass the hardware checks.
