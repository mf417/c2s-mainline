#!/bin/sh
# Source this file to use the locally extracted aarch64 cross toolchain:
#   . scripts/env.sh
TC=/home/mf/projects/c2s-mainline/toolchain/root
export PATH="$TC/usr/bin:$PATH"
export LD_LIBRARY_PATH="$TC/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export ARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
echo "using: $(aarch64-linux-gnu-gcc --version | head -1)"
