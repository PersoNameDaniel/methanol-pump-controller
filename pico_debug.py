"""pico_debug.py

Track main loop cycle rate and print cycles per second.
"""

from utime import ticks_diff, ticks_ms as ticks
from machine import ADC


DEBUG_INTERVAL_MS = 500


class DebugController:
    """Track loop timing and print debug information."""

    def __init__(self, temp_adc_pin=4, tps_reader=None, pump_duty_getter=None):
        self._cycle_count = 0
        self._start_time = ticks()
        self._temp_adc = ADC(temp_adc_pin)
        self._tps_reader = tps_reader
        self._pump_duty_getter = pump_duty_getter

    def get_debug(self, cycle_timing_ms=None):
        """Count one cycle; print cycles per second every 500 ms."""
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
