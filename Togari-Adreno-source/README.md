# Project Togari • Adreno 330

Source addendum to the C6806 development snapshot. Use the files under kernel/ after patches 0001–0004 of the original source package. The reference hardware is an Xperia Z Ultra running an ARMv7 build of Linux 6.13.2-msm8974 and Alpine 3.22.8.

![Accelerated Xfce on the Xperia showing Freedreno FD330 and glxgears](renderer.png)

## What changed

The Qualcomm GPU SMMU in the MSM8974 needs SoC-specific setup. The first two patches adapt Dmitry Baryshkov’s [MSM8974 IOMMU series, v2](https://lore.kernel.org/r/20261219-msm8974-iommu-upstream-v2-0-12882002dc07@oss.qualcomm.com) patches 16 and 17. The device tree uses the GPU portion of patch 18 and adds two passive cooling trips. The original license notices and attribution apply.

Patch 0007 handles a separate issue on this 32-bit kernel. ARM DMA setup had already attached an unused paging domain, so the DRM driver received EBUSY when creating the Adreno address space. At probe the driver releases the early mapping before DRM sets up its own translated domain. The display continues to use contiguous memory.

## Kernel integration

1. Reuse a clean checkout of the [6.13.2-msm8974 base](https://github.com/msm8974-mainline/linux/tree/v6.13.2-msm8974) with the previous four patches and board fragments. Apply the three numbered patches here in order with git apply.
2. Use kernel/togari-gpu.config for this build and include kernel/togari-gpu.dtsi after the other board fragments. Leave the GPU carveout fallback disabled. Rebuild the ARM zImage, board DTB and **all modules** with matching symbols. The ARM DMA and scatterlist configuration changed. A matching kernel release string alone is insufficient.
3. The installed boot image pairs the rebuilt modules with this kernel, boots the existing Linux root filesystem and keeps a separate copy of the earlier desktop. It contains local device credentials. Neither the boot image nor handset firmware is distributed here. Supply a330_pm4.fw and a330_pfp.fw from your own compatible device in the qcom firmware directory for early boot.
4. Verify that the GPU belongs to an IOMMU group and that the ARM SMMU driver controls fdb10000.iommu. Only the desktop account needs access to the render node. Keep the primary DRM device restricted to the local display server.

## Display and touch

Xorg uses the modesetting driver, Glamor and DRI3. Xfce runs locally with its existing Xauthority and TCP listening disabled. The display no longer travels through the local VNC framebuffer. The Xorg example disables automatic input enumeration because this handset needs a dedicated MAX1187X input handler.

Build desktop/input.c on ARMv7 Alpine with the following command.

```sh
cc -O2 -Wall desktop/input.c -ldl -o togari-input
```

The helper requires a local X server, libX11, libXtst, xrandr, a /dev/touch link to the MAX1187X device and the BMA255 IIO driver. It opens the hardware, drops to UID and GID 1000, then connects to X with the desktop account’s DISPLAY and XAUTHORITY. Adapt those assumptions to the target system. The input helper synthesizes a single pointer and button. The example Xorg config assumes a working local input helper.

## Validation

Run glxinfo -B from the desktop and check for FD330 and hardware acceleration. With Python 3, libgbm, libEGL and libGLESv2 installed, run the short offscreen test as the desktop user.

```sh
python3 tests/pixels.py 300
```

The test checks the renderer, draws an alternating quadrant pattern and reads four pixels from each frame. The handset passed 1,200 pixel checks with zero SMMU fault interrupts. Mesa 25.1.9 reported OpenGL 3.1 and OpenGL ES 3.0. A separate 640 × 480 glxgears demonstration showed 287 frames in five seconds with vertical synchronization. This check does not predict application frame rates.

The accelerated build registers two cooling zones with devfreq. Actual thermal throttling under sustained load remains untested. Linux reported MDP5 display interrupts with status 0x04000000 during startup, resume and orientation changes. The GPU passed 1,200 more pixel checks after s2idle and produced correct offscreen pixels with Xorg set to all four orientations. The owner confirmed touch and automatic rotation during the RAM trial. The installed boot image matched that trial by SHA-256. After reboot, the desktop ran on FD330 at 1920 × 1080 and passed another 1,200 pixel checks with zero SMMU faults. MDP5 logged two startup underruns. This snapshot does not implement Venus hardware video decoding or establish browser acceleration.
