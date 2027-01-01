# c2s-mainline — Samsung Galaxy Note 20 Ultra (Exynos 990) mainline Linux

> **Fork of [Sota4Ever/sexynos990-mainline](https://github.com/Sota4Ever/sexynos990-mainline)**
> (`ver7.4-rc1`, Linux 7.4-rc1 mainline for Exynos 990). The upstream project is still
> active — this fork focuses on the Galaxy Note 20 Ultra (`c2s`/`c2slte`) port.

Working project directory for continuing mainline-Linux-on-c2s work after the
original developer (Sota4Ever / Denzeel Oliva) stopped.

Target device: **Samsung Galaxy Note 20 Ultra 5G / 4G** (`c2s` / `c2slte`,
SM-N985F / SM-N986B), SoC Exynos 990 (`samsung,exynos990`).

## Current status (2027-01-01)

- Kernel `7.4.0-rc1` (foroughi@417) boots the Samsung Galaxy Note 20 Ultra and
  reaches the postmarketOS rootfs (sshd reachable over USB networking;
  `pmos.debug-shell` gives a `ttyGS0` serial debug shell).
- Latest working image: `artifacts/boot-c2s.img`, sha256
  `5ab51bc237b0d44ee73b612a35b353d4c77e9396a74d363836e73413663bc455`.
- Kernel input: `CONFIG_KEYBOARD_GPIO=y` added so the DTS `gpio-keys` node
  (power/volume keys) probes; modem/SIM still need a Shannon/CP driver port.
- UFS fixed: Exynos990 UFS needs a 32-bit DMA mask (descriptors above 4 GiB
  caused `SYSTEM_BUS_FATAL_ERROR`); see
  `patches/0011-scsi-ufs-exynos-exynos990-32bit-dma-mask.patch` and
  `docs/TODO.md` for details and remaining issues.

## Docs

- **[docs/TODO.md](docs/TODO.md)** — what is broken / missing and what to fix next (P0/P1/P2).
- **[docs/install.md](docs/install.md)** — simple guide: stock ROM → mainline boot image,
  and building/flashing the postmarketOS rootfs.
- [docs/boot-chain-and-flash.md](docs/boot-chain-and-flash.md) — boot chain & flashing details.
- [docs/gap-analysis.md](docs/gap-analysis.md) — tree vs last working kernel, dmesg reviews.
- [docs/recovered-from-bootimg.md](docs/recovered-from-bootimg.md) — what was recovered from the boot image.
- [docs/repo-audit.md](docs/repo-audit.md) — audit of upstream Sota4Ever repo.

## Layout

```
linux/                  Linux 7.4.0-rc1 tree from Sota4Ever/sexynos990-mainline
                        branch ver7.4-rc1 (tarball snapshot), .config = recovered
                        working config, plus arch/arm64/boot/dts/exynos/exynos990-c2s.dts
toolchain/              gcc-aarch64-linux-gnu 14.2 extracted locally from Debian
                        packages (no root needed): use scripts/env.sh
sexynos990-ver7.4-rc1.tar.gz   original snapshot (264 MB, can be removed later)
artifacts/
  boot-c2s.img                 **the single flashable image** (rebuilt by scripts/build_bootimg.sh)
  boot-unpacked/               ramdisk + header.json/id (+ kernel/dtb copies)
  kernel-9397a7287f31.Image    original working mainline Image (7.4.0-rc1-g9397a7287f31-dirty)
  ramdisk-9397a7287f31.img     pmOS initramfs (zstd cpio)
  c2s.dtb / c2s.dts            recovered working device tree (decompiled from boot image)
  config-9397a7287f31          recovered kernel config (IKCONFIG)
  logs-2026-12-08/             sanitized dmesg/journal/regulator summary from the last dev boot
  CHECKSUMS.sha256
scripts/
  bootimg.py                   unpack/repack Android boot v2 image (verified roundtrip)
  env.sh                       toolchain environment
docs/
  repo-audit.md                review of the upstream repo, branches, what is/isn't supported
  recovered-from-bootimg.md    what was recovered from the last working boot image
  gap-analysis.md              delta between current source branch and working kernel
  boot-chain-and-flash.md      how the phone is booted/flashed (from previous notes)
```

## State summary

* `Sota4Ever/sexynos990-mainline` @ `ver7.4-rc1` is a mainline 7.4-rc1 tree with
  WIP Exynos 990 driver work and upstream DTS for `c1s` (Note 20 5G), `r8s`
  (S20 FE), `x1s`/`x1slte` (S20). There is **no c2s DTS** on any public branch,
  and the commit that produced the last working kernel
  (`7.4.0-rc1-g9397a7287f31-dirty`, 2026-12-08) is no longer reachable on GitHub
  (force-pushed away; not in the 3 forks).
* The working boot image has been unpacked and the **full c2s DTB (107 KB,
  6309-line decompiled DTS) and the exact kernel config recovered** from it.
  Recompiling `artifacts/c2s.dts` with `dtc` reproduces `artifacts/c2s.dtb`
  byte-for-byte (md5 `ce7b1f0d7bafd3f6d6f2925efbdb94b6`).
* `exynos990-c2s.dts` has been added to the tree + `Makefile`; `make dtbs`
  builds it successfully with the recovered config.
* Kernel Image from the current `ver7.4-rc1` tree also compiles with the
  recovered config once the 3 missing config symbols are dropped
  (see `docs/gap-analysis.md`).

## Patches applied on top of ver7.4-rc1

`patches/` (all verified to apply cleanly on the pristine snapshot):

| Patch | Content |
|---|---|
| `0000` | `arch/arm64/boot/dts/exynos/exynos990-c2s.dts` (recovered working DTB decompiled) |
| `0001` | `Makefile`: `exynos990-c2s.dtb` target |
| `0002` | `ufs-exynos.c`: Exynos990 shareability macros, pre/post_link, drvdata, of_match (from branch `ufs`) |
| `0003` | `phy-exynos990-ufs.c` new file, adapted to current `samsung_ufs_phy_cfg_table` API |
| `0004` | `phy-samsung-ufs.c`: `samsung,exynos990-ufs-phy` match |
| `0005` | `phy-samsung-ufs.h`: `PWR_DESC_G4`/`PWR_MODE_HS_G4_*`, `exynos990_ufs_phy` extern |
| `0006` | `drivers/phy/samsung/Makefile`: build `phy-exynos990-ufs.o` |
| `0007` | `s6sy761_core.c`: include `linux/of.h`, input name `s6sy79a` for s6sy79a/s6sy79ac |
| `0008` | `s6sy761_i2c.c`: `samsung,s6sy79a` / `samsung,s6sy79ac` compatibles |

Still to write: `exynos-acpm-devfreq`, `sec-thermistor`, `max77705-muic` (typec)
— see `docs/gap-analysis.md`.

## GitHub

Local git repo with `origin = https://github.com/mf417/c2s-mainline.git`.
GitHub rejects account passwords for API/git-over-HTTPS; use
`GH_TOKEN=<PAT> sh scripts/push_github.sh` (repo scope) or `gh auth login`,
or push over SSH after adding `~/.ssh/id_rsa.pub` to the account.

## Build (dtb / Image)

```sh
cd linux
. ../scripts/env.sh
make olddefconfig            # config = recovered working config (needs re-copy to reset)
make -j8 dtbs                # builds arch/arm64/boot/dts/exynos/exynos990-c2s.dtb
make -j8 Image               # ~12 min on 8 cores
```

Fresh-tree setup:

```sh
cd linux && . ../scripts/env.sh
cp ../artifacts/config-9397a7287f31 .config
make olddefconfig && make -j8 dtbs Image
```

## Repack boot image with the working kernel + a new DTB

The phone boots via LK3RD (`lk3rd-c2s.img`, flashed on the boot partition with
`fastboot` after enabling mainline quirks). The boot image is Android boot v2:
kernel (arm64 raw Image) + ramdisk (zstd cpio) + dtb section.

Single flashable output: **`artifacts/boot-c2s.img`**

```sh
cd ~/projects/c2s-mainline/linux && . ../scripts/env.sh
make -j8 Image dtbs
cd .. && sh scripts/build_bootimg.sh     # packs boot-unpacked + new Image + dtb -> artifacts/boot-c2s.img
# verify, then flash (see docs/boot-chain-and-flash.md)
```

`scripts/bootimg.py unpack`/`pack` was verified to reproduce the developer's original
boot image byte-identically (md5 `353d8a88b2884187ce418d75b4c8f027`; that original is
kept on Desktop/c2s-mainline, its kernel/ramdisk/dtb are in `artifacts/`).

## Next steps

1. **DTS experiments without kernel rebuild**: repack boot image with modified
   `c2s.dts` (e.g. enable/disable nodes, regulator tweaks, add missing
   peripherals) using the working kernel from `artifacts/`.
2. **Source rebuild equivalence**: current tree lacks a few pieces the working
   kernel had: exynos990 UFS host+PHY data (available in branch `ufs`:
   `drivers/ufs/host/ufs-exynos.c`, `drivers/phy/samsung/phy-exynos990-ufs.c`),
   `exynos-acpm-devfreq`, `sec-thermistor`, `max77705-muic` typec driver, and
   `s6sy79a` touchscreen support (see `docs/gap-analysis.md`). Port/cherry-pick
   them, then verify clock-ID numbering of `samsung,exynos990.h` matches the
   recovered DTB (recovered DTS uses numeric phandles/IDs from the Dec-8 build).
3. **Clean up c2s DTS** into upstream style: split SoC nodes into the repo's
   `exynos990.dtsi`, board nodes in `exynos990-c2s.dts` (currently the
   decompiled flat tree is standalone and numeric-phandle based).
4. Work through remaining functionality (panel/DSI, WiFi/BT, audio, modem,
   camera, etc. — everything not listed as working in the 2026-12-08 logs).
