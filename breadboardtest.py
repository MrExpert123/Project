import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
led = 17

GPIO.setup(led, GPIO.OUT)

print("LED is blinking. Press Ctrl+C to stop.")



try:
    while True:
        # Turn the LED on by setting the pin to HIGH
        GPIO.output(led, GPIO.HIGH)
        time.sleep(1)  # Keep the LED on for 1 second

        # Turn the LED off by setting the pin to LOW
        GPIO.output(led, GPIO.LOW)
        time.sleep(1)  # Keep the LED off for 1 second

except KeyboardInterrupt:
    # This block is executed when you press Ctrl+C
    print("Program stopped by user.")

finally:
    # This block ensures GPIO pins are reset to a safe state
    GPIO.cleanup()
    print("GPIO cleanup complete.")

