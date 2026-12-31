# Boot chain & flashing notes (c2s / Note 20 Ultra)

From previous working notes (`Desktop/c2s-mainline/commands`) and the 2026-12-08 boot logs.

## Pieces

- `recovery/twrp/twrp-3.7.0_11-0-c2s.img` + `recovery/twrp/vbmeta.img` — TWRP recovery
  (flashed with heimdall to get a usable environment / fastboot).
- `lk3rd-c2s.img` — LK3RD (third-stage Little Kernel) bootloader image for c2s;
  flashed to `BOOT` partition with heimdall.
- `boot-c2s-mainline.img` — mainline kernel boot image (Android boot v2: kernel Image +
  pmOS initramfs ramdisk + c2s dtb). Flashed to boot partition with fastboot after
  enabling mainline quirks.
- `stock-boot.img` — stock boot image backup (restore path).

## Sequence (previous working flow)

```sh
adb reboot download
heimdall flash --RECOVERY ./twrp/twrp-3.7.0_11-0-c2s.img --VBMETA ./twrp/vbmeta.img

adb reboot download
heimdall flash --BOOT ./lk3rd-c2s.img

fastboot oem disable-mainline-quirks
# reboot to recovery; backup stock boot:
adb pull /dev/block/by-name/boot stock-boot.img

# reboot to fastboot with vol down
fastboot oem enable-mainline-quirks
fastboot flash boot ./boot-c2s-mainline.img

# restore stock boot image:
fastboot oem disable-mainline-quirks
fastboot flash boot /home/mf/Desktop/stock-boot.img
```

## Boot command line (baked into DTB chosen.bootargs and/or passed by LK3RD)

```
root=/dev/mem0 initrd=0x84000000,0x1000000 pmos.debug-shell console=ttyGS0,115200
console=tty0 log_buf_len=4M cpuidle.off=1 initcall_debug ignore_loglevel
```

Serial console: `console=ttyGS0,115200` (USB gadget serial via configfs, accessed on
host as `/dev/ttyACM*`) and `console=tty0`. pmOS initramfs enters debug shell on serial
(`pmos_continue_boot` to continue).

## Repacking a boot image

```sh
cd /home/mf/projects/c2s-mainline
# artifacts/boot-unpacked/ holds the working kernel, ramdisk, dtb, header.json, id
cp linux/arch/arm64/boot/dts/exynos/exynos990-c2s.dtb artifacts/boot-unpacked/dtb
python3 scripts/bootimg.py pack artifacts/boot-unpacked /tmp/boot-c2s-test.img
```

To swap in a freshly built kernel Image:

```sh
cp linux/arch/arm64/boot/Image artifacts/boot-unpacked/kernel
python3 scripts/bootimg.py pack artifacts/boot-unpacked /tmp/boot-c2s-test.img
```

Note: `dtb_addr = 0x10000000`, `kernel_addr = 0x10008000`, `ramdisk_addr = 0x11000000`,
page size 2048, header v2, cmdline empty (LK3RD supplies it).
