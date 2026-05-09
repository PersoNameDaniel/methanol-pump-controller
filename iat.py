"""iat.py

Control a GPIO to signal high TPS conditions to the IAT circuit.

Usage: call `send_iat_tps(tps)` with the current TPS (number).
If TPS > 90 the module will drive pin 3 low; otherwise it releases the pin
so it is not pulled to ground.
"""

from machine import Pin

# GPIO used to pull to ground when TPS is high
IAT_PIN_NUM = 3
# TPS threshold matching system behavior
IAT_TPS_START = 95.0
IAT_TPS_STOP = 90.0

# Internal state
_pin = Pin(IAT_PIN_NUM, Pin.IN)
_is_pulled = False


def iat_low_temp(tps):
    """Pull `IAT_PIN_NUM` to ground when `tps` reaches the start threshold.

    Releases the pin when `tps` falls below the stop threshold. Using separate
    start/stop constants allows a hysteresis range without changing call sites.
    """
    global _pin, _is_pulled

    try:
        value = float(tps)
    except Exception:
        return

    # Turn on (pull low) when TPS >= start threshold
    if value >= IAT_TPS_START:
        if not _is_pulled:
            _pin = Pin(IAT_PIN_NUM, Pin.OUT)
            _pin.value(0)
            _is_pulled = True
    # Turn off (release) when TPS < stop threshold
    elif value < IAT_TPS_STOP:
        if _is_pulled:
            _pin = Pin(IAT_PIN_NUM, Pin.IN)
            _is_pulled = False
