# What was recovered from the working boot image (2026-12-08)

`artifacts/boot-c2s-mainline.img` (48,869,376 bytes, md5 `353d8a88b2884187ce418d75b4c8f027`)
is the last working mainline boot image for the Note 20 Ultra (flashed via LK3RD/fastboot
with `fastboot oem enable-mainline-quirks`).

It is an **Android boot image v2** (`header_version=2`, page 2048, header_size 1660):

| Part | Size | Notes |
|------|------|-------|
| kernel | 32,131,080 | arm64 raw `Image`, `Linux 7.4.0-rc1-g9397a7287f31-dirty #160 SMP PREEMPT Tue Dec 8 05:26:14 UTC 2026`, built with Ubuntu clang 18.1.3 on a GitHub Codespace (`codespace@codespaces-bbd305`) |
| ramdisk | 16,624,900 | zstd-compressed cpio — pmOS initramfs (version 3.12.5-r0) |
| dtb | 107,061 | **full c2s device tree** (6309-line decompiled DTS) |

Header values: `kernel_addr=0x10008000`, `ramdisk_addr=0x11000000`, `tags_addr=0x10000100`,
`dtb_addr=0x10000000`, `cmdline=""` — the cmdline comes from LK3RD:
`root=/dev/mem0 initrd=0x84000000,0x1000000 pmos.debug-shell console=ttyGS0,115200
console=tty0 log_buf_len=4M cpuidle.off=1 initcall_debug ignore_loglevel`.

## Recovered files (`artifacts/`)

- `kernel-9397a7287f31.Image` — exact kernel binary (cannot be rebuilt: its source commit
  is gone from GitHub; not in any fork).
- `ramdisk-9397a7287f31.img` (and unpacked `ramdisk.cpio` can be regenerated with zstd).
- `c2s.dtb` + `c2s.dts` — device tree. `dtc -I dtb -O dts` output. Recompiling the DTS
  with dtc gives the **byte-identical** dtb (md5 `ce7b1f0d7bafd3f6d6f2925efbdb94b6`).
  Root node: `compatible = "samsung,c2s", "samsung,exynos990"`,
  `model = "Samsung Galaxy Note20 Ultra 5G"`.
- `config-9397a7287f31` — extracted via `scripts/extract-ikconfig` (CONFIG_IKCONFIG=y).
  8987 lines.
- `logs-2026-12-08/` — `dmsg` (dmesg from the last boot), `journal`, `reg`
  (/sys/kernel/debug/regulator/regulator_summary), `cmd` (shell transcript +
  /sys/class/thermal, hwmon, cpufreq).

## Device tree highlights (what the working DTS contained)

- CPUs: 4x A55, 2x A76, 2x Mongoose M5 + idle states, cpu-map, L2/L3 cache nodes,
  CPU OPP tables (4 tables), PSCI 1.0.
- `firmware { acpm-ipc }` with S2MPS19 + S2MPS22 PMIC subtrees (full regulator trees),
  S2DOS05, S2MPS19 clk, max77705 (MFD + MUIC + charger + hwmon), max17042 battery.
- 30+ USI/I2C/SPI/UART nodes (`samsung,exynos990-usi` + `samsung,exynos850-usi` etc.),
  PWM, ADC, RTC, many sysreg nodes (peric0/1, peris, hsi0/1, apm, core, cpucl0/2,
  g3d, mif, cmgp), all CMU nodes (top, peris, peric0/1, hsi0/1/2, core, cpucl0/1/2,
  g3d, mif/1/2/3, apm, cmgp), dtzpc, pmu-intr-gen, mbox, pinctrl pin maps.
- Board: memory maps (4 regions, 10 GB), reserved-memory (framebuffer 0x10f6800,
  audio, ramoops, el2-code), chosen.bootargs + simple-framebuffer 1440x3088
  (stride 5760, a8r8g8b8), gpio-keys, s6sy79ac touchscreen @ i2c 2-0048,
  wacom w9020 digitizer, UFS @13100000 + phy @13104000, eMMC/SD (132e0000.mmc),
  USB DRD @10e00000 + phy, GPU @18500000 (Mali-G77), ACPM TMU top/sub thermal sensors,
  thermal-zones (big/mid/little/gpu), operating points / devfreq.

## Working features observed in the 2026-12-08 logs

Working: boot + serial console, pinctrl/clocks, UART, I2C/HSI2C/USI/SPI, PWM, ADC, RTC,
PMIC S2MPS19/22 regulators (S2MPS22 regulator summary shows all rails in use), UFS
(`exynos-ufshc 13100000.ufs`, after one recoverable error-handler cycle), eMMC/SD
(`dwmmc_exynos 132e0000.mmc`), USB 3 DRD gadget (configfs gadget + xHCI host),
touchscreen (`s6sy79a`), GPU (`panfrost 18500000.gpu` Mali-G77 id 0x9080, devfreq,
vdd_g3d), battery fuel gauge (`max17042`), charger + MUIC + hwmon (`max77705`),
thermistors (`sec-thermistor` ×6), thermal zones via ACPM TMU, cpufreq via ACPM
(`policy0` 1846 MHz active; policy1/2 present), devfreq for GPU.

Display: only `simple-framebuffer`/simpledrm (`f1000000.framebuffer`, 1440x3088) — no
DSI panel driver. Not present in dmesg: audio (no soundcards), WiFi/BT, modem, camera.

UFS note: one `ufshcd_err_handler` cycle at 1.708s (saved_err=0x4, saved_uic_err=0x40)
which finished operational at 1.968s — UFS host needs attention long-term.
