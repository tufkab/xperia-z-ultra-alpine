#!/bin/sh
set -eu
mkdir -p cache build out
export TMPDIR=$PWD/cache ZIG_GLOBAL_CACHE_DIR=$PWD/cache/zig ZIG_LOCAL_CACHE_DIR=$PWD/cache/local
cc="$TOGARI_DEPS/cross/ziglang/zig"
python3 -B inputs.py
"$cc" cc -target arm-linux-musleabihf -Os -s -static src/lcd.c -o build/lcd
"$cc" cc -target arm-linux-musleabihf -Os -s -dynamic src/receiver.c build/libX11.so.6 build/libXtst.so.6 build/libglib-2.0.so.0 build/libgtk-3.so.0 -o build/receiver
file build/receiver build/lcd
