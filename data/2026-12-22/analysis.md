# 2026-12-22: first night with the MCP111 hysteresis fix

Flash log dumped over USB at 15:11 (`flashlog_151101.csv`, `console_151101.txt`,
plot `flashlog_151101.png` from `tools/plot_log.py --from-seq 1378`). It covers
the lamp run of 2026-12-21 (`../2026-12-21/analysis.md`) and the night after it.

**The supervisor did its whole job:** a clean release, the firmware's hold,
and a trip at ~3.0 V. **Redraws drain the cap in about an hour**, because the window
between the cap's top under the lamp and `v_hold` is small.

## Timeline

The log has no clock. Times are counted from the first start the scope saw at
16:54:54, at ~309 s per full cycle and ~300 s per held poll, so they are approximate.

| Seq | Time (12-21) | Cap (VSENSE) | |
| --- | ------------ | ------------ | - |
| 1376-1377 | ~15:40 | 1.37-1.43 V | cold boots during the bench test, jumper off: the cap really was at ~1.4 V |
| 1378 | 16:55 | 3.51 V | release (the scope read 3.58 V; VSENSE reads ~60 mV lower) |
| 1379-1395 | to ~18:25 | up to **4.23 V** | lamp on, redraw every 300 s, net +2.5 mA tapering to +0.9 mA |
| 1396-1406 | ~18:25-19:20 | 4.20 to 3.55 V | **lamp off**, ~65 mV per cycle |
| 1407 | ~19:25 | 3.48 V | below `v_hold` 3.50: held, no redraw |
| 1408-1423 | to ~20:45 | 3.38 to 3.00 V | held polls every 300 s, 24 mV each = **0.32 mA** |
| (none) | ~20:50 | ~2.98 V | **the next poll was never logged: the MCP111 tripped**, as on the bench (2.98 V) |
| 1424 | 12-22 15:11 | 1.40 V | RESET with USB plugged in, jumper open |

## 1. The trip on the way down: seen on the sculpture

This was open after 12-21. The last record is at 3.00 V and the next one is
missing, consistent with the 2.98 V trip measured on the bench. After that, the node
was held in reset (~0.5 mA, mostly the ~10k EN pull-up) with no light, and the cap
fell to **1.40 V** by morning. At yesterday's lamp rate (~0.5 mV/s) it needs
~1.2 h of lamp to get back to the 3.57 V release.

## 2. Why the cap drained in an hour

The cap fell 4.23 to 3.48 V in ~11 cycles (~57 min). Per cycle that is ~65 mV × ~3 F
≈ **0.2 C**, which matches the 190 mC per full cycle measured on 2026-10-30
(~0.65 mA average at a 300 s cycle). The cap is not leaking:

- **The window is small.** Redraws only happen from 4.23 V down to 3.50 V:
  3 F × 0.73 V ≈ 2.2 C ≈ 11 redraws, one hour at 300 s.
- **The cap was not full.** It levelled at 4.23 V because that is what the
  panels manage under the lamp (minus the diode drop). It is rated 5.5 V,
  clamped at 5.1 V. Each extra 0.75 V is roughly another hour of redraws.
- **The cap is ~3 F, not the nominal 4 F.**

`dv_sleep_mV` reads slightly positive (+1 to +13 mV) during dark cycles. This is
the cap recovering from the droop of the redraw, not charge coming in. The real drain is
`v_boot` to `v_boot`.

## Options (none applied)

1. **`cycle_s` 900 instead of 300:** about 3 h of redraws from the same charge.
   Set it from the console with `s cycle_s 900`, no reflash needed.
2. **Redraw only on change** (for example ±0.2 °C or ±1 %RH): a wake without a refresh is
   far cheaper. Firmware change.
3. **Cut the ~0.5 mA reset cost** with a weaker EN pull-up, so a night in reset
   does not flatten the cap to ~1.4 V.
4. The held poll costs 0.32 mA, against ~0.19 mA in deep sleep. A longer `poll_s` while held
   (default 900; set to 300 here) cuts it.

`tools/plot_log.py` labels the held band "900 s polls" whatever `poll_s` is.
Here it is 300 s.
