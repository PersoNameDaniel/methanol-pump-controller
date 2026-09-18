"""tank_level_too_low.py

Turn the builtin LED on for 500 ms, off for 500 ms, then on again.
"""

from machine import Pin
from utime import sleep_ms as sleep


class TankLevelIndicatorController:
    """Flash the tank-level warning indicator."""

    def __init__(self, pin_number):
        self.pin_number = pin_number
        self._led = Pin(self.pin_number, Pin.OUT)

    def flash_too_low(self):
        """Flash the indicator LED once and leave it on."""
        self._led.on()
        sleep(500)
        self._led.off()
        sleep(500)
        self._led.on()
