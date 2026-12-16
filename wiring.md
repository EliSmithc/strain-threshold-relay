# Wiring

## The big picture

The system is a chain of four parts, each passing a signal to the next:

1. **Strain gauges** are thin foil stickers glued to metal. When the metal bends a tiny bit, the foil stretches or squeezes and its resistance changes by a very small amount.
2. **HX711** is a small board that measures that tiny change and turns it into a number.
3. **ESP32** is the small computer that runs your Python code. It reads the number from the HX711 and decides whether the force is too high.
4. **Relay** is a switch the ESP32 can flip. On the gate, it will tell the operator to open. On the bench, it lights an LED or beeps your meter instead.

The **buck converter** is a power adapter. It turns the battery's 12 V into the 5 V the ESP32 and relay need.

## Words you'll see

| Term | Plain meaning |
|---|---|
| GPIO25, GPIO26... | Numbered pins on the ESP32 that your code can read or switch on and off. The number is printed next to the pin (sometimes just "25" or "G25"). |
| 3V3 | The ESP32's 3.3 V output pin. It powers the HX711. |
| 5V | The ESP32's 5 V pin. Power goes *in* here from the buck converter, or comes *out* here when the ESP32 is on USB. |
| GND | Ground, the negative / return side of every circuit. All the GND pins get connected together. |
| VCC | The positive power input on a small board. |
| DT / SCK | The HX711's two data wires. SCK is the "clock" the ESP32 ticks to ask for each bit; DT is where the HX711 sends the bits back. |
| E+ / E- | "Excitation." The HX711 sends a steady voltage out on these to power the strain gauges. |
| A+ / A- | Where the HX711 listens to the gauges' tiny output voltage (millivolts). |
| Bridge (Wheatstone bridge) | The 4 gauges wired in a square. When the bar bends, the voltage across the middle of the square changes. Using 4 gauges gives a bigger signal and cancels out temperature changes. |
| Strapping pin | A pin the ESP32 checks while starting up. Wiring things to these can stop it booting, so we avoid them. |
| IN (relay) | The relay's control wire. The ESP32 pulls it to 0 V to turn the relay on ("active low"). |
| COM / NO | The relay's switch terminals. "Common" and "Normally Open." They're disconnected until the relay turns on, then they connect, like pressing a button. |
| Dry contact | The relay's switch just connects two wires. No voltage from our circuit goes through to the gate operator. |
| Optocoupler | A tiny light-and-sensor pair inside the relay board that keeps the ESP32 electrically separate from the relay coil. |
| Fuse | A cheap wire that burns through if too much current flows, protecting the battery and wiring from a short. |
| REPL | The Python prompt (`>>>`) on the ESP32 that you get through Thonny or `mpremote repl`. |
| Diagram lines | `──` is a wire. `┬` / `┴` / `┘` are where wires join. |

## Bench (current)

The bench test happens in two stages.

- **Stage A** proves the measuring part works: gauges → HX711 → ESP32, all powered by the USB cable from your Mac. No battery yet.
- **Stage B** adds the battery, buck converter and relay. The relay switches an LED (or beeps your meter) so you can see when the gate *would* open, without touching the real gate.

### ESP32 pin map

Which wire goes to which pin on the ESP32. Every row is one wire (or a few wires sharing a pin).

| ESP32 pin | Connects to | Why this pin |
|---|---|---|
| GPIO25 | HX711 DT | Free, not a strapping pin |
| GPIO26 | HX711 SCK | Free, not a strapping pin |
| GPIO27 | Relay IN | Not a strapping pin, doesn't flicker at startup (so a reboot won't open the gate) |
| 3V3 | HX711 VCC | Runs the HX711 at the same 3.3 V as the ESP32's pins |
| 5V | Relay VCC; buck OUT+ in stage B | |
| GND | HX711 GND, relay GND, buck OUT- | Everything shares one ground |

### Bridge to HX711

The 4 gauges are labeled T1, T2 (top of the bar, stretched when you hang weight) and C1, C2 (bottom, squeezed). Each gauge has 2 wires. They're soldered into a square, and the 4 corners of the square go to the HX711:

| Corner of the square | Which gauge wires meet there | HX711 terminal |
|---|---|---|
| Top | one wire of T1 + one wire of C2 | E+ |
| Bottom | other wire of C1 + other wire of T2 | E- |
| Left middle | other wire of T1 + one wire of C1 | A+ |
| Right middle | other wire of C2 + one wire of T2 | A- |

B+ and B- on the HX711 aren't used. Leave them empty.

### Stage A: USB only

**What this shows:** The USB cable powers the ESP32. The ESP32 powers the HX711 and talks to it on two wires (pins 25 and 26). On the right, the HX711 powers the gauge square (E+ to E-) and reads its middle points (A+, A-).

Read the right side like this: power comes in at E+, splits into two paths (T1 then C1, and C2 then T2), and both paths end at E-. A+ is tapped between T1 and C1; A- is tapped between C2 and T2.

```
  USB ── ESP32 ── 3V3 ── HX711 VCC          HX711 E+ ─┬─ T1 ─┬─ C1 ─┬─ E-
               ├─ GND ── HX711 GND                    │   A+ ┘      │
               ├─ G25 ── HX711 DT                     └─ C2 ─┬─ T2 ─┘
               └─ G26 ── HX711 SCK                        A- ┘
```

That's 4 wires from the ESP32 to the HX711, and 4 wires from the HX711 to the gauges.

### Stage B: battery, buck converter, relay

**What this shows:** Top half is power. The battery goes through the fuse into the buck converter's input (IN+ / IN-). The buck's output (OUT+ / OUT-) feeds 5 V to the ESP32 and to the relay board. Pin 27 on the ESP32 is the relay's on/off control.

Bottom half is the "pretend gate." When the relay turns on, COM and NO connect, which completes the LED circuit and the LED lights. The 1 kΩ resistor limits the current so the LED doesn't burn out. Or skip the LED and put your multimeter on its continuity (beep) setting across COM and NO.

```
 M12 battery (+) ── 1 A fuse ── BUCK IN+        BUCK OUT+ ── ESP32 5V ── RELAY VCC
 M12 battery (-) ────────────── BUCK IN-        BUCK OUT- ── ESP32 GND ─ RELAY GND
                                                ESP32 G27 ── RELAY IN

 Relay contacts (bench load):   5V ── COM     NO ── 1 kΩ ── LED(+)  LED(-) ── GND
                         or:    meter on continuity across COM and NO
```

LED(+) is the longer leg. If the LED never lights, try flipping it around.

Bench supply: Milwaukee M12 battery (12.6 V full, about 10 V empty, within the buck's 4–30 V input) through a battery adapter with wire leads. Put the 1 A fuse at the adapter, since the pack can deliver very high short-circuit current. Draw is roughly 0.1 A at 12 V, so a 2 Ah pack runs about 20 h. Unplug it when done so the pack isn't run flat.

Rules for stage B:
- Check the buck output with a meter before it touches the ESP32: 4.9–5.2 V. (Meter on DC volts, red probe on OUT+, black on OUT-.)
- Don't plug in USB while the buck is feeding the 5V pin. Two power sources fighting can damage the board or your Mac's USB port. To use the REPL in stage B, disconnect the buck OUT+ wire first (leave grounds connected), then plug in USB. The 5V pin outputs USB 5 V, so the relay still runs.
- The relay contacts are a dry contact. Nothing from the ESP32 side goes to the operator terminals.

### Relay drive

**The issue in plain terms:** the relay board expects a 5 V signal, but the ESP32's pins only put out 3.3 V. "Off" for the relay means the ESP32 pin sits at 3.3 V, and that may not be quite enough to fully switch the relay off. It might stay clicked on, or its LED might glow dimly. Step 3 of section 8 in procedures/bench-test.md tests this.

- **Direct** (try first): one wire from GPIO27 to IN. Code sets the pin low (0) for relay on. `RELAY_MODE = "direct"`.
- **NPN transistor** (if direct won't switch off): a transistor is a tiny electronic switch. Here the ESP32 switches the transistor, and the transistor does the relay's switching at full 5 V. Wiring: GPIO27 → 1 kΩ resistor → transistor's middle leg (base); one outer leg (emitter) → GND; other outer leg (collector) → relay IN. Code sets the pin high (1) for relay on. `RELAY_MODE = "npn"`. Bonus: the relay stays off while the ESP32 is restarting. Check the transistor's datasheet for which outer leg is which, since it varies by part.

## Gate (later)

Operator terminal labels for the LA500UL open / hold-open input: TBD from the manual.
