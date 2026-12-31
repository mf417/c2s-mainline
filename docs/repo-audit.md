# Audit of Sota4Ever/sexynos990-mainline (branch ver7.4-rc1)

Checked 2026-12-31 against <https://github.com/Sota4Ever/sexynos990-mainline>.

## Repo facts

- Kernel tree: **Linux 7.4.0-rc1** (`Makefile`: VERSION 7, PATCHLEVEL 4, EXTRAVERSION -rc1).
- Description: "Trash and test implementation for mainline:b" — experimental tree of
  Sota4Ever / Denzeel Oliva for upstreaming Exynos 990 support.
- Default branch `ver7.4-rc1` (pushed 2026-12-17), 13 branches, no tags/releases, no CI,
  stock kernel README. Size ~2.4 GB.
- `mbox/` holds 46 LKML patch series (acpm, ufs, usb, clk, pmdomain, wdt, ...) collected
  as reference for upstream work.
- Older subsystem branches are based on **6.17-rc7** (Oct 2025):
  `ufs`, `gpu`, `hsi2c`, `spi-driver`, `serial`, `peric01`, `peris`, `cpus`, `apm`,
  `power-domain`, `USBDRD`, `fixes-cmu-top-or-idk`.

## Device trees present on ver7.4-rc1

In `arch/arm64/boot/dts/exynos/`:

| DTS | Device | Notes |
|-----|--------|-------|
| `exynos990-c1s.dts` | Galaxy Note 20 5G (SM-N981B) | upstream (merged by K. Kozlowski, 2024-10) |
| `exynos990-r8s.dts` | Galaxy S20 FE (SM-G780F) | |
| `exynos990-x1s.dts`, `exynos990-x1slte.dts` | Galaxy S20 | |
| `exynos990.dtsi` (420 lines) | Exynos 990 SoC | minimal: CPUs, GIC, timer/MCT, watchdog, pinctrl, CMU top/peris/peric0/peric1/hsi0, USB DRD, PMU reboot |

**No `exynos990-c2s.dts` on any branch** (c2s = Note 20 Ultra 5G, c2slte = Note 20 Ultra 4G).
Verified the branch tips via GitHub API and raw file listings on all 13 branches.

The `ver7.4-rc1` DTS is minimal: no UFS, no I2C/HSI2C/USI nodes, no GPU, no panel/DSI,
no touchscreen, no PMIC/regulators (`reg_dummy` + TODO comment), no ACPM node. The
older branches (`ufs`, `gpu`, `hsi2c`, ...) have a richer SoC dtsi (e.g. 2238 lines on
`ufs`) with UFS, dozens of USI/HSI2C/SPI/UART nodes and board enables for c1s/r8s.

## Drivers present on the ver7.4-rc1 tip

- `clk-exynos990.c` (~7100 lines): CMU top/peris/peric0/peric1/hsi0/hsi1/hsi2/core/cpucl0/
  cpucl1/cpucl2/g3d/mif/mif1/mif2/mif3/apm/cmgp, PLL 0716x, runtime PM, auto clock gating.
- `pinctrl-exynos-arm64.c` (exynos990 pin banks), PMU/reboot (`exynos-pmu`, syscon),
  watchdog (`s3c2410_wdt`), MCT timer.
- ACPM stack: `exynos-acpm.c` (firmware/IPC), `clk-acpm.c`, `acpm-cpufreq.c`,
  `acpm-tmu.c` (thermal), `sec-acpm.c` (PMIC), S2MPS22 / S2MPS19 MFD + regulator +
  RTC (`drivers/mfd`, `drivers/regulator/s2mps11.c`, `drivers/rtc`).
- `exynos-pm-domains.c` (exynos990-pd), `dw_mmc-exynos.c` (exynos990-dw-mshc),
  `spi-s3c64xx.c` (exynos990-spi), `exynos-adc`, `exynos-ppmu` devfreq,
  panfrost Mali-G77 (`drm/panfrost`), exynos5-usbdrd PHY + DWC3,
  UFS host fixes for Auto v9 (from Chanho Park upstream series), etc.

## What is missing on the tip compared with the last working c2s kernel

The last working boot image (built 2026-12-08, `7.4.0-rc1-g9397a7287f31-dirty`) was
built from a tree that is **not reachable on GitHub anymore**. Missing from the
current tip (all present in the working kernel per its dmesg/config):

- Exynos 990 UFS host data: `samsung,exynos990-ufs` in `drivers/ufs/host/ufs-exynos.c`
  (`exynos990_ufs_drvs`, pre/post_link) — exists in branch `ufs`.
- Exynos 990 UFS PHY: `drivers/phy/samsung/phy-exynos990-ufs.c`
  (`samsung,exynos990-ufs-phy`) — exists in branches `ufs`, `gpu`, `cpus`, `power-domain`.
- `CONFIG_ARM_EXYNOS_ACPM_DEVFREQ` (devfreq driver) — not found on any public branch.
- `CONFIG_SENSORS_SEC_THERMISTOR` (`samsung,sec-thermistor` hwmon) — not found.
- `CONFIG_TYPEC_MAX77705_MUIC` (max77705 MUIC typec driver; dmesg: `max77705-muic 1-0025`)
  — not found.
- s6sy79a touchscreen support in `drivers/input/touchscreen/s6sy761*`
  (working DTS compatible `samsung,s6sy79ac`, `samsung,s6sy79a`; upstream driver only
  lists `samsung,s6sy761`).  The working kernel logs `input: s6sy79a as ...`.
- The full c2s DTS itself (recovered from the boot image, see recovered-from-bootimg.md).

## Build verified

From the branch tarball snapshot (with `gcc-aarch64-linux-gnu 14.2`):

- `make ARCH=arm64 defconfig` + `make ARCH=arm64 -j8 dtbs` → `exynos990-c1s.dtb`,
  `r8s`, `x1s`, `x1slte` build (38 KB each).
- `make ARCH=arm64 -j8 Image` → `arch/arm64/boot/Image` 43,272,704 bytes, ~12 min.
