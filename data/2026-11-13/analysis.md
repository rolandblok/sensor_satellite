# A week on the cap, read out 2026-11-13 10:18

Firmware v1.7, flashed 2026-11-06 16:58. Soldered XIAO on VCAP, 4 F pack,
panels, indoors. Settings `cycle_s` 300, `poll_s` 300 (not the 900 default),
`v_hold` 3.50, `v_resume` 3.80, `v_floor` 3.25. No MCP111 fitted.

* `flashlog_101828.csv` - the dump, 1238 records, unchanged. 1-1207 are the 11-06 log
* `console_101828.txt` - everything the board printed while dumping
* `flashlog_101828.png` - `python tools/plot_log.py <csv> --from-seq 1209`. The
  shaded band's "900 s polls" label is hard-coded in the script; these polls were 300 s

**Vcap when found: 1.45 V** (console, cold boot over USB).

## What happened

**The week is 31 records long, and they cover about 2.5 hours on the evening of
11-06.** After that nothing was written for seven days.

| Time (11-06, ±10 min) | Records | Vcap | What |
| ---- | ------- | ---- | ---- |
| ~17:00 | 1207-1209 | 4.00-4.05 V | v1.7 flash, then two console cold boots (the 16:59 dump and one more) |
| ~17:00-17:45 | 1210-1217 | 3.98 → 3.51 V | 8 full cycles. ~-63 mV per cycle net, same as the 11-06 evening |
| ~17:48 | 1218 | 3.42 V | Below `v_hold`: hold frame drawn (`dv_cycle` -84 mV) |
| ~17:50-19:35 | 1219-1238 | 3.33 → 2.86 V | 20 held polls, **-24 mV per 300 s, steady**. Below `v_floor` from 1221 on |
| ~19:40 | — | <2.86 V | Next poll never logged. Nothing for 7 days |

The 11-06 analysis predicted this: flat every night, no recovery without the
supervisor. It came about 2 h earlier than the 21:00-22:00 estimate, because the held
drain was ~0.29 V/h, not ~0.2 V/h.

**It never came back.** No cold-boot record appears in seven days of daylight, and
any boot that got as far as `sleepFor()` would have written one (even the floor
gate logs). The cap was at 1.45 V this morning, so the panels did not even hold it
up. That is the same ending as the 2026-10-03 run (found at 2.33 V). The likely
reading is the C3 wedged around 2.8 V, drawing more than indoor light supplies. Not
measured.

## Power use

**Held, at night: ~-24 mV per 300 s ≈ 0.32 mA at 4 F** (`net_uA` -267 to -413,
median ~-320). Polls cost almost nothing (`dv_cycle` ~0). So this is the
sculpture's sleep current with no harvest, against ~0.165-0.19 mA on the bench
(2026-10-30).

**Cap size probably explains most of that gap.** If the pack is ~2.9 F rather than 4 F:

* a wake: 65 mV × 2.9 F ≈ 0.19 C, which matches the bench's ~190 mC exactly
* asleep: 24 mV / 300 s × 2.9 F ≈ 0.23 mA, near the bench 0.19 mA

One value of C fits both, so the cap is probably ~3 F. It is not proven. A DMM
in the jumper at night would settle the sleep figure directly.

**Correction to the 11-06 analysis.** In full cycles after dark (1210-1217) every
sleep still *gains* +3 to +15 mV, while held sleeps in the same darkness lose
24 mV. A held poll draws almost nothing; a full cycle pulls ~16 mA for ~9 s. So
the gain is most likely the cap **recovering from the wake's sag** (ESR /
dielectric absorption), not the panels. 11-06's "even at dusk the sleeps
gained a few mV, so the panels still covered the sleep" should be read that way:
`dv_sleep` after a full wake does not measure harvest.

## Next

1. **Fit the MCP111** (`gpio_xiao.md`). This run shows again that the node will
   not restart on its own after a dark night. Holding EN costs ~0.49 mA (R3), so
   the cap still drains overnight, but the C3 gets a clean reset when light returns.
2. Set `poll_s` 900. It changes little (polls are nearly free), but it is the
   intended normal setting.
3. Recharge and recheck the cap's capacitance. Charge it at a known current from
   the bench supply and time the rise.
