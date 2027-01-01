# Install guide: stock ROM → mainline boot image, and pmOS rootfs

Short, practical version. More background: `docs/boot-chain-and-flash.md`.

## 1. From the stock Samsung ROM to the mainline boot image

Requirements: unlocked bootloader (`OEM unlock`), a Linux host with `heimdall`
and `adb`/`fastboot`, and these files:

- `boot-c2s.img` — from the GitHub release (`c2s-boot-2027-01-01`)
- `lk3rd-c2s.img` — third-stage bootloader (fastboot / mainline quirks)
- `stock-boot.img` — backup of your stock boot partition (keep it!)

Steps:

1. Save a copy of the stock boot partition (once, before anything else). From
   TWRP: `adb shell dd if=/dev/block/by-name/boot of=/sdcard/stock-boot.img`.
2. Put LK3RD on the BOOT partition:
   ```sh
   adb reboot download
   heimdall flash --BOOT lk3rd-c2s.img
   ```
3. Boot to fastboot (with LK3RD: hold Vol-Down while powering on), then:
   ```sh
   fastboot oem enable-mainline-quirks
   fastboot flash boot boot-c2s.img
   fastboot reboot
   ```
4. The phone boots the mainline kernel and enters the pmOS debug shell; a USB
   serial console appears on the host as `/dev/ttyACM0` (115200):
   ```sh
   picocom /dev/ttyACM0 -b 115200
   ```
   Then run `pmos_continue_boot` to continue booting the rootfs (see §2).

Return to the stock ROM:

```sh
fastboot oem disable-mainline-quirks
fastboot flash boot stock-boot.img
```

(or flash the full stock firmware with Odin to restore everything.)

> `boot-c2s.img` contains only kernel + DTB + initramfs. To boot all the way
> into a system you also need the postmarketOS rootfs from §2.

## 2. Build and flash the postmarketOS rootfs

The rootfs used so far was built with `pmbootstrap` and flashed as a raw disk
image into the `userdata` partition (`/dev/sda32`, GPT with 2 partitions:
p1 boot, p2 ext4 root). The initramfs finds it by scanning partitions,
loop-mounts it with `losetup -P --direct-io=on`, and uses `/dev/loop0p2` as root.

Build:

```sh
git clone https://gitlab.postmarketos.org/postmarketOS/pmbootstrap.git --depth 1
cd pmbootstrap
ln -s "$PWD/pmbootstrap.py" ~/.local/bin/pmbootstrap
pmbootstrap init        # device: mainline/oneplus-enchilada (base used so far), UI as you like
pmbootstrap install
pmbootstrap export
```

The image ends up in
`~/.local/var/pmbootstrap/chroot_native/home/pmos/rootfs/<device>.img`
(e.g. `oneplus-enchilada.img`).

Flash the rootfs image (from TWRP or a root shell on the phone):

```sh
adb push oneplus-enchilada.img /tmp/rootfs.img
adb shell "dd if=/tmp/rootfs.img of=/dev/block/by-name/userdata bs=4M"
```

Then flash `boot-c2s.img` as in §1 and boot:

- debug shell on `/dev/ttyACM0`, run `pmos_continue_boot`
- the initramfs auto-checks/resizes the ext4 root on `loop0p2` and switches to it

Known blocker: at the moment the rootfs boot fails with a UFS fatal error right
after `Switching root` — see `docs/TODO.md` (P0).
