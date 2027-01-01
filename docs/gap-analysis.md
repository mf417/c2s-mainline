# Gap analysis: current public tree vs last working kernel (2026-12-08)

Baseline: working kernel `Linux 7.4.0-rc1-g9397a7287f31-dirty` (kernel Image + config +
c2s DTB recovered from `artifacts/boot-c2s-mainline.img`).
Current source: `linux/` = Sota4Ever/sexynos990-mainline branch `ver7.4-rc1`
(tip `f98c77e7a07a`, 2026-12-17) + our `exynos990-c2s.dts`.

## 0. Status of ports (2026-12-31)

Done in this tree (patches under `patches/`):

* `0000`/`0001`: `exynos990-c2s.dts` (recovered working DTB decompiled) + dtb target.
* `0002`: `scsi: ufs: exynos: add Exynos990 support` — `UFS_EXYNOS990_*_SHARABLE`,
  `exynos990_ufs_pre_link()`, `exynos990_ufs_post_link()`, `exynos990_ufs_drvs`,
  of_match `samsung,exynos990-ufs` (taken from branch `ufs`, adapted to current tree).
* `0003`-`0006`: `phy: samsung-ufs` — new `phy-exynos990-ufs.c` ported to the current
  `samsung_ufs_phy_cfg_table` API (branch `ufs` used the older pointer-array API),
  added `PWR_DESC_G4`/`PWR_MODE_HS_G4_*` macros, `exynos990_ufs_phy` declaration,
  of_match `samsung,exynos990-ufs-phy`, Makefile entry.
* `0007`/`0008`: `s6sy761` touchscreen supports `samsung,s6sy79a`/`s6sy79ac`
  (i2c of_match + input device name "s6sy79a", matching the working-kernel dmesg).

Verified: `ufs-exynos.o`, `phy-exynos990-ufs.o`, `phy-samsung-ufs.o` compile clean
against the recovered config; full `Image` + `dtbs` rebuilt (see README).

Still missing (not available on any public branch; need to be written/adapted):
`CONFIG_ARM_EXYNOS_ACPM_DEVFREQ`, `CONFIG_SENSORS_SEC_THERMISTOR`,
`CONFIG_TYPEC_MAX77705_MUIC`.

Not needed: `samsung,exynos990-pmu-intr-gen`, `samsung,exynos990-dtzpc` and other
inert DT nodes had no driver in the working kernel either (no trace in its dmesg).


## 0b. USB gadget / ttyACM0 workaround (2026-12-31)

Without an MUIC/typec driver (`CONFIG_TYPEC_MAX77705_MUIC`, missing from the public
tree), the DWC3 node had `dr_mode = "otg"` + `usb-role-switch` with no role-switch
provider, so no UDC was registered and the pmOS initramfs could not bring up the USB
gadget -> no `/dev/ttyACM0` on the host. Temporary DTS workaround in
`exynos990-c2s.dts`: `dr_mode = "peripheral"` and `usb-role-switch` removed, so DWC3
registers the gadget UDC directly. Proper fix = port the `max77705-muic` typec driver
(working kernel: "role switch present, VBUS supply present").

## 1. Kernel config delta (`olddefconfig` drops 3 real symbols)

Comparing `artifacts/config-9397a7287f31` with `make olddefconfig` output on the current
tree, only the following non-compiler symbols disappear (i.e. the Kconfig entries do not
exist in the current tree):

| Symbol in working config | Meaning | Status in current tree |
|---|---|---|
| `CONFIG_ARM_EXYNOS_ACPM_DEVFREQ=y` | ACPM devfreq (MIF/INT DVFS) | Kconfig + driver absent on all public branches |
| `CONFIG_SENSORS_SEC_THERMISTOR=y` | `samsung,sec-thermistor` hwmon | absent on all public branches |
| `CONFIG_TYPEC_MAX77705_MUIC=y` | max77705 MUIC typec driver | absent on all public branches |

Other diffs are toolchain detection (clang→gcc) or arch options (COMPAT_VDSO,
RANDSTRUCT, PAHOLE_VERSION) — not real gaps.

## 2. Drivers present in the working kernel but missing on the current tip

Checked by compatible string in `drivers/`, `sound/`, bindings and dts:

| Function | Compatible / file | Where available |
|---|---|---|
| UFS host for Exynos 990 | `samsung,exynos990-ufs` in `drivers/ufs/host/ufs-exynos.c` (`exynos990_ufs_drvs`, pre/post_link, ~250 lines) | branch `ufs` |
| UFS PHY for Exynos 990 | `drivers/phy/samsung/phy-exynos990-ufs.c` (`samsung,exynos990-ufs-phy`) + Kconfig/Makefile | branches `ufs`, `gpu`, `cpus`, `power-domain` |
| Touchscreen s6sy79a | `drivers/input/touchscreen/s6sy761*` — working kernel logs `s6sy79a`, DT compat `samsung,s6sy79ac`, `samsung,s6sy79a` | upstream driver only has `samsung,s6sy761`; patch needed |
| pmu-intr-gen | `samsung,exynos990-pmu-intr-gen` in DT | not found in tree (check branch `apm`) |
| dtzpc | `samsung,exynos990-dtzpc` in DT | not found in tree |
| max77705 MUIC (typec) | DT `maxim,max77705-muic`; working dmesg `max77705-muic 1-0025` | absent (config symbol dropped) |
| sec-thermistor | DT `samsung,sec-thermistor` ×6 | absent |
| ACPM devfreq | working dmesg/cpufreq + `devfreq-18500000.gpu` | absent |

Everything else the working kernel used is already in the current tree:
pinctrl, clk-exynos990 CMUs, ACPM firmware/clk/cpufreq/tmu, S2MPS19/S2MPS22 MFD +
regulator + RTC, max77705 MFD/charger/hwmon/leds, max17042, s6sy761 core,
exynos-usi (via exynos850-usi compat), i2c-exynos5 (hsi2c), samsung_tty/uart,
spi-s3c64xx, exynos-adc, s3c-rtc, exynos-mailbox (exynos850-mbox), dwmmc-exynos,
exynos5-usbdrd PHY + dwc3, panfrost (Mali-G77 + exynos990 compatible), exynos-pm-domains,
exynos-ppmu devfreq, watchdog, mct timer, exynos chipid.

## 3. Clock-ID compatibility warning

The recovered `c2s.dts` is decompiled from the 2026-12-08 DTB, so its clock IDs
(`<phandle clock_id>` cells) are raw numbers from the header of that build.
`ver7.4-rc1` received further `clk-exynos990` commits on 2026-12-11..14
("add remaining macros", "add more support clocks", "add missing clkout0/1 registers",
etc.). Before trusting a newly built kernel with this DTB (or a DTB built from this
DTS), verify the numeric IDs still map to the same enum values in
`include/dt-bindings/clock/samsung,exynos990.h`, or rewrite the DTS to use the macros
(the clean-DTS refactor step).

## 4. DTS source form

`exynos990-c2s.dts` in the tree is the flat decompiled tree (6309 lines, numeric
phandles, `phandle = <0x..>` properties, standalone — it does not include
`exynos990.dtsi`). It compiles and reproduces the working DTB byte-for-byte, so it is a
valid build/experiment baseline, but the maintainable form needs to be reconstructed:
take `exynos990.dtsi` from the branch that matches the driver set (the 6.17-rc7 branches
`ufs`/`gpu`/`hsi2c` have the richer 2200-line SoC dtsi) or extend the current 420-line
one with the nodes present in the recovered DTB, then write `exynos990-c2s.dts` in
upstream style with c2s-only values from the recovered tree.

## 5. Known functional issues from the last boot log

- UFS: one `ufshcd_err_handler` cycle at 1.708 s (`saved_err=0x4`, `saved_uic_err=0x40`),
  recovers and finishes operational at ~1.97 s. Worth fixing in the UFS host driver.
- `exynos-clkout` probe fails with -EINVAL (DT node issue).
- `max77705-charger: Failed to locate of_node` once (deferred probe ordering, later OK).
- No DSI panel driver (simple-framebuffer only), no audio, WiFi/BT, modem, camera.
- pmOS initramfs line "Initramfs unpacking failed: invalid magic at start of
  compressed archive" but pmOS stage 1/2 still ran (kernel's own initramfs parser
  refusing zstd, pmOS initrd handled by bootloader/rootfs path) — likely harmless.

## 0c. 7.4-rc1 driver/DT mismatches found while booting (2027-01-01)

* PMU node: current `syscon_node_to_regmap()` only creates a regmap when the node has
  `"syscon"` in compatible (drivers/mfd/syscon.c: `of_device_is_compatible(np, "syscon")`),
  otherwise it returns -EPROBE_DEFER forever. The recovered DTS had
  `"samsung,exynos990-pmu", "samsung,exynos7-pmu"` only -> exynos-pmu deferred, cascading
  deferrals (usbdrd PHY, dwc3, UFS PHY/host, watchdogs, pmdomain) -> no UDC/gadget.
  Fix: add `"syscon"` to the PMU compatible (matches upstream exynos990.dtsi).
* USB PHY analog rails: 7.4-rc1 `phy-exynos5-usbdrd` only claims `"vbus"`, `"vbus-boost"`
  regulators, so the DT supplies `avdd085/avdd18/avdd33` (ldo10m, ldo11m, avdd33_usb20)
  are never referenced. `regulator_init_complete_work` (runs 30 s after late_initcall)
  disables them -> USB dies ~30 s after boot and `ttyACM0` disappears.
  Fix: mark ldo10m, ldo11m, avdd33_usb20 `regulator-always-on` in c2s DTS.
* `CONFIG_DRM_PANFROST=y` instead of `=m`: the initramfs modules dir is built for the old
  release string (`7.4.0-rc1-g9397a7287f31-dirty`), so modules of our new kernel
  (`7.4.0-rc1`) cannot autoload (`modprobe: FATAL: Module ... not found`), leaving
  `18500000.gpu` without driver (genpd sync_state pending). Building panfrost in fixes it.

## 0d. dmesg review after next boot (2027-01-01)

* `WARN ... phy-exynos5-usbdrd.c:1180 exynos5_usbdrd_phy_xlate` — the 7.4-rc1
  `exynos990_usbdrd_phy` drvdata only carries the UTMI cfg (no PIPE3 entry), so DT's
  second phy (`usb3-phy`, index 1) hits `args[0] >= n_phy_cfg` and returns -ENODEV.
  Workaround: DT usb@0 references only `usb2-phy` (USB 2.0 high-speed works). Proper
  fix: port the PIPE3 cfg/init/tunes from the old 6.17 `USBDRD` branch.
* `exynos-clkout: cannot match parent device` (-EINVAL): driver's compatible table
  lacked `samsung,exynos990-pmu`; added (exynos5 variant).
* `modprobe: FATAL: Module uinput not found` in initramfs: CONFIG_INPUT_UINPUT=y is
  built-in, so uinput is actually available; the initramfs just tries to modprobe a
  module file of the old kernel release. Harmless.
* "AT" strings on the console are the host's ModemManager probing /dev/ttyACM0
  (Linux host sees an ACM serial); not kernel output.
* Still missing entirely (no mainline driver): max77705-muic typec/role-switch
  (USB OTG role + proper host mode), DSI panel, HDMI/DP out, audio (codec/amp),
  WiFi/BT, modem (Shannon), cameras.
