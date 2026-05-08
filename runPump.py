"""runPump.py

Pump PWM control.
"""

from machine import Pin, PWM


PUMP_PWM_PIN = 0
PUMP_PWM_FREQUENCY = 1000

pump_pwm = PWM(Pin(PUMP_PWM_PIN))
pump_pwm.freq(PUMP_PWM_FREQUENCY)
_current_duty_percent = 0.0


def set_pump_duty(duty_percent):
	"""Set pump PWM duty cycle (0-100 percent)."""
	global _current_duty_percent
	_current_duty_percent = float(duty_percent)
	pump_pwm.duty_u16(int((_current_duty_percent * 65535) / 100))


def stop_pump():
	"""Turn off the pump PWM."""
	global _current_duty_percent
	_current_duty_percent = 0.0
	pump_pwm.duty_u16(0)


def get_pump_duty():
	"""Return the last duty cycle set for the pump."""
	return _current_duty_percent

