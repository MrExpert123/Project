# import RPi.GPIO as GPIO
# import time

# GPIO.setmode(GPIO.BCM)

# SOIL_MOISTURE_PIN = 17

# GPIO.setup(SOIL_MOISTURE_PIN,GPIO.IN)

# while True:
#     soil_moisture_value = GPIO.input(SOIL_MOISTURE_PIN)
#     print("Soil moisture value", soil_moisture_value)

#     time.sleep(1)


import RPi.GPIO as GPIO
import time

SOIL_MOISTURE_PIN = 17
PUMP_PIN = 27

GPIO.setmode(GPIO.BCM)
GPIO.setup(SOIL_MOISTURE_PIN, GPIO.IN)
GPIO.setup(PUMP_PIN, GPIO.OUT)
GPIO.output(PUMP_PIN, GPIO.LOW)  # Ensure pump is off initially

try:
    print("Monitoring. Press ctrl + c to cancel")
    while True:
        if GPIO.input(SOIL_MOISTURE_PIN):
            print("No water detected! Soil is dry. PUMP water now")
            GPIO.output(PUMP_PIN, GPIO.HIGH)  # Turn pump ON
        else:
            print("Water detected! Soil is wet. DO NOT PUMP water")
            GPIO.output(PUMP_PIN, GPIO.LOW)  # Turn pump OFF

        time.sleep(1)
except KeyboardInterrupt:
        print("Exiting")
finally:
    GPIO.output(PUMP_PIN, GPIO.LOW)  # Ensure pump is off
    GPIO.cleanup() 


#         soil_moisture_value = GPIO.input(SOIL_MOISTURE_PIN)
#         print("Soil moisture value:", soil_moisture_value)

#         if soil_moisture_value == 0:
#             # Soil is dry, turn pump ON
#             GPIO.output(PUMP_PIN, GPIO.HIGH)
#             print("Pump ON")
#         else:
#             # Soil is wet, turn pump OFF
#             GPIO.output(PUMP_PIN, GPIO.LOW)
#             print("Pump OFF")

#         time.sleep(1)
# except KeyboardInterrupt:
#     pass
# finally:
#     GPIO.output(PUMP_PIN, GPIO.LOW)  # Ensure pump is off
#     GPIO.cleanup()