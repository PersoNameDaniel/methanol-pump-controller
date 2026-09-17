"""read_tps.py

Provide a single-call function to read analog input from GP26 (ADC0)
and return an integer 0-100 mapped linearly from 0V..3.3V.

Usage:
	from read_tps import read_tps
	value = read_tps()  # returns int 0..100
"""

import machine
from hardware import PIN_TPS

analog_pin = machine.ADC(PIN_TPS)


def read_tps():
	"""Read ADC once and return integer 0-100 mapped from 0..3.3V."""
	raw_voltage = analog_pin.read_u16()  # 0..65535
	throttle_percent = (raw_voltage * 100) / 65535
	if throttle_percent < 0:
		throttle_percent = 0
	elif throttle_percent > 100:
		throttle_percent = 100
	return throttle_percent


if __name__ == "__main__":
	print(read_tps())

