# Building the development components

Use a clean Linux build environment with the ARM kernel prerequisites, Python 3 and Clang/LLVM. The development machine used Alpine Clang 19.1.7. Keep generated kernel files in a disposable checkout. Some module targets replace the checkout’s Module.symvers.

## Kernel and display

Set SRC to the absolute directory containing this README and KERNEL to a clean checkout of the v6.13.2-msm8974 tag from msm8974-mainline/linux. Set PANEL_DTB to the stock C6806 flattened device tree from your own handset, with the default Novatek 1080p video profile. The input is one DTB, separate from any boot image or QCDT wrapper.

```sh
export ARCH=arm LLVM=1
cd "$KERNEL"
for p in "$SRC"/kernel/*.patch; do
    git apply --check "$p" && git apply "$p" || exit 1
done
python3 "$SRC/tools/panel.py" "$PANEL_DTB" drivers/gpu/drm/panel/togari-commands.h
cp "$SRC/kernel/togari.config" .config
make olddefconfig
```

The generator checks the panel command hash and packet layout. The four patches cover display and touch, microSD and signed battery current, WCN36xx scan compatibility and MDP5 resume. The kernel configuration uses the local version suffix -togari3.

The radio fragment omits both handset addresses. Supply your own local-mac-address and local-bd-address in a private working copy of togari-radio.dtsi before enabling the radios. Keep this copy out of Git. Set RADIO_DTSI to its path. Append the fragments once to the patched device tree.

```sh
board=qcom-msm8974-sony-xperia-rhine-togari
cat "$RADIO_DTSI" "$SRC/kernel/togari-motion.dtsi" "$SRC/kernel/togari-q6.dtsi" \
    >> "arch/arm/boot/dts/qcom/$board.dts"
make -j6 zImage "qcom/$board.dtb"
make -j6 modules_prepare
```

## Audio and radio

Use the matching kernel tree and symbols. The audio driver depends on the Qualcomm DSP services. The helper builds the APR, QMI and QDSP6 targets explicitly before compiling the external module.

```sh
cd "$KERNEL"
make -j6 drivers/remoteproc/qcom_q6v5_pas.ko drivers/remoteproc/qcom_q6v5.ko \
    drivers/remoteproc/qcom_common.ko drivers/remoteproc/qcom_pil_info.ko \
    net/qrtr/qrtr.ko net/qrtr/qrtr-smd.ko
KERNEL="$KERNEL" sh "$SRC/tools/build-audio.sh"
```

On the reference system the runtime scripts load modules from /lib/modules/6.13.2-togari3/togari and its q6 subdirectory. The phone supplies its own WCNSS and ADSP firmware, calibration data and Wi-Fi configuration. The service examples assume BusyBox, a desktop account and group of the same name, UID 1000, a local D-Bus session and an existing as-user helper. Set desktop_user for the audio and Bluetooth startup scripts. The installed layout places q6-port.py under /etc/togari and audio-desktop at /usr/local/bin/togari-audio. BlueZ uses bluez.conf. ALSA timer and card permissions are needed by PulseAudio.

## Desktop

The local display client reads the Xvnc session over a Unix socket and maps pixels and touch coordinates to the panel. Build the two ARM userspace helpers with a musl toolchain. The reference build used Zig.

```sh
cd "$SRC"
zig cc -O2 -s -static -target arm-linux-musleabihf -mcpu=cortex_a15 ux/lcd.c -o togari-display
zig cc -O2 -s -static -target arm-linux-musleabihf -mcpu=cortex_a15 ux/power.c -o togari-key
python3 ux/test-mapping.py
```

The scripts are integration examples for the tested root filesystem. Packaging an initramfs, preparing a fresh root filesystem, configuring firmware and provisioning device identity remain separate tasks. The individual components were built during development. The commands here have not been replayed as one end-to-end build of this sanitized snapshot.
