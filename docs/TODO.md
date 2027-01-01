# TODO / Known issues (c2s mainline)

Status legend: **[P0]** blocks booting pmOS, **[P1]** major feature missing,
**[P2]** polish / cosmetic.

## P0 — must fix

- **UFS fatal error / hang when booting the pmOS rootfs** (`pmos_continue_boot`).
  - Log: `loop0p2` mounts OK (UUID `11650abe-…`), then right after
    `Switching root`:
    `exynos-ufshc 13100000.ufs: ufshcd_check_errors: saved_err 0x2000000 saved_uic_err 0x8`
    (`0x8` = `UFSHCD_UIC_NL_ERROR`), `ufshcd_err_handler started; HBA state eh_fatal`,
    `ufshcd_abort` on several tags, `scheduled reset`, then
    `EXT4-fs error (device loop0p2) … deleted inode referenced`,
    `Kernel panic - not syncing: Attempted to kill init!`.
  - The old working kernel (2026-12-08) only had a recoverable `saved_err 0x4
    saved_uic_err 0x40` (PA generic) at 1.7 s and then booted to GNOME fine.
  - Plain reads tested OK on the debug shell (`dd` 512 MB from sda26/sda32 at
    ~1.7 GB/s, `blkid` fine), so the trigger is likely the direct-io/write path of
    the loop-backed rootfs (initramfs uses `losetup --direct-io=on -Pf` on
    `/dev/sda32`, which contains the pmOS rootfs GPT image).
  - Suspects in 7.4-rc1's exynos-ufs / samsung-ufs-phy changes that arrived after
    the 2026-12-08 build: new `phy_power_on/off` + `phy_notify_state`
    (`PHY_UFS_HIBERN8_ENTER/EXIT`) path, `.negotiate_pwr_mode` vop, Auto v9 PCS
    patches, `EXYNOS_UFS_OPT_*` changes. Next: bisect/compare against the
    2026-12-08 driver state, test write/direct-io stress on `/dev/sda32`.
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
