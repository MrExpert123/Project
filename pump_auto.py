#!/usr/bin/env python3
"""
Simple pump auto-off controller:
- Turns pump ON when sensor reads DRY.
- Turns pump OFF when sensor reads WET (requires N consecutive wet samples to avoid noise).
- Enforces a max_run_seconds safety timeout.
"""

import time
import signal
import sys

# Try real GPIO, fall back to a harmless mock so you can test on a laptop
try:
    import RPi.GPIO as GPIO
    REAL_GPIO = True
except (ImportError, RuntimeError):
    REAL_GPIO = False
    class MockGPIO:
        BCM = 'BCM'
        IN = 'IN'
        OUT = 'OUT'
        LOW = 0
        HIGH = 1
        def __init__(self):
            self._pin = {}
        def setmode(self, m): pass
        def setwarnings(self, v): pass
        def setup(self, p, m): self._pin[p] = self.LOW
        def input(self, p): return self._pin.get(p, self.HIGH)
        def output(self, p, v): self._pin[p] = v
        def cleanup(self): self._pin.clear()
    GPIO = MockGPIO()

# CONFIG
SENSOR_PIN = 17         # BCM pin for soil sensor
PUMP_PIN = 27           # BCM pin controlling relay input
PUMP_ACTIVE_HIGH = True # True if GPIO.HIGH turns relay ON; False for active-low modules
SAMPLE_INTERVAL = 1   # seconds between sensor reads
WET_REQUIRED = 3        # number of consecutive wet reads required to turn pump OFF
DRY_REQUIRED = 5       # consecutive dry reads to turn pump ON
MAX_RUN_SECONDS = 300   # safety: max pump run time in seconds (0 to disable)

# runtime state
_running = True

def set_pump(on: bool):
    """Drive the relay and log state."""
    level = GPIO.HIGH if (PUMP_ACTIVE_HIGH and on) or (not PUMP_ACTIVE_HIGH and not on) else GPIO.LOW
    GPIO.output(PUMP_PIN, level)
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] set_pump -> {'ON' if on else 'OFF'}")

def read_wet():
    """Return True if sensor reports wet, False if dry.
    Assumes: GPIO.input == 0 -> water detected (wet), 1 -> no water (dry)
    Adjust if your sensor logic differs.
    """
    val = GPIO.input(SENSOR_PIN)
    return False if val else True

def stop(sig=None, frame=None):
    global _running
    print("Stopping controller...")
    _running = False

def main():
    # Setup
    GPIO.setwarnings(False)
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(SENSOR_PIN, GPIO.IN)
    GPIO.setup(PUMP_PIN, GPIO.OUT)
    # Ensure pump off at startup
    set_pump(False)

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    wet_count = 0
    dry_count = 0
    pump_on = False
    pump_on_time = None

    print("Pump auto controller started. Ctrl-C to stop.")
    try:
        while _running:
            wet = read_wet()
            if wet:
                wet_count += 1
                dry_count = 0
            else:
                dry_count += 1
                wet_count = 0

            # If pump is ON and we detect enough wet samples -> turn off
            if pump_on and wet_count >= WET_REQUIRED:
                set_pump(False)
                pump_on = False
                pump_on_time = None

            # If pump is OFF and we detect dry -> turn on
            if (not pump_on) and dry_count >= DRY_REQUIRED:
                set_pump(True)
                pump_on = True
                pump_on_time = time.time()

            # Safety: turn off if running longer than MAX_RUN_SECONDS
            if pump_on and MAX_RUN_SECONDS > 0:
                if time.time() - pump_on_time >= MAX_RUN_SECONDS:
                    print("Max run time reached; turning pump OFF for safety.")
                    set_pump(False)
                    pump_on = False
                    pump_on_time = None

            time.sleep(SAMPLE_INTERVAL)

    finally:
        # Ensure pump is off and cleanup
        try:
            set_pump(False)
        except Exception:
            pass
        GPIO.cleanup()
        print("Cleaned up and exiting.")

if __name__ == "__main__":
    main()