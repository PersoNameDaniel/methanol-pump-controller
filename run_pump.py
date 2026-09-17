"""run_pump.py

Pump PWM control.
"""

from machine import Pin, PWM
from utime import ticks_ms as ticks

from hardware import PIN_PUMP_PWM

PUMP_PWM_FREQUENCY = 500
PRIME_DURATION_MS = 100
MIN_DUTY_PERCENT = 20.0
MAX_DUTY_PERCENT = 100.0
TPS_START_PERCENT = 55.0
TPS_STOP_PERCENT = 45.0
TPS_MAX_PERCENT = 90.0

pump_pwm = PWM(Pin(PIN_PUMP_PWM))
pump_pwm.freq(PUMP_PWM_FREQUENCY)
_current_duty_percent = 0.0
_priming = False
_prime_start_time = 0
_pump_running = False


def set_pump_duty(tps):
	"""Set pump PWM duty cycle.
		every time the pump changes state from off to on it will run 100% for 0.1 seconds to prime the pump.
		if tps is > 55%, duty cycle scales with at 20% cycle at 45% TPS and increases linearly to 100% cycle at 90% TPS.
		if tps is < 45%, duty cycle is 0%.
	"""
	global _current_duty_percent, _priming, _prime_start_time, _pump_running
	
	# Hysteresis logic: turn on at 55%, stay on until drops below 45%
	if _pump_running:
		# Pump is on - turn off if TPS drops below 45%
		if tps < TPS_STOP_PERCENT:
			_pump_running = False
			desired_duty = 0.0
		else:
			# Keep pump on, scale duty linearly from 45% TPS to 90% TPS
			desired_duty = MIN_DUTY_PERCENT + (tps - TPS_STOP_PERCENT) * (MAX_DUTY_PERCENT - MIN_DUTY_PERCENT) / (TPS_MAX_PERCENT - TPS_STOP_PERCENT)
			desired_duty = min(MAX_DUTY_PERCENT, desired_duty)
	else:
		# Pump is off - turn on if TPS reaches 55%
		if tps >= TPS_START_PERCENT:
			_pump_running = True
			_priming = True
			_prime_start_time = ticks()
			desired_duty = 100.0
		else:
			desired_duty = 0.0
	
	# Handle priming phase
	if _priming:
		elapsed = ticks() - _prime_start_time
		if elapsed >= PRIME_DURATION_MS:
			_priming = False
			# After priming, apply normal control
			if not _pump_running or tps < TPS_STOP_PERCENT:
				desired_duty = 0.0
			else:
				desired_duty = MIN_DUTY_PERCENT + (tps - TPS_STOP_PERCENT) * (MAX_DUTY_PERCENT - MIN_DUTY_PERCENT) / (TPS_MAX_PERCENT - TPS_STOP_PERCENT)
				desired_duty = min(MAX_DUTY_PERCENT, desired_duty)
		else:
			# Still priming - maintain 100%
			desired_duty = 100.0
	
	_current_duty_percent = float(desired_duty)
	pump_pwm.duty_u16(int((_current_duty_percent * 65535) / 100))


def stop_pump():
	"""Turn off the pump PWM."""
	global _current_duty_percent
	_current_duty_percent = 0.0
	pump_pwm.duty_u16(0)


def get_pump_duty():
	"""Return the last duty cycle set for the pump."""
	return _current_duty_percent

