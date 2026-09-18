"""read_tank_level.py

Read a tank level switch on GP22 and return a boolean.

The input is two leads that will be connected by the liquid in the tank, using the Pico's internal
pull-up resistor. A grounded input means empty; a high input means not empty.
"""

import machine


class TankLevelController:
    """Read the tank-level switch state."""

    def __init__(self, pin_number):
        self.pin_number = pin_number
        self._tank_level_pin = machine.Pin(
            self.pin_number,
            machine.Pin.IN,
            machine.Pin.PULL_UP,
        )

    def read_level(self):
        """Return True when the tank is not empty, False when it is empty."""
        return self._tank_level_pin.value() == 1


if __name__ == "__main__":
    controller = TankLevelController(22)
    print(controller.read_level())
