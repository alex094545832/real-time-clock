from machine import Pin, I2C
import time
from PiicoDev_RV3028 import PiicoDev_RV3028
from ssd1306 import SSD1306_I2C   # or your OLED driver
from machine import Pin, I2C
i2c = I2C(0, scl=Pin(1), sda=Pin(0), freq=400000)
print(i2c.scan())


# --- I2C Setup ---


rtc = PiicoDev_RV3028()
oled = SSD1306_I2C(128, 64, rtc.i2c)

# --- Buttons ---
btn_up = Pin(2, Pin.IN, Pin.PULL_UP)
btn_down = Pin(3, Pin.IN, Pin.PULL_UP)
btn_mode = Pin(4, Pin.IN, Pin.PULL_UP)
btn_set = Pin(5, Pin.IN, Pin.PULL_UP)

# --- Buzzer ---
buzzer = Pin(14, Pin.OUT)

# --- Alarm Variables ---
alarm_hour = 7
alarm_minute = 30
alarm_enabled = True

mode = 0          # 0 = normal, 1 = set clock, 2 = set alarm
setting_part = 0  # 0 = hour, 1 = minute

# --- Display Helper ---
def show_time():
    oled.fill(0)
    oled.text(f"{rtc.hour:02d}:{rtc.minute:02d}:{rtc.second:02d}", 0, 0)

    if mode == 0:
        oled.text(f"Alarm {alarm_hour:02d}:{alarm_minute:02d}", 0, 20)
        oled.text("ON" if alarm_enabled else "OFF", 0, 40)

    elif mode == 1:
        oled.text("SET CLOCK", 0, 20)
        if setting_part == 0:
            oled.text("Hour*", 0, 40)
        else:
            oled.text("Minute*", 0, 40)

    elif mode == 2:
        oled.text("SET ALARM", 0, 20)
        if setting_part == 0:
            oled.text("Hour*", 0, 40)
        else:
            oled.text("Minute*", 0, 40)

    oled.show()

# --- Alarm Check ---
def check_alarm():
    if alarm_enabled and rtc.hour == alarm_hour and rtc.minute == alarm_minute:
        buzzer.on()
    else:
        buzzer.off()


def handle_buttons():
    global mode, setting_part, alarm_hour, alarm_minute

    # MODE button: cycle through modes
    if not btn_mode.value():
        mode = (mode + 1) % 3
        setting_part = 0
        time.sleep(0.3)

    # SET button: switch between hour/minute
    if not btn_set.value():
        setting_part = (setting_part + 1) % 2
        time.sleep(0.3)

    # UP button
    if not btn_up.value():
        if mode == 1:  # set clock
            rtc.getDateTime()
            if setting_part == 0:
                rtc.hour = (rtc.hour + 1) % 24
            else:
                rtc.minute = (rtc.minute + 1) % 60
            rtc.setDateTime()

        elif mode == 2:  # set alarm
            if setting_part == 0:
                alarm_hour = (alarm_hour + 1) % 24
            else:
                alarm_minute = (alarm_minute + 1) % 60

        time.sleep(0.2)

    # DOWN button
    if not btn_down.value():
        if mode == 1:  # set clock
            rtc.getDateTime()
            if setting_part == 0:
                rtc.hour = (rtc.hour - 1) % 24
            else:
                rtc.minute = (rtc.minute - 1) % 60
            rtc.setDateTime()

        elif mode == 2:  # set alarm
            if setting_part == 0:
                alarm_hour = (alarm_hour - 1) % 24
            else:
                alarm_minute = (alarm_minute - 1) % 60

        time.sleep(0.2)

# --- Main Loop ---
last_minute = -1

while True:
    # Read RTC time
    rtc.getDateTime()  # returns dict: {'hours':.., 'minutes':.., 'seconds':..}

    hour = rtc.hour
    minute = rtc.minute
    second = rtc.second

    # Update display once per minute OR when in setting mode
    if rtc.minute != last_minute or mode != 0:
        show_time()
        last_minute = rtc.minute

    # Alarm check
    check_alarm()

    # Buttons
    handle_buttons()
    time.sleep(0.2)

    time.sleep(0.5)
