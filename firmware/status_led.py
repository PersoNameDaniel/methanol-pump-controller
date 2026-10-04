"""status_led.py

Drive the addressable RGB status LED (WS2812/NeoPixel) on the indicator pin.

    off   - system off
    green - system standby, no errors
    yellow - battery voltage too low (car off, pump locked out)
    blue  - solenoid open
    red   - error (including tank level too low)
"""

from machine import Pin
from neopixel import NeoPixel

COLOR_OFF = (0, 0, 0)
COLOR_STANDBY = (0, 255, 0)
COLOR_SOLENOID_OPEN = (0, 0, 255)
COLOR_BATTERY_LOW = (255, 255, 0)
COLOR_ERROR = (255, 0, 0)


class StatusLedController:
    """Show the machine status on an addressable RGB LED."""

    def __init__(self, pin_number, led_count=1):
        self.pin_number = pin_number
        self._led_count = led_count
        self._pixels = NeoPixel(Pin(self.pin_number, Pin.OUT), led_count)
        self._current_color = None
        self._show(COLOR_OFF)

    def update(self, error=False, battery_low=False, solenoid_open=False):
        """Show the current status.

        Priority: error (red), battery low (yellow), solenoid open (blue), standby (green).
        """
        if error:
            self._show(COLOR_ERROR)
        elif battery_low:
            self._show(COLOR_BATTERY_LOW)
        elif solenoid_open:
            self._show(COLOR_SOLENOID_OPEN)
        else:
            self._show(COLOR_STANDBY)

    def off(self):
        """Turn the LED off (system off)."""
        self._show(COLOR_OFF)

    def _show(self, color):
        # Only write to the LED when the color actually changes.
        if color == self._current_color:
            return
        self._current_color = color
        for index in range(self._led_count):
            self._pixels[index] = color
        self._pixels.write()
