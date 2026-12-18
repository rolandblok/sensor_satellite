# Supervisor fitted: no clean recovery at ~2.93 V, 2026-12-18

Firmware v1.7, `cycle_s` 300, `poll_s` 300, `v_hold` 3.50, `v_resume` 3.80,
`v_floor` 3.25. Soldered sculpture. The MCP111 is on the board in the photos
taken at 15:32 and 15:39; when it was fitted is not recorded.

**In short:** the node holds and goes into reset as designed when the cap
falls. When light returned, the cap charged to 2.93 V and stuck there. The
MCP111 chattering at its trip point is the likely cause, **not yet proven**.

## Files

* `flashlog_145728.csv`, `flashlog_154120.csv` (+ `console_*`) - flash log dumps.
  The second contains the first. Records 1-1238 are the 2026-11-13 log
* `vcap_jumper_long_160132.csv` - the main run, 16:01:32-21:14, 1 sample/s.
  `ch1_V` and `ch2_V` are the two sides of the VCAP jumper
* `vcap_jumper_long2_*`, `long3_*` - continuation. `t_s` restarts at 0 in each file;
  the start time is in the name. In `long3`, **ch2 was moved at ~21:19:49** and ch1 is
  erratic after that
* `vcap_jumper_155531.csv`, `vcap_jumper_2ch_160014.csv` - short first tries. In the
  first, ch1 after 15:55:58 is a bad contact, not the cap
* `stuck_*.csv` - waveforms during the 2.93 V plateau (~21:15)
* `ch2moved_*.csv` - waveforms after ch2 was moved (~21:24)

Scope: CH1 10x, CH2 1x, 20 MHz limit. The channels differ by 10-25 mV with both
on the same node.

## Findings

**1. Untouched, the node runs on time.** Four wakes from 16:04, 306-312 s apart,
~60 mV each. The last is the LOW POWER frame, then hold. The burst of five cold boots
at ~15:28-15:33 (records 1341-1345) was most likely handling: the board was being
photographed at 15:32. The jumper sides agreed within ~20 mV all the way down.

**2. Drain while falling, no light** (3-4 F assumed):

| Range | Rate | Current | State |
| ----- | ---- | ------- | ----- |
| 3.35 -> 2.95 V | ~4.4 mV/min | 0.2-0.3 mA | held, asleep |
| 2.87 -> 2.41 V | ~8 mV/min | 0.4-0.5 mA | reset; R3 measured ~0.49 mA |

The rate changes at ~2.9 V, where the MCP111 should trip. So reset works going down.

**3. Recovery under the lamp failed.** Light on at ~20:47:50, cap at 1.71 V.

| Time | Cap | Rate |
| ---- | --- | ---- |
| 20:53-21:05 | 2.10 -> 2.84 V | ~1 mV/s (3-4 mA) |
| 21:05-21:09 | 2.84 -> 2.93 V | about half |
| 21:09-21:19 | 2.93 V | **zero** |

Something took all the panel current, ~3-4 mA. It was found at 2.96 V the same
morning after time under a light, with nothing logged since 2.87 V: probably the same
state. This is not the "gets a clean reset when light returns" that 2026-11-13 expected.

**4. On the plateau the supply jumps at kHz rates** between ~2.93 V and
2.86-2.88 V (`stuck_0.005s_div.csv`). Likely loop: the MCP111 releases at ~2.93 V, the
C3 draws current, the supply dips 45-70 mV, the MCP111 resets it, repeat. The bench
test missed this because its load was a 10k resistor, not a C3 behind the cap's
resistance.

## Not settled

* **EN was not seen during the plateau.** After ch2 was moved it read a steady
  0.04 V. If the tip was on EN that is EN held low, but the plateau was already gone
  (ch1 ~2.6 V, erratic), and where the tip was is not recorded. It neither
  proves nor rules out the chatter.
* **ch1 dropped ~0.5-1.1 V below ch2** at 15:56 and 20:47-20:51. Wiggling the probes
  fixed it. Probe contact is the main suspect; the jumper is not excluded.
* **The MCP111's VDD wire:** the photos do not show whether it ends on the XIAO side of
  the jumper, the cap side, or 3V3. VOUT on EN and VSS on GND look right. There is a
  solder blob on MTDO (GPIO7, e-paper CS) close to the GND joint.

## Next

1. Repeat the plateau with ch2 on EN. Toggling: the MCP111. Steady high: the C3 is
   stuck by itself. Steady low: something else draws the current.
2. Check the VDD wire with a DMM, USB out and jumper open: leg 3 to GND should read ~0 V
   and leg 3 should beep to VUSB, not to 3V3.
3. If EN toggles, add hysteresis: `gpio_xiao.md`, *MCP111 supervisor on EN*.
4. Until then, to recover: open the jumper, charge above ~3.9 V, close it.
