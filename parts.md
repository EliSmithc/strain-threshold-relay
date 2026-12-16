# Parts

| Part | Model | Key specs | Supplier / link | Price |
|---|---|---|---|---|
| Microcontroller | Espressif ESP32-DevKitC-32E (DevKitC V4) | ESP32-WROOM-32E module, 4 MB flash, no PSRAM, PCB antenna, Micro-USB, 38 header pins | [Mouser](https://www.mouser.com/en/ProductDetail/Espressif-Systems/ESP32-DevKitC-32E?qs=GedFDFLaBXFpgD0kAZWDrQ%3D%3D&countryCode=US&currencyCode=USD) | TBD |
| Load cell / strain gauge ADC | HX711 module, pre-soldered headers (4-pack) | 24-bit ADC; 2 channels (A: gain 128/64, B: gain 32); supply 2.6–5.5 V per listing (spec table says 5 V max); <1.7 mA typical; pins VCC, GND, DT, SCK, E+, E-, A+, A-, B+, B- | [Amazon B0HPT6R5LQ](https://www.amazon.com/dp/B0HPT6R5LQ) | TBD |
| 5 V buck converter | AKEYSRC DC-DC step-down module (6-pack) | Input 4–30 V (title says 5–30 V); fixed 5 V output; 3 A continuous, 4 A peak; soft-start, undervoltage lockout, thermal shutdown; 22 × 17 mm | [Amazon B0GYJDP96Q](https://www.amazon.com/dp/B0GYJDP96Q) | TBD |
| Relay output | GDKEY 1-channel 5 V relay module with optocoupler (5-pack, MK-1-Channel-relay-5V-5pcs) | 5 V DC coil; active-low trigger; optocoupler-isolated input; NO contact; contacts rated 250 VAC / 30 VDC, 10 A; status LED; screw terminals; UL listed | [Amazon B0H3HNDKL4](https://www.amazon.com/dp/B0H3HNDKL4) | TBD |
| Strain gauges | Ruiwaer BF350-3AA foil strain gauge (4-pack, model 48966-BEHPR-4) | 350 Ω; constantan foil on phenolic base; grid 7.1 × 4.5 mm; pre-wired leads; gauge factor not listed (BF350 is typically about 2.0, unverified) | [Amazon B0CNJTY2F3](https://www.amazon.com/dp/B0CNJTY2F3) | TBD |
| Strain gauge adhesive | Discount Parts Direct precision super glue kit (GT-B500) | Low-viscosity cyanoacrylate; sets in 5–30 s; full cure 24 h; bonds metal; listed waterproof; 1.06 fl oz | [Amazon B0GW54YC88](https://www.amazon.com/dp/B0GW54YC88) | TBD |

Datasheets go in datasheets/.

## ESP32-DevKitC-32E

Source: [Espressif DevKitC V4 user guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html), read 2026-12-07. The Mouser page timed out when fetched, so the Mouser part number and price still need filling in.
Board dimensions: [PDF](https://dl.espressif.com/dl/schematics/esp32_devkitc_v4_dimensions.pdf).

**Power.** Use exactly one of these: Micro-USB, the 5V pin, or the 3V3 pin. The guide says not to combine them.
**Logic level.** 3.3 V. GPIOs are not 5 V tolerant.

**Pin constraints:**
- GPIO6–11: wired to the SPI flash. Do not use.
- GPIO34, 35, 36 (VP), 39 (VN): input only, with no internal pull-ups.
- Strapping pins, which affect boot: GPIO0, 2, 5, 12, 15. Don't let external circuits pull these at reset. GPIO12 high at boot sets the wrong flash voltage.
- ADC2 pins don't work while WiFi is on. Use ADC1 (GPIO32–39) for any analog input.
- GPIO16/17 are free on this WROOM variant.
- Early V4 boards: capacitor C15 can force Download mode. Remove it if the board won't boot normally.

**Fit for this project:** Good. MicroPython supports this board directly (generic ESP32 firmware).
- HX711: any 2 free GPIOs, for example GPIO25 (DOUT) and GPIO26 (SCK).
- ADS1220: hardware SPI (VSPI: SCK 18, MISO 19, MOSI 23, CS 5) plus a DRDY input.
- Relay output: the ESP32 cannot drive a relay coil directly. Use a module with its own driver transistor or optocoupler that triggers from 3.3 V logic.
- Field power: gate operators usually supply 12/24 V, so a buck converter down to 5 V on the 5V pin is needed.
- The PCB antenna needs a plastic enclosure, or a gap in the metal, for WiFi logging. Safety logic doesn't depend on WiFi.

## HX711

- Wire the strain gauge bridge to channel A (A+/A-) at gain 128; channel B's gain of 32 is too low for a strain gauge bridge.
- Power VCC from the ESP32's 3.3 V so the DT/SCK logic levels match the ESP32's GPIO.

## 5 V buck converter

- Steps the LA500UL operator's 24 V supply down to 5 V for the ESP32's 5V pin. The ESP32's onboard 3.3 V regulator then powers the HX711.
- Put an inline fuse (about 1 A) on the 24 V input so a fault in the sensor box can't take down the operator's supply.
- 24 V sits within the 30 V max input, but leave margin for spikes from the operator's motor. Don't power the ESP32 from USB and the buck converter at the same time.

## Relay module

- Power VCC from the buck converter's 5 V output.
- Wire the NO and COM contacts to the LA500UL's open/hold-open input as a dry contact. Check the operator manual for which terminals that is.
- The input is active-low and the opto runs from 5 V, but the ESP32's GPIO high is only 3.3 V. That may not fully turn the opto off, so the relay could stay on. Test it on the bench. If it won't release, drive IN open-drain (pin low = on, released = off) or through a small NPN transistor.
- Use a GPIO that doesn't go low during boot, so a reset doesn't open the gate. GPIO27, 32 or 33 are good choices. Avoid the strapping pins (0, 2, 5, 12, 15).

## Strain gauges

- Wire all 4 gauges as a full Wheatstone bridge on the post-side pivot bracket. Put 2 on the face that stretches under wind load and 2 on the opposite face that compresses. That doubles the signal over a half bridge and cancels out temperature drift. A Poisson layout (2 along the bending axis, 2 across it) also works but gives less signal.
- Bridge excitation comes from the HX711's E+/E-, and the bridge output goes to A+/A-.
- Bonding: sand and degrease the steel, then bond with a strain-gauge adhesive (CN cyanoacrylate or epoxy). Outdoors, cover the gauges with a weatherproof coating (for example, silicone or polyurethane), and give the leads strain relief. Write up the step-by-step in procedures/.

## Strain gauge adhesive

- General-purpose CA, not a strain-gauge-grade adhesive like CN. Fine for bench tests. Outdoors, watch for zero drift and creep under sustained load, and switch to CN or epoxy if the zero wanders.
- Let it cure the full 24 h and cover it with the weatherproof coating before calibrating.
