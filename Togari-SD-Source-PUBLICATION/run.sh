#!/bin/sh
# Run ONLY in a new local working copy. No downloads, install, USB or flash.
set -eu
umask 077
cd "$(dirname "$0")"
profile=${1:-all}
case "$profile" in sd|all|mac) ;; *) echo 'Expected sd, mac or all'; exit 2;; esac
case "${TOGARI_INDEX:-strict}" in strict|direct) ;; *) exit 2;; esac
export TOGARI_PROFILE="$profile" PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1
unset PYTHONPATH PYTHONHOME PYTHONOPTIMIZE
for d in build out cache; do
 if [ -e "$d" ] || [ -L "$d" ]; then echo "Need a fresh checkout, found $d"; exit 1; fi
done
python3 -IB manifest.py
if [ "$profile" != mac ]; then python3 -B preflight.py; fi
mkdir -m 700 build cache out
export TMPDIR="$PWD/cache"
echo 'UNVERIFIED • LOCAL HOLD • DO NOT DISTRIBUTE, INSTALL OR FLASH' >out/UNVERIFIED.txt
if [ "$profile" != sd ]; then
 sh mac.sh
 python3 -B verify_mac.py
fi
python3 -B remote_test.py
if [ "$profile" != mac ]; then
 python3 -IB kernel/build.py dtb "$TOGARI_DEPS" build/board >build/dtb.log
 tail -1 build/dtb.log
 sh arm.sh
 python3 -B image.py ram
 python3 -B verify.py ram
 sh e2.sh >build/e2.log 2>&1 || { tail -15 build/e2.log; exit 1; }
 python3 -B image.py persist
 python3 -B verify.py persist
 python3 -B test_marker.py
 python3 -B apk_audit.py
 python3 -B pem_check.py
 cp out/UNVERIFIED.txt out/ram/
 cp out/UNVERIFIED.txt out/persist/
fi
(cd out
 case "$profile" in
 mac) set -- Remote-macOS-arm64.zip ;;
 sd) set -- ram/*.img persist/*.img packages.tsv ;;
 all) set -- ram/*.img persist/*.img packages.tsv Remote-macOS-arm64.zip ;;
 esac
 shasum -a 256 "$@" >SHA256SUMS
 shasum -a 256 -c SHA256SUMS)
echo 'HOST CHECKS ONLY. No ARM install, hardware test or redistribution clearance.'
