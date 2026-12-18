# Log

## 2026-12-14

- Started bench setup. Wrote wiring.md (stage A USB-only read chain, stage B buck + relay into LED/meter) and firmware/ (hx711.py driver, bench.py tare/cal helper, trip_test.py threshold + hold-open relay logic).
- Parts on hand: TBD (confirm against parts.md).
- Bench DC supply for stage B: Milwaukee M12 battery via adapter, 1 A fuse at the adapter.
- Test bar: 10 × 2.5 × 1/8 in aluminum. Max test load about 4.5 kg (10 lb); expected about 6 mV bridge output at that load.
- Added calibration weight guidance to bench-test.md section 5 (W1 5–9 lb, W2 about half, weigh on a scale, lb to kg).
- Added gauge placement diagram (diagrams/gauge-placement.png/.svg) and gauge photo (photos/bf350-gauges.jpeg) to bench-test.md section 1.

## 2026-12-16

- Replaced the text wiring diagrams with images: diagrams/breadboard-stage-a.png (gauges to breadboard rows 10/14/18/22 to HX711 to ESP32) and diagrams/power-relay-stage-b.png. Gauge wire labels are now T1-1/T1-2 etc. (were -a/-b).
