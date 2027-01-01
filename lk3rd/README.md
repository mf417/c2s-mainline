# LK3RD bootloader image used on this device

`lk3rd-c2s-oct15.img` — the 2 MB LK3RD image from the previous developer's kit
(header kernel_size 0x93908, built Oct 15 2026, cmdline string "(LK3RD BOOT IMAGE)").
This is the LK3RD build the phone actually ran when mainline booted.

Why not the official release images:
- official `lk3rd-c2s.img` v2.3 (Sep 2025, md5 47a14de4295639b10ef3661c8be41ed1):
  its `add_dt_ramdisk()` unconditionally overwrites `/chosen/bootargs` with the
  hard-coded default `root=/dev/mem0 initrd=0x84000000,0x1000000`, dropping the
  full bootargs from our DTB (no `console=tty0`, no `console=ttyGS0` => black
  screen and no USB console; looks like a hang after the LK3RD warning screen).
- official v2.4 / 2.4-hotfix modify the GPT (split "lk3rd" + "boot") and expect
  the boot image header cmdline field to be filled; our images have an empty
  cmdline field and DTS `/chosen/bootargs`, so they also lose the bootargs.

How to (re)flash LK3RD without touching the mainline boot image at +2MB:
  from LK3RD fastboot (Volume Down while booting):
    fastboot flash lk3rd lk3rd/lk3rd-c2s-oct15.img
  or from Download mode (flashes only the first 2 MB of the PIT BOOT partition):
    sudo heimdall flash --BOOT lk3rd/lk3rd-c2s-oct15.img
    fastboot oem enable-mainline-quirks     # persistent storage is in the lk3rd 2 MB

## Fork with the fix

Fork: https://github.com/mf417/lk3rd (branch `dev`, commit "mainline_boot: keep DTB
/chosen/bootargs when boot image cmdline is empty").
`lk3rd-c2s-fixed.img` is built from that fork for c2s with the c2s-mainline
toolchain (same mkbootimg parameters as upstream release builds, kernel_size 0x97948,
sha256 49a565d792236cbdc628df9b66f462ebfc492b15b9102776e26300741b0d119e).
Flash with `fastboot flash lk3rd lk3rd/lk3rd-c2s-fixed.img` (or heimdall --BOOT).
Release with the fixed image: https://github.com/mf417/lk3rd/releases/tag/c2s-dtb-bootargs-2027-01-01
(verified on the Note 20 Ultra: booted to the pmOS initramfs debug shell with the full DTB cmdline).
