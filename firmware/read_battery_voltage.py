"""read_battery_voltage.py

Read analog input from the battery voltage pin
and calculate the actual battery voltage using a voltage divider.
"""

import machine

class BatteryVoltageController:
    """Read the battery voltage analog input and determine if the engine is on."""
    
    # Adjust this value based on your actual hardware voltage divider!
    # For example, if you use a 47k (R1) and 10k (R2) resistor divider:
    # V_out = V_in * (R2 / (R1 + R2))  --> V_in = V_out * ((R1 + R2) / R2)
    # RATIO = 57k / 10k = 5.7. 
    # A default of 5.0 is used here assuming a max 16.5V read at 3.3V
    VOLTAGE_DIVIDER_RATIO = 5.0 

    def __init__(self, pin_number):
        self.pin_number = pin_number
        self._analog_pin = machine.ADC(self.pin_number)

    def read_voltage(self):
        """Read ADC and return calculated battery voltage."""
        raw_voltage = self._analog_pin.read_u16()  # 0..65535
        # Convert ADC reading to pin voltage (0 to 3.3V)
        pin_voltage = (raw_voltage / 65535.0) * 3.3
        # Calculate actual battery voltage based on the divider
        battery_voltage = pin_voltage * self.VOLTAGE_DIVIDER_RATIO
        return battery_voltage

    def is_engine_on(self):
        """Return True if battery voltage is > 13.0V, indicating engine is running."""
        return self.read_voltage() > 13.0

if __name__ == "__main__":
    controller = BatteryVoltageController(26)
    print("Voltage:", controller.read_voltage())
    print("Engine On:", controller.is_engine_on())
