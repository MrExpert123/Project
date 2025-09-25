#!/usr/bin/env python3
"""Start the pump immediately. Optional duration in seconds to run then stop.
Usage:
  sudo python3 pump_start.py [seconds]
If no seconds provided, pump will be turned ON and left ON until you stop it or run pump_stop.py
"""
import time
import sys

try:
    import RPi.GPIO as GPIO
    REAL_GPIO = True
except (ImportError, RuntimeError):
    REAL_GPIO = False
    class MockGPIO:
        BCM = 'BCM'; OUT = 'OUT'; LOW = 0; HIGH = 1
        def __init__(self): self._s = {}
        def setmode(self, m): pass
        def setwarnings(self, v): pass
        def setup(self, p, m): self._s[p] = self.LOW
        def output(self, p, v): self._s[p] = v; print(f"MockGPIO: set {p} -> {v}")
        def cleanup(self): self._s.clear()
    GPIO = MockGPIO()

PUMP_PIN = 27
PUMP_ACTIVE_HIGH = True


def set_pump(on: bool):
    level = GPIO.HIGH if (PUMP_ACTIVE_HIGH and on) or (not PUMP_ACTIVE_HIGH and not on) else GPIO.LOW
    GPIO.output(PUMP_PIN, level)
    print(f"Pump set to {'ON' if on else 'OFF'}")


def main():
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(PUMP_PIN, GPIO.OUT)

    duration = None
    if len(sys.argv) > 1:
        try:
            duration = float(sys.argv[1])
        except ValueError:
            print('Invalid duration value')
            return

    try:
        set_pump(True)
        if duration:
            print(f"Running pump for {duration} seconds...")
            time.sleep(duration)
            set_pump(False)
    finally:
        # leave pump ON if no duration specified (user requested persistent ON)
        GPIO.cleanup()

if __name__ == '__main__':
    main()
