#!/bin/sh
set -eu
mkdir -p cache build
export TMPDIR="$PWD/cache"
echo "2cec05f39c20ee621f14926195664e66e6017190ac8e4bbdb16d86082e43c5da  $TOGARI_DEPS/e2.tar.gz" | shasum -a 256 -c -
if [ ! -d build/e2fsprogs-1.47.4 ]; then
 tar -xzf "$TOGARI_DEPS/e2.tar.gz" -C build
fi
cd build/e2fsprogs-1.47.4
./configure --disable-nls --disable-fuse2fs --disable-uuidd --enable-libuuid --enable-libblkid --without-libarchive
make -j3 libs
make -C misc -j3 mke2fs
make -C debugfs -j3 debugfs
make -C e2fsck -j3 e2fsck
