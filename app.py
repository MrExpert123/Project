import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)

SOIL_MOISTURE_PIN = 17

GPIO.setup(SOIL_MOISTURE_PIN,GPIO.IN)

while True:
    soil_moisture_value = GPIO.input(SOIL_MOISTURE_PIN)
    print("Soil moisture value", soil_moisture_value)

    time.sleep(1)
