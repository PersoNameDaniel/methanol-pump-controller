"""iat.py

Control a GPIO to signal high TPS conditions to the IAT circuit.

Usage: call `IatController(pin_number).update_tps(tps)` with the current TPS.
If TPS > 90 the module will drive pin 3 low; otherwise it releases the pin
so it is not pulled to ground.
"""

from machine import Pin

# TPS threshold matching system behavior
IAT_TPS_START = 95.0
IAT_TPS_STOP = 90.0


class IatController:
    """Manage the IAT pull-down signal for high TPS conditions."""

    def __init__(self, pin_number):
        self.pin_number = pin_number
        self._pin = Pin(self.pin_number, Pin.IN)
        self._is_pulled = False

    def update_tps(self, tps):
        """Pull the IAT pin low when `tps` reaches the start threshold.

        Releases the pin when `tps` falls below the stop threshold. Using separate
        start/stop constants allows a hysteresis range without changing call sites.
        """
        try:
            value = float(tps)
        except Exception:
            return

        # Turn on (pull low) when TPS >= start threshold
        if value >= IAT_TPS_START:
            if not self._is_pulled:
                self._pin = Pin(self.pin_number, Pin.OUT)
                self._pin.value(0)
                self._is_pulled = True
        # Turn off (release) when TPS < stop threshold
        elif value < IAT_TPS_STOP:
            if self._is_pulled:
                self._pin = Pin(self.pin_number, Pin.IN)
                self._is_pulled = False
