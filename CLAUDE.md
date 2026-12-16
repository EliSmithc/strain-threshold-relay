# Driveway Gate Strain Gauge

## Goal
Sense wind load on the driveway gate with a strain gauge. When force is too high, open the gate and keep it open to prevent damage or getting stuck.

## Hardware
- Operator: LiftGate light commercial LA500UL linear arm, pivots on gate and on post.
- Sensing point: post-side pivot bracket (full bridge near the base, or a load pin at the pivot).
- Signal chain: strain gauge -> HX711 or ADS1220 -> ESP32 -> relay into the operator's open / hold-open input.

## Firmware
- MicroPython on ESP32 (Eli knows Python).
- Safety logic runs locally on the MCU and must not depend on network.
- Optional backend later: Home Assistant / InfluxDB for logging.

## Calibration
- Calibrate with a known pull using a scale; record raw readings and computed factor in procedures/calibration.md.

## Notes layout
- parts.md: part, model, key specs, supplier/link, price. Datasheets in datasheets/.
  - One combined table, then a notes section per part. Key specs: only specs that matter for performance or testing, no marketing filler. Use clean /dp/ASIN links.
- wiring.md: pinout, diagram photo, operator terminal labels.
- procedures/: gauge bonding, calibration, install and testing.
- log.md: dated journal of work, measurements, problems.
- Commit photos alongside notes.
