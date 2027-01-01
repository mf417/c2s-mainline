# Rejected experiments

- `0010-clk-exynos990-disable-auto-clock-gate-hsi1.patch` — disabling the HSI1
  auto clock gate made the kernel hang during initcalls (no USB/serial).
- `0010-clk-exynos990-hsi1-skip-drcg-sysreg.patch` — skipping the HSI1
  DRCG/MEMCLK sysreg programming did not fix the UFS errors; the real cause
  was 64-bit DMA above 4 GiB (see patch 0011).  The final tree keeps the
  stock HSI1 clock description.
