"""run_pump.py

Pump PWM control.
"""

from machine import Pin, PWM
from utime import ticks_diff, ticks_ms as ticks

PUMP_PWM_FREQUENCY = 500
PRIME_DURATION_MS = 100
MIN_DUTY_PERCENT = 20.0
MAX_DUTY_PERCENT = 100.0
TPS_START_PERCENT = 55.0
TPS_STOP_PERCENT = 45.0
TPS_MAX_PERCENT = 90.0


class PumpController:
    """Control a methanol pump PWM output and solenoid."""

    def __init__(self, pwm_pin, solenoid_pin):
        self.pwm_pin = pwm_pin
        self.pump_pwm = PWM(Pin(self.pwm_pin))
        self.pump_pwm.freq(PUMP_PWM_FREQUENCY)
        self._current_duty_percent = 0.0
        self._priming = False
        self._prime_start_time = 0
        self._pump_running = False
        
        self.solenoid = Pin(solenoid_pin, Pin.OUT)
        self.solenoid.value(0)

    def update_duty(self, tps):
        """Set pump PWM duty cycle.
            every time the pump changes state from off to on it will run 100% for 0.1 seconds to prime the pump.
            if tps is > 55%, duty cycle scales with at 20% cycle at 45% TPS and increases linearly to 100% cycle at 90% TPS.
            if tps is < 45%, duty cycle is 0%.
        """

        # Hysteresis logic: turn on at 55%, stay on until drops below 45%
        if self._pump_running:
            # Pump is on - turn off if TPS drops below 45%
            if tps < TPS_STOP_PERCENT:
                self._pump_running = False
                desired_duty = 0.0
            else:
                # Keep pump on, scale duty linearly from 45% TPS to 90% TPS
                desired_duty = MIN_DUTY_PERCENT + (tps - TPS_STOP_PERCENT) * (MAX_DUTY_PERCENT - MIN_DUTY_PERCENT) / (TPS_MAX_PERCENT - TPS_STOP_PERCENT)
                desired_duty = min(MAX_DUTY_PERCENT, desired_duty)
        else:
            # Pump is off - turn on if TPS reaches 55%
            if tps >= TPS_START_PERCENT:
                self._pump_running = True
                self._priming = True
                self._prime_start_time = ticks()
                desired_duty = 100.0
            else:
                desired_duty = 0.0

        # Handle priming phase
        if self._priming:
            elapsed = ticks_diff(ticks(), self._prime_start_time)
            if elapsed >= PRIME_DURATION_MS:
                self._priming = False
                # After priming, apply normal control
                if not self._pump_running or tps < TPS_STOP_PERCENT:
                    desired_duty = 0.0
                else:
                    desired_duty = MIN_DUTY_PERCENT + (tps - TPS_STOP_PERCENT) * (MAX_DUTY_PERCENT - MIN_DUTY_PERCENT) / (TPS_MAX_PERCENT - TPS_STOP_PERCENT)
                    desired_duty = min(MAX_DUTY_PERCENT, desired_duty)
            else:
                # Still priming - maintain 100%
                desired_duty = 100.0

        self._current_duty_percent = float(desired_duty)
        self.pump_pwm.duty_u16(int((self._current_duty_percent * 65535) / 100))

        # Update solenoid state: closed (0) when priming or pump off, open (1) when running normally
        if self._pump_running and not self._priming:
            self.solenoid.value(1)
        else:
            self.solenoid.value(0)

    def stop(self):
        """Turn off the pump PWM and close solenoid."""
        self._current_duty_percent = 0.0
        self._pump_running = False
        self._priming = False
        self.pump_pwm.duty_u16(0)
        self.solenoid.value(0)

    def get_duty(self):
        """Return the last duty cycle set for the pump."""
        return self._current_duty_percent

    def is_solenoid_open(self):
        """Return True if the solenoid is currently open."""
        return bool(self.solenoid.value())
