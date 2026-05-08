"""picoDebug.py

Track main loop cycle rate and print cycles per second.
"""

from utime import ticks_ms as ticks
from machine import freq, ADC


_cycle_count = 0
_start_time = ticks()
_temp_adc = ADC(4)  # internal temperature sensor on RP2040

print("Current CPU frequency:", freq() // 1_000_000, "MHz")

def get_debug():
	"""Count one cycle; print cycles per second every 5000 ms."""
	global _cycle_count, _start_time
	
	_cycle_count += 1
	elapsed = ticks() - _start_time
	
	if elapsed >= 5000:
		cycles_per_second = (_cycle_count * 1000) / elapsed
		print(f"Cycles per second: {cycles_per_second:.2f}")

		# Read internal temperature sensor (RP2040)
		raw = _temp_adc.read_u16()
		voltage = (raw * 3.3) / 65535
		# Conversion from datasheet: T = 27 - (V_sense - 0.706)/0.001721
		temperature_c = 27 - (voltage - 0.706) / 0.001721
		print(f"Temperature: {temperature_c:.1f} C")
		_cycle_count = 0
		_start_time = ticks()
