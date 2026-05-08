"""tankLevelTooLow.py

Turn the builtin LED on for 500 ms, off for 500 ms, then on again.
"""

from machine import Pin
from utime import sleep_ms as sleep


def tank_level_too_low():
	"""Flash the builtin LED once and leave it on."""
	LED = Pin("LED", Pin.OUT)
	LED.on()
	sleep(500)
	LED.off()
	sleep(500)
	LED.on()
