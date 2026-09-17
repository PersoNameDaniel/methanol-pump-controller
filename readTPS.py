"""readTPS.py

Provide a single-call function to read analog input from GP26 (ADC0)
and return an integer 0-100 mapped linearly from 0V..3.3V.

Usage:
	from readTPS import read_tps
	value = read_tps()  # returns int 0..100
"""

import machine
from hardware import PIN_TPS

analogPin = machine.ADC(PIN_TPS)


def read_tps():
	"""Read ADC once and return integer 0-100 mapped from 0..3.3V."""
	rawVoltage = analogPin.read_u16()  # 0..65535
	throttlePercent = (rawVoltage * 100) / 65535
	if throttlePercent < 0:
		throttlePercent = 0
	elif throttlePercent > 100:
		throttlePercent = 100
	return throttlePercent


if __name__ == "__main__":
	print(read_tps())

