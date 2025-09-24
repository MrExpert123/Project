import RPi.GPIO as GPIO
import time
from pprint import pprint

channel = 17
GPIO.setmode(GPIO.BCM)
GPIO.setup(channel, GPIO.IN)

def callback(channel):
    if GPIO.input(channel):
        print("No water detected!")
    else:
        print("Water detected!")

GPIO.add_event_detect(channel, GPIO.BOTH, bouncetime=100)
GPIO.add_event_callback(channel, callback)

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Exiting")
finally:
    GPIO.cleanup()