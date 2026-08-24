from machine import Pin,PWM
import time

buzzer = PWM(Pin(14))
buzzer.duty_u16(0)  # Make sure the buzzer is quiet initially

def sound_alarm():
    """Outputs an audible beep sequence to the speaker pin."""
    for _ in range(3):
        buzzer.freq(2000)      # Set audio frequency to 2000Hz (High-pitched beep)
        buzzer.duty_u16(32768) # Turn on audio at 50% volume
        time.sleep(0.15)
        buzzer.duty_u16(0)     # Mute
        time.sleep(0.10)