#!/bin/sh
set -eu
cd "$(dirname "$0")"
export TMPDIR="$PWD/cache"
mkdir -p cache build out
app="$PWD/out/Togari Remote SD.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
python3 - <<'PY'
import plistlib
with open('out/Togari Remote SD.app/Contents/Info.plist','wb') as f:
    plistlib.dump(dict(CFBundleExecutable='TogariRemote',CFBundleDisplayName='Togari Remote SD',
     CFBundleName='Togari Remote SD',CFBundleIdentifier='org.togari.sdremote',
     CFBundleIconFile='Remote',CFBundleVersion='2',CFBundleShortVersionString='2.0',
     CFBundlePackageType='APPL',NSHighResolutionCapable=True),f)
PY
(cd build && swift -module-cache-path "$TMPDIR/swift" ../src/icon.swift && python3 ../src/icns.py "$app/Contents/Resources/Remote.icns")
cp src/bridge.py "$app/Contents/Resources/"
swiftc -swift-version 5 -module-cache-path "$TMPDIR/swift" src/main.swift -o "$app/Contents/MacOS/TogariRemote"
codesign --force --sign - "$app"
codesign --verify --strict "$app"
plutil -lint "$app/Contents/Info.plist"
COPYFILE_DISABLE=1 ditto -c -k --norsrc --keepParent "$app" "build/remote.zip"
mv build/remote.zip out/Remote-macOS-arm64.zip
