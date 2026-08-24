from machine import Pin
import utime

def buzzer():
    # Initialize GPIO 15 as an output pin for the buzzer
    buzzer = Pin(14, Pin.OUT)

    # Loop forever, turning the buzzer on and off
    while True:
        buzzer.value(1000)   # Turn buzzer ON (buzz)
        utime.sleep(1)    # Wait for 1 second
        buzzer.value(0)   # Turn buzzer OFF (silent)
        utime.sleep(1)    # Wait for 1 second


buzzer()
