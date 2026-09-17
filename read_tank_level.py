"""read_tank_level.py

Read a tank level switch on GP22 and return a boolean.

The input is two leads that will be connected by the liquid in the tank, using the Pico's internal
pull-up resistor. A grounded input means empty; a high input means not empty.
"""

import machine

from hardware import PIN_TANK_LEVEL


# GPIO is used as a digital input with an internal pull-up.
tank_level_pin = machine.Pin(PIN_TANK_LEVEL, machine.Pin.IN, machine.Pin.PULL_UP)


def read_tank_level():
	"""Return True when the tank is not empty, False when it is empty."""
	return tank_level_pin.value() == 1


if __name__ == "__main__":
	print(read_tank_level())
