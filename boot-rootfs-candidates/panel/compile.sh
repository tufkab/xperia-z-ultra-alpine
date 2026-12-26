#!/bin/sh
set -eu
export ZIG_GLOBAL_CACHE_DIR="$PWD/cache" ZIG_LOCAL_CACHE_DIR="$PWD/cache-local"
for file in panel touch; do
  ../cross/ziglang/zig cc -Os -Wall -s -static -target arm-linux-musleabihf -mcpu=cortex_a15 "$file.c" -o "$file"
  file "$file"
done
