# 2026-12-21: MCP111 hysteresis fix: bench pass, and a clean lamp recovery

The fix for the 2.93 V stall of 2026-12-18 (`../2026-12-18/analysis.md`) is
fitted on the sculpture and works: release at ~3.57 V and trip at ~2.98 V, with
no chatter. The cap went from 2.0 V to 4.1 V under the lamp without stalling.

## What was built

```
5V pin (XIAO side) --[ R1 150k ]--+-------- 3 VDD
                                  +--[ R2 1M ]-- 1 VOUT / EN
```

The direct wire from leg 3 to 5V is replaced by R1, and R2 goes from leg 3 to
EN. There is no 100 nF on VDD yet. The values come from parts on hand. Holding
the node in reset, VOUT pulls VDD down through R2, so the release point moves
up. With the node running, EN is at ~3.3 V and the trip point moves down
only slightly.

Calculated: release ~3.5-3.65 V, trip ~3.05-3.15 V.
**Measured: release 3.57 V, trip 2.98 V.**

## Files

| File | What |
| ---- | ---- |
| `en_01_pos_154046.csv`, `en_02_neg_154049.csv` | Bench, supply current limit too low: EN rises at ~3.6 V, the supply sags, EN falls at ~2.95 V, every ~60 ms |
| `en_01_pos_154423.csv`, `en_02_neg_154540.csv` | Bench, higher limit: one clean rise, one clean fall (the pass) |
| `ch1_band_*.csv` | CH1 noise band, 0.5/5/50 ms/div, jumper off, cap alone |
| `lamp_155009.csv` | Lamp recovery on the sculpture, 1 s rows (`tools/scope_lamp_log.py`) |

The edge captures are from `tools/scope_en_watch.py`: CH1 is the supply, CH2 is EN, 20 ms/div, triggered on EN at 1.5 V.

## 1. Bench test, jumper off (pass)

The lab supply goes through 10 Ω into the XIAO-side jumper pin. CH1 is on that
pin, CH2 on EN.

- **Current limit too low:** EN rose at ~3.55-3.66 V. The ESP's start-up current then
  pulled the supply down to the trip point, and EN fell at ~2.9-3.0 V,
  every ~60 ms. That is the current limit, not chatter: each cycle swings the
  full ~0.6 V of hysteresis.
- **Limit raised:** EN rose **once at 3.57 V** and stayed high through the
  start-up dip, which reached 3.08 V (~0.4 V across the 10 Ω). Turning the
  supply down, EN fell **once at 2.98 V**. No flicker on either edge.

With the jumper off, the firmware reads VSENSE (GPIO3) on the cap side, which
was disconnected. So the node saw a dead cap and did not redraw. That was expected.

## 2. CH1 "band" is probe noise

With the jumper off, the cap alone showed a ~76-80 mV peak-to-peak band at every
timebase. It has no period, so it is the 10x probe's noise plus its long ground lead, not ripple.
The average is correct. Use 1x and a ground spring for small signals.

Drain with the jumper off was 0.75-0.9 mV/s; with it on, ~0.55 mV/s. The XIAO in reset (~0.5 mA)
is not the extra drain.

## 3. Lamp recovery on the sculpture (pass)

Jumper on, no USB, lamp on the panels, from ~1.7 V. CH1 is the cap side of the jumper
(10x), CH2 is EN (1x).

| Clock | Cap | |
| ----- | --- | - |
| 16:01 | 1.92 V | climbing ~0.5 mV/s (~1.5 mA net into ~3 F) |
| 16:32 | 2.94 V | **past the 2.93 V stall point of 12-18, without slowing** |
| **16:54:54** | **3.58 V, 26 mV dip** | **first start**, the display redraws |
| 17:00:09 | 3.63 V, dip | wake, 315 s later |
| 17:05:14 | 3.74 V, dip | wake |
| 17:09:53 | 3.82 V | above `v_resume` 3.80 V |
| 17:57 | 4.07-4.12 V | both probes reseated: EN steady at 3.32 V |

Each wake costs 25-30 mV and the lamp puts back more between wakes, so the cap
keeps rising.

**Probe trouble, not cap behaviour:**
- **CH2 was not on EN until 17:56.** It reads a flat 0.04 V before that, so
  this run did not capture the EN edge. The first start shows up only as the CH1 dip at
  3.58 V, which matches the bench release.
- **At 17:10:40, CH1 dropped from 3.73 V to 2.48 V in 2 s.** The cap cannot
  lose ~4 C that fast (that would take ~2 A), so the probe lost contact. Until it was
  reseated at ~17:57, CH1 read ~0.9-1 V low. The 5-minute wake dips carried on
  at an indicated 2.8-2.9 V, below the trip point, so those readings could not have been real.
  After reseating it reads 4.07 V, which fits 3.82 V plus ~45 min of charge.
- CH2 was fiddly on reconnecting, with a brief drop to 0 V at 17:57:38. At a cap of 4.07 V
  this is contact, not a reset. Clip it to the EN pad, rather than holding the tip on it.

## Unsettled

- **The trip on the way down has not been seen on the sculpture.** *Seen that
  night: the last poll was at 3.00 V, see `../2026-12-22/analysis.md`.* The bench
  shows 2.98 V. On the sculpture it needs a dark discharge (overnight, lamp off,
  then lamp on in the morning).
- **The 100 nF on VDD is not fitted.** It is not needed so far.
- **Holding reset still costs ~0.49 mA**, mostly the ~10k EN pull-up. That is
  acceptable now that recovery works. A weaker pull-up would cut it.

## Next

1. An overnight dark run with `tools/scope_lamp_log.py`. Check for a single clean trip at
   ~2.98 V, then recovery.
2. Watch the redraws for a day of normal running.
