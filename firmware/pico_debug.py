"""pico_debug.py

Track main loop cycle rate and print cycles per second.
Also drives the debug LED (PIN_DEBUG), which is used only for debug codes.
"""

from utime import ticks_diff, ticks_ms as ticks
from machine import ADC, Pin

from hardware import PIN_DEBUG


DEBUG_INTERVAL_MS = 500

# Debug LED blink code timing. A code N flashes N times, pauses, then repeats.
CODE_BLINK_ON_MS = 200
CODE_BLINK_OFF_MS = 200
CODE_GAP_MS = 1500


class DebugController:
    """Track loop timing and print debug information."""

    def __init__(self, temp_adc_pin=4, tps_reader=None, pump_duty_getter=None):
        self._led = Pin(PIN_DEBUG, Pin.OUT)
        self._led.value(0)
        self._code = 0
        self._step = 0
        self._step_start = ticks()
        self._step_duration = 0
        self._cycle_count = 0
        self._start_time = ticks()
        self._temp_adc = ADC(temp_adc_pin)
        self._tps_reader = tps_reader
        self._pump_duty_getter = pump_duty_getter

    def set_code(self, code):
        """Show a debug code on the LED: the LED flashes <code> times, pauses, and repeats.

        A code of 0 turns the LED off.
        """
        code = int(code)
        if code == self._code:
            return
        self._code = code
        if code <= 0:
            self._code = 0
            self._led.value(0)
            return
        self._step = -1
        self._advance_led(ticks())

    def clear_code(self):
        """Turn off the debug LED."""
        self.set_code(0)

    def _advance_led(self, now):
        """Move the blink pattern to its next step (non-blocking)."""
        total_steps = self._code * 2
        self._step = (self._step + 1) % total_steps
        led_on = self._step % 2 == 0
        if led_on:
            self._step_duration = CODE_BLINK_ON_MS
        elif self._step == total_steps - 1:
            self._step_duration = CODE_GAP_MS
        else:
            self._step_duration = CODE_BLINK_OFF_MS
        self._led.value(1 if led_on else 0)
        self._step_start = now

    def _update_led(self):
        """Advance the blink pattern when the current step has elapsed."""
        if self._code == 0:
            return
        now = ticks()
        if ticks_diff(now, self._step_start) >= self._step_duration:
            self._advance_led(now)

    def get_debug(self, cycle_timing_ms=None):
        """Count one cycle; print cycles per second every 500 ms."""
        self._update_led()
        self._cycle_count += 1
        elapsed = ticks_diff(ticks(), self._start_time)

        if elapsed >= DEBUG_INTERVAL_MS:
            cycles_per_second = (self._cycle_count * 1000) / elapsed
            print(f"Cycles per second: {cycles_per_second:.1f}")
            if self._tps_reader is not None:
                print(f"TPS: {self._tps_reader():.1f}%")
            if self._pump_duty_getter is not None:
                print(f"Pump duty: {self._pump_duty_getter():.1f}%")

            if cycle_timing_ms is not None:
                if cycle_timing_ms > 0:
                    print(f"Cycle finished {cycle_timing_ms} ms early")
                elif cycle_timing_ms < 0:
                    print(f"Cycle finished {abs(cycle_timing_ms)} ms late")
                else:
                    print("Cycle finished on time")

            # Read internal temperature sensor (RP2040)
            raw = self._temp_adc.read_u16()
            voltage = (raw * 3.3) / 65535
            # Conversion from datasheet: T = 27 - (V_sense - 0.706)/0.001721
            temperature_c = 27 - (voltage - 0.706) / 0.001721
            print(f"Temperature: {temperature_c:.1f} C")
            self._cycle_count = 0
            self._start_time = ticks()
