# Minimal HX711 driver for MicroPython on ESP32.
# Channel A, gain 128 (25 clock pulses per read).
from machine import Pin, disable_irq, enable_irq
import time


class HX711:
    def __init__(self, dt=25, sck=26, timeout_ms=500):
        self.dt = Pin(dt, Pin.IN, Pin.PULL_UP)  # pull-up: a disconnected DT reads "not ready"
        self.sck = Pin(sck, Pin.OUT, value=0)
        self.timeout_ms = timeout_ms

    def ready(self):
        return self.dt.value() == 0

    def read_raw(self):
        t0 = time.ticks_ms()
        while self.dt.value():
            if time.ticks_diff(time.ticks_ms(), t0) > self.timeout_ms:
                raise OSError("HX711 not ready")
        # SCK high for more than 60 us powers the HX711 down,
        # so block interrupts while clocking.
        irq = disable_irq()
        v = 0
        for _ in range(24):
            self.sck.on()
            self.sck.off()
            v = (v << 1) | self.dt.value()
        self.sck.on()
        self.sck.off()  # 25th pulse: channel A, gain 128 next read
        enable_irq(irq)
        if v & 0x800000:
            v -= 0x1000000
        return v

    def read_avg(self, n=10):
        return sum(self.read_raw() for _ in range(n)) / n

    def power_down(self):
        self.sck.on()
        time.sleep_us(80)

    def power_up(self):
        self.sck.off()
