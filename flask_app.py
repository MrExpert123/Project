from flask import Flask, jsonify, render_template, request
import time
import threading
import atexit

# Try to import RPi.GPIO, fall back to a mock for development on non-RPi systems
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
            self._pin_state = {}

        def setmode(self, mode):
            pass

        def setup(self, pin, mode):
            self._pin_state[pin] = self.LOW

        def input(self, pin):
            # Return 1 (no water) by default
            return self._pin_state.get(pin, self.HIGH)

        def output(self, pin, value):
            self._pin_state[pin] = value

        def cleanup(self):
            self._pin_state = {}

    GPIO = MockGPIO()

# Configuration
SOIL_MOISTURE_PIN = 17
PUMP_PIN = 27
PUMP_ACTIVE_HIGH = True  # Set False if your relay is active-low

app = Flask(__name__)

# GPIO setup
GPIO.setmode(GPIO.BCM)
GPIO.setup(SOIL_MOISTURE_PIN, GPIO.IN)
GPIO.setup(PUMP_PIN, GPIO.OUT)
# Ensure pump is off
GPIO.output(PUMP_PIN, GPIO.HIGH if not PUMP_ACTIVE_HIGH else GPIO.LOW)


def read_soil():
    """Return True if water is detected (wet), False if dry."""
    val = GPIO.input(SOIL_MOISTURE_PIN)
    # Based on user's original logic: input()==1 => no water, input()==0 => water
    return False if val else True


def set_pump(on: bool):
    if PUMP_ACTIVE_HIGH:
        GPIO.output(PUMP_PIN, GPIO.HIGH if on else GPIO.LOW)
    else:
        GPIO.output(PUMP_PIN, GPIO.LOW if on else GPIO.HIGH)

# Automatic monitor
AUTO_MODE = False
_monitor_stop = threading.Event()

def monitor_loop(poll_interval=1.0):
    """Background loop: if AUTO_MODE enabled, run simple pump logic from app.py."""
    while not _monitor_stop.is_set():
        if AUTO_MODE:
            try:
                # from app.py logic: sensor input 1 => dry, 0 => wet
                if GPIO.input(SOIL_MOISTURE_PIN):
                    # dry -> pump on
                    set_pump(True)
                else:
                    # wet -> pump off
                    set_pump(False)
            except Exception:
                # ignore read/write errors
                pass
        _monitor_stop.wait(poll_interval)

# Start monitor thread as daemon
_monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
_monitor_thread.start()

# Ensure monitor stops on exit
def _cleanup():
    _monitor_stop.set()
    try:
        _monitor_thread.join(timeout=1)
    except Exception:
        pass
    try:
        GPIO.output(PUMP_PIN, GPIO.LOW if not PUMP_ACTIVE_HIGH else GPIO.HIGH)
    except Exception:
        pass

atexit.register(_cleanup)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/status')
def status():
    wet = read_soil()
    pump_state = None
    try:
        pump_state = GPIO.input(PUMP_PIN)
    except Exception:
        pump_state = None
    return jsonify({
        'wet': wet,
        'pump_on': (pump_state == GPIO.HIGH) if pump_state is not None else None,
        'auto_mode': AUTO_MODE,
        'timestamp': int(time.time())
    })
    return jsonify({
        'wet': wet,
        'pump_on': (pump_state == GPIO.HIGH) if pump_state is not None else None,
        'timestamp': int(time.time())
    })


@app.route('/pump', methods=['POST'])
def pump_control():
    body = request.get_json() or {}
    action = body.get('action')
    if action not in ('on', 'off'):
        return jsonify({'error': 'invalid action'}), 400
    set_pump(action == 'on')
    return jsonify({'result': 'ok', 'action': action})


@app.route('/auto', methods=['POST'])
def auto_control():
    """Enable or disable automatic pump control. Body: { "enable": true|false }"""
    body = request.get_json() or {}
    enable = bool(body.get('enable'))
    global AUTO_MODE
    AUTO_MODE = enable
    return jsonify({'result': 'ok', 'auto_mode': AUTO_MODE})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
