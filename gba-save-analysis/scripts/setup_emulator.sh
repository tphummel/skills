#!/bin/sh
# Build the mGBA driver without installing anything system-wide (Debian/Ubuntu).
# Usage: setup_emulator.sh EMPTY_WORK_DIR
# Leaves EMPTY_WORK_DIR/emu and prints the LD_LIBRARY_PATH it needs.
set -e
[ -n "$1" ] || { echo "usage: $0 WORK_DIR" >&2; exit 1; }
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$1/debs" "$1/root"
cd "$1"
(cd debs && apt-get download libmgba-dev libmgba0.10t64 libzip4t64)
for d in debs/*.deb; do dpkg -x "$d" root; done
lib="$PWD/root/usr/lib/x86_64-linux-gnu"
cc -O2 "$here/emu.c" -o emu -I root/usr/include -L "$lib" -Wl,-rpath-link="$lib" -lmgba
echo "export LD_LIBRARY_PATH=$lib"
