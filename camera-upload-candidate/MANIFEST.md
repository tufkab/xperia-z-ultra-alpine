# Xperia camera preview source candidates

**All 20 revisions are unverified.** The files cover several stages of development. No independent build ties these exact sources to the reported results.

## What ran on the phone

- **Temporary RAM session.** Both cameras produced live previews. Later quality and GPU changes were loaded into the running session. Short colour-bar tests measured 24.45 fps for standard rear preview, 17.70 fps for front preview and 8.99 fps for the higher-resolution rear mode. The last mode displayed a reduced preview.
- **Later camera package.** The package passed offline checks. It was never reported booted or installed. Its checks explicitly required Venus to be absent.
- **Installed Venus.** The later hardware video decoder test covered playback after reboot. It did not establish camera operation on that installation or simultaneous camera and decoder use.

## Files

Paths are relative to this folder. “Unknown” means redistribution rights still need confirmation. The original notices remain in the files. No collection-wide license is asserted.

| Path | Role | License notice |
| --- | --- | --- |
| [staging/camera/arm-smmu.c](staging/camera/arm-smmu.c) | ARM memory translation | GPL-2.0-only |
| [staging/camera/arm-smmu-impl.c](staging/camera/arm-smmu-impl.c) | Platform selection | GPL-2.0-only |
| [staging/camera/arm-smmu-qcom-v1.c](staging/camera/arm-smmu-qcom-v1.c) | Qualcomm implementation | GPL-2.0-only |
| [staging/venus/camera.dtsi](staging/venus/camera.dtsi) | Sensor clocks, power and control buses | Unknown |
| [camera/working/capture.dtsi](camera/working/capture.dtsi) | Capture graph and interconnect | Unknown |
| [camera/working/camss-csid.c](camera/working/camss-csid.c) | Camera serial interface decoder | GPL-2.0 |
| [camera/working/camss-vfe.c](camera/working/camss-vfe.c) | Video front end | GPL-2.0 |
| [camera/quality/camss.c](camera/quality/camss.c) | Camera subsystem and clock rates | GPL-2.0 |
| [camera/quality/camss-ispif.c](camera/quality/camss-ispif.c) | Image processor interface | GPL-2.0 |
| [camera/quality/camss-video.c](camera/quality/camss-video.c) | Video buffer handling | GPL-2.0 |
| [camera/quality/sensor/Makefile](camera/quality/sensor/Makefile) | Sensor module build declaration | Unknown |
| [camera/quality/sensor/tgcam.c](camera/quality/sensor/tgcam.c) | Sensor driver | GPL-2.0-only |
| [camera/quality/sensor/modes.h](camera/quality/sensor/modes.h) | Sensor mode definitions | GPL-2.0-only |
| [camera/quality/bayer.c](camera/quality/bayer.c) | Native Bayer renderer and metering | GPL-2.0-only |
| [camera/quality/auto.py](camera/quality/auto.py) | CPU preview controls | Unknown |
| [camera/quality/check_auto.py](camera/quality/check_auto.py) | Synthetic metering checks | Unknown |
| [camera/speed/auto.py](camera/speed/auto.py) | GPU preview controls | Unknown |
| [camera/speed/gpu.py](camera/speed/gpu.py) | OpenGL processing and display | Unknown |
| [camera/speed/stream.py](camera/speed/stream.py) | ARMv7 V4L2 capture | Unknown |
| [camera/speed/route](camera/speed/route) | Media graph routing | Unknown |
| `MANIFEST.md` | This guide | No additional grant |

The kernel files retain Arm, Qualcomm, Linux Foundation and Linaro credits. The sensor mode header identifies Linux v4.14 AtomISP and Android Tegra sources and retains NVIDIA attribution.

## What a rebuild still needs

1. Pin the kernel revision and patch order. Document board integration, camera control, memory translation, clocks and matching capture modules.
2. Document the ARMv7 shared library build, Python and GTK dependencies, media utilities and Freedreno OpenGL 3.1 setup. Keep the two versions of `auto.py` separate.
3. Supply a portable controller and launcher. The original session-specific versions are excluded. Define permissions, media node discovery and reliable sensor shutdown.
4. Establish a recovery and fault-monitoring plan before hardware testing. An earlier trial froze the handset and another overflowed. Repeat synthetic checks, sensor patterns, switching, shutdown and live preview on a clean build. Test the packaged boot and decoder coexistence separately.
