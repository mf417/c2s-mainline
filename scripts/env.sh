#!/bin/sh
# Source this file to use the locally extracted aarch64 cross toolchain:
#   . scripts/env.sh
BASE=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE:-$0}")/.." && pwd)
TC="$BASE/toolchain/root"
export PATH="$TC/usr/bin:$PATH"
export LD_LIBRARY_PATH="$TC/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export ARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export KBUILD_BUILD_USER=foroughi
export KBUILD_BUILD_HOST=417
echo "using: $(aarch64-linux-gnu-gcc --version | head -1)"
