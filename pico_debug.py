"""pico_debug.py

Track main loop cycle rate and print cycles per second.
"""

from utime import ticks_ms as ticks
from machine import ADC
from run_pump import get_pump_duty
from read_tps import read_tps


DEBUG_INTERVAL_MS = 500
_cycle_count = 0
_start_time = ticks()
_temp_adc = ADC(4)  # internal temperature sensor on RP2040

def get_debug(cycle_timing_ms=None):
	"""Count one cycle; print cycles per second every 500 ms."""
	global _cycle_count, _start_time
	
	_cycle_count += 1
	elapsed = ticks() - _start_time
	
	if elapsed >= DEBUG_INTERVAL_MS:
		cycles_per_second = (_cycle_count * 1000) / elapsed
		print(f"Cycles per second: {cycles_per_second:.1f}")
		print(f"TPS: {read_tps():.1f}%")
		print(f"Pump duty: {get_pump_duty():.1f}%")
		if cycle_timing_ms is not None:
			if cycle_timing_ms > 0:
				print(f"Cycle finished {cycle_timing_ms} ms early")
			elif cycle_timing_ms < 0:
				print(f"Cycle finished {abs(cycle_timing_ms)} ms late")
			else:
				print("Cycle finished on time")

		# Read internal temperature sensor (RP2040)
		raw = _temp_adc.read_u16()
		voltage = (raw * 3.3) / 65535
		# Conversion from datasheet: T = 27 - (V_sense - 0.706)/0.001721
		temperature_c = 27 - (voltage - 0.706) / 0.001721
		print(f"Temperature: {temperature_c:.1f} C")
		_cycle_count = 0
		_start_time = ticks()
