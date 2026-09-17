"""tank_level_too_low.py

Turn the builtin LED on for 500 ms, off for 500 ms, then on again.
"""

from machine import Pin
from utime import sleep_ms as sleep

from hardware import PIN_INDICATOR

def tank_level_too_low():
	"""Flash the indicator LED once and leave it on."""
	led = Pin(PIN_INDICATOR, Pin.OUT)
	led.on()
	sleep(500)
	led.off()
	sleep(500)
	led.on()
