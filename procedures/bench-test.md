# Bench test: full bridge on a cantilever bar

**What you're building:** a homemade *bending-beam load cell*. One end of an aluminum bar is clamped to the bench, a weight hangs from the other end, and the bar bends slightly. Four strain gauges near the clamp feel that bend: 2 on top get stretched, 2 underneath get squeezed. They're wired as a *full Wheatstone bridge* (all 4 gauges active, in a square). That gives 4x the signal of a single gauge and cancels out temperature changes. This is the same type of sensor that's inside a kitchen or luggage scale, and the same layout planned for the gate's pivot bracket.

Goal: prove the gauges, HX711, ESP32 and MicroPython read chain works, and measure sensitivity, linearity, repeatability and drift before anything goes on the gate.

## What you need

From parts.md: 4× BF350-3AA gauges, HX711 module, ESP32-DevKitC-32E, GT-B500 CA glue.
From the shop:
- Bar: Eli's 10 × 2.5 × 1/8 in aluminum bar. Max test weight about 4.5 kg (10 lb). Suggested weights: calibrate with about 2–4 kg (5–9 lb), check with about half that.
- C-clamp to hold the bar to the bench as a cantilever
- 220 and 400 grit sandpaper, isopropyl alcohol (IPA), lint-free wipes
- Clear tape (for positioning the gauges), electrical or Kapton tape, soldering iron, 8 jumper wires or short pieces of hookup wire, a drill for the hanging hole
- Breadboard and jumpers, micro-USB data cable
- Multimeter
- Known weights or a luggage scale, and a hook or loop to hang them from
- Silicone RTV (to cover the gauges after testing)

Sections 1–7 run on USB only. Section 8 (power and relay) also needs, from parts.md, the 5 V buck converter and the relay module, plus:
- Milwaukee M12 battery with a lead adapter, and an inline 1 A fuse
- An LED and a 1 kΩ resistor, or just the multimeter on continuity
- Optional: a 2N3904 or 2N2222 NPN transistor and a 1 kΩ resistor, in case the relay won't release on 3.3 V drive

Wiring for every stage is in wiring.md.

## 1. Bond the gauges

![Strain gauge placement on the test bar](../diagrams/gauge-placement.png)

*Side, top and bottom views, plus how the 4 gauges form the bridge. Source: diagrams/gauge-placement.svg.*

### The gauges

![BF350-3AA strain gauges on their carrier card](../photos/bf350-gauges.jpeg)

*BF350-3AA gauges as they come. The amber square is the gauge. The grid inside it runs the long way, in the same direction the two copper leads come out, so the leads should point along the bar toward the free end. The two silver dots are the solder tabs where the leads attach. Don't bend the leads sharply at the tabs, because they break easily there.*

### Lay out the bar

See the diagram above for all measurements.


1. Clamp about 2 in of the bar to the bench (C-clamp or vise), leaving about 8 in sticking out. Put a scrap block on top so the clamp grips evenly. Mark where the bar leaves the clamp edge.
2. Drill a hole about 1/2 in from the free end, centered across the width, for a hook or a loop of cord. Always hang weights from this hole so the lever length never changes.
3. Mark a line across the bar 1 in out from the clamp edge, on both faces. That's where the gauges go. Strain is highest near the clamp, but right at the clamp edge it's uneven, so 1 in out is the sweet spot.

### Prepare the surface

4. Sand a patch about 1 × 2 in on both faces at the line. Use 220 grit, then 400 grit, sanding in an X pattern (two crossing directions). You want a dull, evenly scratched surface, because the scratches give the glue something to grip.
5. Wipe with isopropyl alcohol on a lint-free wipe, one direction only, using a fresh part of the wipe each pass, until it comes away clean. Don't touch the patch with your fingers after this, because skin oil ruins the bond.

### Glue the gauges

![BF350-3AA strain gauges glued to aluminum bar](../photos/gauges-mounted-top.jpeg)

The gauge is the thin film with the zig-zag foil pattern (the *grid*). The zig-zag lines must run **along the length of the bar**, the direction the bar stretches. Check this before gluing: the long lines of the zig-zag should point toward the clamp and the free end.


6. Place T1 and T2 on the top face, both centered on the gauge line, one above the other across the width. Leave about 1/2 in between their edges, and center the pair across the width (about equal margin to each side edge). The exact gap isn't critical, because the bar stretches evenly across its width. What matters is that both gauges sit on the same line, square to the bar, with the leads pointing toward the free end.
7. For each gauge: lay a strip of clear tape over the gauge and its leads, then peel the tape back so the gauge hangs off it, face down. Put **one small drop** of CA glue on the bar. Roll the tape back down so the gauge lands on the glue, and press firmly with your thumb through the tape for 60 s. Too much glue makes a thick, uneven layer that reads poorly.
8. Flip the bar and do C1 and C2 on the bottom face, directly under T1 and T2.
9. Wait a few minutes, then peel the tape off slowly, pulling back along the bar (not straight up).

Labels: **T1, T2** on top (stretched, "tension," when the weight pulls down), **C1, C2** underneath (squeezed, "compression").

### Protect the leads

The gauge leads are thin and break easily, and aluminum conducts electricity, so bare solder joints must not touch the bar.

10. Put a strip of electrical or Kapton tape on the bar just past the end of each gauge's leads. This is an insulating pad.
11. Solder each gauge lead to a longer jumper wire or piece of hookup wire, with the joint sitting on the tape pad. Then tape over the joints and the wires on the bar, so a tug on a wire pulls on the tape, not the gauge.
12. Label the far ends of the wires (T1-1, T1-2, C1-1 and so on). Each gauge has 2 wires, and it doesn't matter which one is "1."
13. Let the glue cure for the full 24 h before taking readings.

## 2. Multimeter checks

Before wiring the bridge:

| Check | Expect |
|---|---|
| Each gauge, lead to lead | 350 Ω ± 1 Ω, and the same as before bonding |
| Each lead to the bar (metal bar only) | Open circuit / > 20 MΩ. Anything lower means a short through the glue. |

Build the bridge on the breadboard. Each numbered breadboard row of 5 holes (a–e) is connected inside, so wires plugged into the same row are joined. That way nothing needs soldering, and mistakes are easy to fix.

![Stage A wiring: gauges to breadboard rows to HX711 to ESP32](../diagrams/breadboard-stage-a.png)

*Each gauge's 2 wires go into 2 different rows. Rows 10, 14, 18 and 22 become the 4 corners of the bridge (E+, A+, A−, E−). Leaving 3 empty rows between them keeps the wires from touching. For now, plug in only the gauge wires (holes a and b). The jumpers to the HX711 come in section 3.*

| Breadboard row | Gauge wires | Later goes to HX711 |
|---|---|---|
| Row 10 | T1-1, C2-1 | E+ |
| Row 14 | T1-2, C1-1 | A+ |
| Row 18 | C2-2, T2-1 | A- |
| Row 22 | C1-2, T2-2 | E- |

So the two paths are **E+** → T1 → **A+** → C1 → **E-** and **E+** → C2 → **A-** → T2 → **E-**. Each path has one top gauge and one bottom gauge, in opposite order. That's what makes the bending signal add up instead of cancel.

With the bridge wired and the HX711 not yet connected:

| Check | Expect |
|---|---|
| E+ to E- | about 350 Ω |
| A+ to A- | about 350 Ω |
| E+ to A+, E+ to A-, E- to A+, E- to A- | about 262 Ω each, all within about 1 Ω of each other |

The 4 corner readings being equal is the bridge balance check. If one is off, a gauge is damaged or a joint is bad.

## 3. Wire to the HX711 and ESP32

Follow the right half of the stage A diagram in section 2: one jumper from hole e of each corner row to the HX711, then 4 jumpers from the HX711 to the ESP32.

| HX711 | Goes to |
|---|---|
| E+, A+, A-, E- | Breadboard rows 10, 14, 18, 22 |
| VCC | ESP32 3V3 |
| GND | ESP32 GND |
| DT | ESP32 GPIO25 |
| SCK | ESP32 GPIO26 |

Leave B+/B- unconnected. Power the ESP32 from USB only.

With power on, check the excitation from E+ to E- (it should be about 3 V or more), and the bridge offset from A+ to A- with no load (it should be under ±3 mV). At 3.3 V the HX711's input range is about ±13 mV, so a large offset eats the measuring range.

## 4. Load the firmware

Flash MicroPython (generic ESP32 build) if the board doesn't have it yet. Then copy the three files from `firmware/` to the board:

```
mpremote cp firmware/hx711.py firmware/bench.py firmware/trip_test.py :
```

First read, from the REPL (`mpremote repl` or Thonny):

```python
import bench
bench.noise()     # raw noise with no load
bench.stream()    # Ctrl-C to stop
```

Pass: readings arrive every second without `HX711 not ready`, and pressing on the bar with a finger moves the counts by thousands, then they return when you let go. If the reading jumps by large random amounts, check grounds and keep the bridge leads short and twisted.

## 5. Tare and calibrate

### Choose and weigh the calibration weights

For the 1/8 in bar, keep every load at or under about 10 lb (4.5 kg) so the bar doesn't bend permanently.

| Weight | What to use | Used for |
|---|---|---|
| W1 | Something around 5–9 lb. A gallon jug of water is about 8.3 lb for the water plus the jug. | `bench.cal(W1)` |
| W2 | Something about half of W1, such as a half-full jug | `bench.check(W2)` |
| Step weights | Several items you can add one at a time, or a jug you fill in steps | The step test below |

- Weigh each one on a kitchen or bathroom scale first and write the weight down. A kitchen scale is more accurate for anything it can hold. The calibration can only be as accurate as these numbers.
- `bench.cal()` and `bench.check()` take **kilograms**. To convert, kg = lb ÷ 2.205 (for example, 8.5 lb = 3.85 kg).
- Hang the weights with a hook or a loop of cord through the hole. Put the hook or cord on **before** you tare, so its weight is subtracted out.

### Steps

1. Clamp the bar firmly. Always hang weights from the hole near the free end.
2. Hook or cord on, no weight: `bench.tare()`.
3. Hang your largest known weight (W1): `bench.cal(W1)`. Tare and factor are saved to `cal.json` on the board.
4. Check with a different known weight (W2, ideally about half of W1): `bench.check(W2)`. Pass: error under 2%. If it fails, re-tare and repeat. If it still fails, see linearity in section 6.
5. Step test for section 6: hang weights at about 0, 25, 50, 75 and 100% of W1, then back down. Let each step settle 10 s and record `bench.counts(40)`.

The sign of the counts doesn't matter for the trip logic (it uses the magnitude). For positive readings on a downward load, swap A+ and A-.

## 6. Performance checks

| Metric | How | Pass |
|---|---|---|
| Linearity | Fit a straight line to the up-steps. Largest deviation ÷ full scale. | < 1% |
| Hysteresis | Difference between up and down readings at the same load. | < 1% FS |
| Repeatability | Hang the same weight 5 times, re-hanging each time. Std dev ÷ reading. | < 0.5% |
| Creep | Hang max load, record at 0 s and 10 min. | < 1% FS change |
| Zero drift (time) | No load, log for 1 h. | < 0.5% FS |
| Zero drift (temp) | No load, warm the gauge area gently with a hair dryer for 30 s, then let it cool. | Returns to zero; change < 1% FS |

CA glue (not CN) is the likeliest cause of creep or drift. Note it in log.md if you see either.

## 7. Results

Date: ______ Bar: ______ (material, size) Load point distance from clamp: ______ in

| Load (kg) | Up (counts) | Down (counts) |
|---|---|---|
| 0 | | |
| | | |
| | | |
| | | |
| | | |

Tare: ______ counts  Calibration factor: ______ counts/kg  Excitation: ______ V  Bridge offset: ______ mV

| Metric | Result | Pass? |
|---|---|---|
| Linearity | | |
| Hysteresis | | |
| Repeatability | | |
| Creep (10 min) | | |
| Zero drift (1 h) | | |
| Zero drift (temp) | | |

When it's done, cover the gauges and solder joints with silicone RTV. Re-check the tare afterward, because the coating can shift it slightly.

## 8. Power and relay (stage B)

The relay contacts drive an LED or a meter, never the operator, on the bench.

![Stage B wiring: battery, fuse, buck converter, ESP32 and relay with test LED](../diagrams/power-relay-stage-b.png)

*Red is +, black is ground. The battery feeds the buck converter through the fuse, and the buck's 5 V output powers the ESP32 and the relay board. GPIO27 switches the relay. When the relay clicks on, COM and NO connect and the LED lights. The HX711 and gauges stay wired as in stage A.*

1. **Buck output.** Supply → fuse → buck IN, nothing on the output. Meter OUT+ to OUT-. Pass: 4.9–5.2 V.
2. **Run from the buck.** Unplug USB. Connect buck OUT to ESP32 5V/GND. Pass: the ESP32 power LED is on, and with USB plugged in later (buck OUT+ disconnected), `bench.check(W2)` still passes. Calibration doesn't change with the supply because the HX711 runs ratiometric from the ESP32's 3.3 V regulator.
3. **Relay release test.** From the REPL:
   ```python
   from machine import Pin
   r = Pin(27, Pin.OUT, value=1)   # should be OFF
   r.value(0)                      # should be ON (click, LED on)
   r.value(1)                      # must click OFF again
   ```
   Pass: it clicks on and off cleanly, and the module LED goes fully dark when off. If it stays on or the LED glows dimly, switch to the NPN drive in wiring.md and set `RELAY_MODE = "npn"` in trip_test.py.
4. **Reset behavior.** Hold the ESP32's EN button for 2 s, then release. Record whether the relay clicks during reset or boot. Pass: no click. (A click here would open the gate on every reboot.)
5. **Trip test.** Set `TRIP_KG` to about half of W1 and `RESET_KG` a bit lower in trip_test.py, copy it to the board, and run `mpremote run trip_test.py`.

| Check | How | Pass |
|---|---|---|
| Trips | Hang W1 | Relay on within about 1 s, `>>> TRIP` printed |
| No false trip | Hang a weight under TRIP_KG, tap the bar | Relay stays off |
| Holds | Remove the weight | Relay stays on for HOLD_S, then `<<< RESET` |
| Hold restarts | Re-hang W1 during the hold, remove again | Hold timer starts over |
| Fault trips | Unplug the HX711 DT wire while running | `FAULT`, relay on |

Response time is about TRIP_SAMPLES × 0.3 s at the HX711's default 10 samples/s. Tying the module's RATE pin high (80 samples/s) speeds that up at the cost of more noise, if the module exposes it.

Record results:

| Check | Result | Pass? |
|---|---|---|
| Buck output (V) | | |
| Cal check on buck power | | |
| Relay release (direct / NPN) | | |
| Click during reset? | | |
| Trip / no false trip / hold / restart / fault | | |
