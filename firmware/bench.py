# Bench read, tare and calibration helper.
#
# From the REPL (Thonny, or `mpremote repl`):
#   import bench
#   bench.tare()          # no load on the bar
#   bench.cal(2.0)        # hang a known 2.0 kg, then run this
#   bench.check(1.0)      # hang a different known weight to verify
#   bench.stream()        # print readings once a second, Ctrl-C to stop
#
# Tare and factor are saved to cal.json on the ESP32, so they survive a reset.
import json
import time
from hx711 import HX711

CAL_FILE = "cal.json"
hx = HX711(dt=25, sck=26)

try:
    with open(CAL_FILE) as f:
        _c = json.load(f)
except OSError:
    _c = {"tare": 0.0, "factor": None}


def _save():
    with open(CAL_FILE, "w") as f:
        json.dump(_c, f)


def counts(n=10):
    return hx.read_avg(n) - _c["tare"]


def kg(n=10):
    if not _c["factor"]:
        return None
    return counts(n) / _c["factor"]


def tare(n=40):
    _c["tare"] = hx.read_avg(n)
    _save()
    print("tare =", round(_c["tare"]), "counts")


def cal(known_kg, n=40):
    c = counts(n)
    _c["factor"] = c / known_kg
    _save()
    print("factor =", round(_c["factor"], 1), "counts/kg  (", round(c), "counts at", known_kg, "kg )")


def check(known_kg, n=40):
    m = kg(n)
    if m is None:
        print("run cal() first")
        return
    err = (m - known_kg) / known_kg * 100
    print("read", round(m, 3), "kg vs", known_kg, "kg  error", round(err, 2), "%")


def noise(n=50):
    xs = [hx.read_raw() for _ in range(n)]
    mean = sum(xs) / n
    sd = (sum((x - mean) ** 2 for x in xs) / n) ** 0.5
    print("mean", round(mean), "sd", round(sd, 1), "counts  p-p", max(xs) - min(xs))
    if _c["factor"]:
        print("sd =", round(sd / abs(_c["factor"]) * 1000, 1), "g")


def stream(n=10, period_s=1):
    t0 = time.ticks_ms()
    while True:
        c = counts(n)
        m = c / _c["factor"] if _c["factor"] else None
        t = time.ticks_diff(time.ticks_ms(), t0) / 1000
        print("{:8.1f}s {:10.0f} counts {}".format(t, c, "" if m is None else "{:8.3f} kg".format(m)))
        time.sleep(period_s)
