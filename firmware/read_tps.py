"""read_tps.py

Provide a single-call function to read analog input from GP26 (ADC0)
and return an integer 0-100 mapped linearly from 0V..3.3V.

Usage:
	from read_tps import TpsController
	controller = TpsController(26)
	value = controller.read_tps()  # returns int 0..100
"""

import machine


class TpsController:
    """Read the TPS analog input and convert it to a 0-100 percentage."""

    def __init__(self, pin_number):
        self.pin_number = pin_number
        self._analog_pin = machine.ADC(self.pin_number)

    def read_tps(self):
        """Read ADC once and return integer 0-100 mapped from 0..3.3V."""
        raw_voltage = self._analog_pin.read_u16()  # 0..65535
        throttle_percent = (raw_voltage * 100) // 65535
        if throttle_percent < 0:
            throttle_percent = 0
        elif throttle_percent > 100:
            throttle_percent = 100
        return throttle_percent


if __name__ == "__main__":
    controller = TpsController(26)
    print(controller.read_tps())

