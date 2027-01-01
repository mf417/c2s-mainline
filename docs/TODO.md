# TODO / Known issues (c2s mainline)

Status legend: **[P0]** blocks booting pmOS, **[P1]** major feature missing,
**[P2]** polish / cosmetic.

## P0 — must fix

- ~~UFS fatal error / hang when booting the pmOS rootfs~~ — **FIXED 2027-01-01**
  (image `boot-c2s.img` sha256
  `a9e5d88ec3b30f8651b41a3ef9a2e4c3cd7407ab5f2970f30b0c5b2eacf87457`,
  kernel `#16`).
  - Root cause: Exynos990 UFS reports 64-bit addressing (`CAP.64AS`) but the
    controller's bus cannot reach descriptors/buffers above 4 GiB (DRAM at
    `0x880000000`).  With the default 64-bit DMA mask the UTRL/UTRD and PRDT
    buffers landed at `0x8_895ca000`, and any transfer touching them ended in
    `SYSTEM_BUS_FATAL_ERROR` (`saved_err 0x20000`, IS bit 17) + UniPro DL
    errors (`dl_err 0x80000100/0x80000800`), corrupting the loop-backed ext4
    rootfs (`bad block bitmap checksum`, journal checksum errors) and hanging
    boot in `pmos_continue_boot`.
  - Fix: implement `ufs_hba_variant_ops.set_dma_mask` in `ufs-exynos.c` and
    force a 32-bit DMA mask on Exynos990 (`EXYNOS_UFS_OPT_DMA_32BIT`), see
    `patches/0011-scsi-ufs-exynos-exynos990-32bit-dma-mask.patch`.  Also set
    `wb_on=0` (no `UFSHCD_CAP_WB_EN`) via an exynos990-specific `drv_init`,
    matching the known-good Dec-2026 build.
  - Verified: `e2fsck -f -y /dev/loop0p2` repaired the rootfs (journal + block
    bitmaps) with zero `ufshcd_check_errors`; mount rw + 64 MB `urandom` write
    at ~201 MB/s + umount clean, zero UFS errors; `pmos_continue_boot` then
    switches root and the phone boots into postmarketOS rootfs (sshd reachable
    over USB networking: OpenSSH_10.5 banner on `172.16.42.1:22`, ARP MAC
    `26:06:4d:84:52:94`).  The mainline debug console (`ttyGS0` / host
    `ttyACM*`) disappears once the rootfs USB gadget takes over.
  - Ruled out along the way: HSI1 clock auto-gating/DRCG (`clk_ignore_unused`,
    manual hsi1 gate ops), WriteBooster alone, `clkgate_enable=0`, HIBERN8
    (never entered).  Raw dd to `/dev/sda29` never failed; the rootfs loop
    direct-io path did, because its buffers happened to land above 4 GiB.
- ~~Volume keys do not work in the graphical environment~~ — **FIXED 2027-01-01**
  in kernel `#17` (`artifacts/boot-c2s.img` sha256
  `5ab51bc237b0d44ee73b612a35b353d4c77e9396a74d363836e73413663bc455`).
  Root cause: the recovered `.config` had `# CONFIG_KEYBOARD_GPIO is not
  set`, so the `gpio-keys` driver never probed and the DTS `gpio-keys` node
  (power + `KEY_VOLUMEUP`/`KEY_VOLUMEDOWN`) produced no input events.  Enabled
  `CONFIG_KEYBOARD_GPIO=y` (and confirm with `cat /proc/bus/input/devices`
  that a `gpio-keys` device exists).  Note: real volume *control* in GNOME
  still needs an ALSA sound card, and the audio codec driver is not ported yet
  (P1 below), so the volume OSD/sound may remain inactive until audio works.
- **Modem / SIM not recognised**: mainline has no driver for the integrated
  Samsung Shannon modem (Exynos Modem 5123 in Exynos990) and no
  `CONFIG_TYPEC_MAX77705_MUIC` driver in this tree.  The USIM interface sits
  behind the modem (CP), so both the modem and the SIM depend on porting the
  modem IPC driver (downstream `modem_v1`/`cpif`, shared-memory + mailbox,
  `drivers/soc/samsung/...`) and a userspace client (libsamsung-ipc/cbd),
  plus the MAX77705 MUIC/Type-C driver for USB role switching/OTG.  The
  Dec-2026 known-good config had `CONFIG_TYPEC_MAX77705_MUIC=y` but that
  driver is absent from this branch; a modern mainline-style MAX77705 USB mux
  driver exists in `krazey/common` (`drivers/mux/max77705.c`) as a porting
  reference.  Needs a dedicated multi-step port; not a config toggle.

- **`reboot` hangs**: typing `reboot` in the debug shell does not restart the
  phone (hung after some messages). Check `syscon-reboot` path
  (`15860000.system-controller:syscon-reboot`, `pmu_system_controller`) /
  `machine_restart` on exynos990, and whether PSCI SYSTEM_RESET is available.
- **`max77705-muic` (USB Type-C / role switch) not ported**: USB OTG host mode and
  proper role switching are unusable; current workaround is
  `dr_mode = "peripheral"` in the c2s DTS. Source to port from the downstream tree:
  `drivers/muic/max77705-muic*.c`, `drivers/usb/typec/maxim/max77705/*`,
  `include/linux/muic/max77705-muic.h` (MUIC on i2c `1-0025`).

## P1 — missing drivers / features

- **USB3 SuperSpeed**: PIPE3 cfg/init/tunes for exynos990 were ported into
  `phy-exynos5-usbdrd.c` (patch 0010) and the DTS again references `usb3-phy`;
  needs on-device verification (`dwc3` should show SuperSpeed, no xlate WARN).
- **Display panel / DSI**: only `simple-framebuffer` (bootloader splash) works;
  no mainline panel driver.
- **HDMI / DisplayPort out**: no mainline driver for exynos990 HDMI/DP.
- **Audio**: no codec/amplifier driver yet (ALSA: "No soundcards found").
- **WiFi / Bluetooth**: no mainline driver.
- **Modem (Samsung Shannon)**: no mainline driver (need MUIC/CP interface first).
- **Cameras**: no mainline driver.

## P2 — polish

- Initramfs prints `modprobe: FATAL: Module uinput/ext4 not found in
  /lib/modules/7.4.0-rc1` — the drivers are built-in (`CONFIG_INPUT_UINPUT=y`,
  ext4 built-in), only the initramfs module tree belongs to an older release
  string. Harmless; fix by shipping a matching `/lib/modules` or silencing.
- Host side: `ModemManager` sends `AT…` commands to `/dev/ttyACM0` (our ACM
  gadget looks like a modem). Not a kernel issue — disable/blacklist ModemManager
  on the host while using `picocom`.
- `cpufreq: cpufreq_policy_online: CPUx: Running at unlisted initial frequency`
  messages at boot (cosmetic).

## Progress log

- **UFS write-after-idle regression (P0) — root cause narrowed & candidate fix built.**
  Reproduced on-device from the initramfs debug shell: after ~10 s without UFS
  traffic, the next *write* (e.g. `dd` to an ext4 file on `loop0p2`, or any write
  after idle) fails with `saved_err=0x20000` (`SYSTEM_BUS_FATAL_ERROR`) plus
  `dl_err 0x80000100/0x80000800`, several host resets, and in-flight data gets
  corrupted (`EXT4-fs: bad block bitmap checksum` / `deleted inode referenced`).
  Plain reads (even 1.3 GB/s) are always fine; writes are fine while the link is
  busy. Not caused by UFS runtime PM (`runtime_status` stays active, clocks stay
  on), not by AHIT (`auto_hibern8` unsupported), not by `clkgate_enable` sysfs
  (disabling it doesn't help), not by CPU idle (busy loop during idle still fails).
  Toolchain of the working Dec-8 build was Clang 18 (ours is GCC 14) and the tree
  moved since; the `clk-exynos990` auto clock-gate/DRCG commit (Dec-11) enables
  hardware auto-gating on CMU_HSI1 (UFS clocks) — matches "first access after idle
  breaks". **Test image built with `.auto_clock_gate = false` for all exynos990
  CMUs (patch 0011)**: `boot-c2s.img` sha256
  `56d43a7aaf87e42d187a1332f985c55465ee535f527a326de402912e7bc32b90`.
