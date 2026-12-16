# Bench trip test: load above TRIP_KG closes the relay, and it stays closed
# until the load has been below RESET_KG for HOLD_S seconds.
# On the bench the relay contacts drive an LED or a meter, not the operator.
#
# Needs cal.json from bench.py (run bench.tare() and bench.cal() first).
# Run: mpremote run trip_test.py   (or open in Thonny and press Run)
import json
import time
from machine import Pin
from hx711 import HX711

# Bench thresholds, in kg on the test bar. Real gate values come later.
TRIP_KG = 1.0       # trip above this
RESET_KG = 0.6      # must drop below this to start the hold timer
TRIP_SAMPLES = 3    # consecutive samples over TRIP_KG before tripping
HOLD_S = 20         # stay tripped this long after load drops below RESET_KG
FAULT_TRIPS = True  # sensor read failure counts as a trip (decide for the gate later)

# Relay drive. "direct": module IN wired straight to the GPIO (active low).
# "npn": GPIO drives an NPN transistor that pulls IN low (GPIO high = relay on).
RELAY_PIN = 27
RELAY_MODE = "direct"

with open("cal.json") as f:
    cal = json.load(f)
if not cal.get("factor"):
    raise SystemExit("No calibration factor. Run bench.cal() first.")

hx = HX711(dt=25, sck=26)
if RELAY_MODE == "direct":
    relay = Pin(RELAY_PIN, Pin.OUT, value=1)
    set_relay = lambda on: relay.value(0 if on else 1)
else:
    relay = Pin(RELAY_PIN, Pin.OUT, value=0)
    set_relay = lambda on: relay.value(1 if on else 0)

tripped = False
over = 0
below_since = None
t0 = time.ticks_ms()

while True:
    now = time.ticks_ms()
    try:
        f = abs((hx.read_avg(3) - cal["tare"]) / cal["factor"])
        fault = False
    except OSError:
        f = None
        fault = True

    if fault and FAULT_TRIPS:
        over = TRIP_SAMPLES
    elif f is not None and f > TRIP_KG:
        over += 1
    else:
        over = 0

    if over >= TRIP_SAMPLES and not tripped:
        tripped = True
        print(">>> TRIP", "fault" if fault else "{:.3f} kg".format(f))

    if tripped:
        if f is not None and f < RESET_KG:
            if below_since is None:
                below_since = now
            elif time.ticks_diff(now, below_since) > HOLD_S * 1000:
                tripped = False
                below_since = None
                print("<<< RESET")
        else:
            below_since = None

    set_relay(tripped)
    t = time.ticks_diff(now, t0) / 1000
    print("{:8.1f}s {} {}".format(t, "FAULT" if fault else "{:7.3f} kg".format(f), "RELAY ON" if tripped else ""))
