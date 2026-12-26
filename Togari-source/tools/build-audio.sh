#!/bin/sh
# Run against an in-tree build of the matching kernel. No installation steps.
set -eu
src=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL:?Set KERNEL to the configured and built kernel tree}"
export ARCH=arm LLVM=1
cd "$KERNEL"
test -s vmlinux.symvers
test "$(make -s kernelrelease)" = 6.13.2-togari3
mods='drivers/soc/qcom/qmi_helpers.ko drivers/soc/qcom/qcom_pdr_msg.ko drivers/soc/qcom/pdr_interface.ko drivers/soc/qcom/apr.ko sound/soc/qcom/qdsp6/q6core.ko sound/soc/qcom/qdsp6/q6afe.ko sound/soc/qcom/qdsp6/q6dsp-common.ko sound/soc/qcom/qdsp6/q6asm.ko sound/soc/qcom/qdsp6/q6adm.ko'
make -sj6 CONFIG_QCOM_QMI_HELPERS=m CONFIG_QCOM_PDR_MSG=m CONFIG_QCOM_PDR_HELPERS=m CONFIG_QCOM_APR=m CONFIG_SND_SOC_QCOM=m CONFIG_SND_SOC_QDSP6=m CONFIG_SND_SOC_QDSP6_COMMON=m CONFIG_SND_SOC_QDSP6_CORE=m CONFIG_SND_SOC_QDSP6_AFE=m CONFIG_SND_SOC_QDSP6_ASM=m CONFIG_SND_SOC_QDSP6_ADM=m $mods
make -j6 M="$src/audio" modules
