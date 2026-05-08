"""runPump.py

Pump PWM control.
"""

from machine import Pin, PWM


PUMP_PWM_PIN = 0
PUMP_PWM_FREQUENCY = 1000

pump_pwm = PWM(Pin(PUMP_PWM_PIN))
pump_pwm.freq(PUMP_PWM_FREQUENCY)


def set_pump_duty(duty_percent):
	"""Set pump PWM duty cycle (0-100 percent)."""
	pump_pwm.duty_u16(int((duty_percent * 65535) / 100))


def stop_pump():
	"""Turn off the pump PWM."""
	pump_pwm.duty_u16(0)

