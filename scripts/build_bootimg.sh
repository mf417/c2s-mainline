#!/bin/sh
# Build the single flashable boot image: artifacts/boot-c2s.img
# Uses artifacts/boot-unpacked (ramdisk + header.json) with the freshly built
# kernel Image and c2s DTB from linux/.
set -e
cd "$(dirname "$0")/.."
cp linux/arch/arm64/boot/Image artifacts/boot-unpacked/kernel
cp linux/arch/arm64/boot/dts/exynos/exynos990-c2s.dtb artifacts/boot-unpacked/dtb
python3 scripts/bootimg.py pack artifacts/boot-unpacked artifacts/boot-c2s.img
sha256sum artifacts/boot-c2s.img
