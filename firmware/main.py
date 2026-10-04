from utime import sleep_ms as sleep, ticks_ms as ticks, ticks_add, ticks_diff

from hardware import PIN_IAT, PIN_INDICATOR, PIN_PUMP_PWM, PIN_SOLENOID, PIN_TANK_LEVEL, PIN_TPS
from iat import IatController
from pico_debug import DebugController
from read_tank_level import TankLevelController
from read_tps import TpsController
from run_pump import PumpController as PumpDriver
from tank_level_too_low import TankLevelIndicatorController


class MainController:
    """Drive the main pump control loop."""

    def __init__(self, period=10):
        self.last_tps = 0
        self.period = period
        self.next_tick = ticks()
        self.pump_controller = PumpDriver(PIN_PUMP_PWM, PIN_SOLENOID)
        self.tank_level_controller = TankLevelController(PIN_TANK_LEVEL)
        self.tps_controller = TpsController(PIN_TPS)
        self.indicator_controller = TankLevelIndicatorController(PIN_INDICATOR)
        self.iat_controller = IatController(PIN_IAT)
        self.debug_controller = DebugController(
            tps_reader=self.tps_controller.read_tps,
            pump_duty_getter=self.pump_controller.get_duty,
        )

    def run(self):
        """Run the main control loop until the tank level is too low."""
        while True:
            if not self.tank_level_controller.read_level():
                self.pump_controller.stop()
                self.indicator_controller.flash_too_low()
                break

            tps = self.tps_controller.read_tps()
            if tps != self.last_tps:
                self.pump_controller.update_duty(tps)
                self.iat_controller.update_tps(tps)
                self.last_tps = tps

            self.next_tick = ticks_add(self.next_tick, self.period)
            remaining = ticks_diff(self.next_tick, ticks())

            if remaining > 0:
                sleep(remaining)
            else:
                self.next_tick = ticks()

            self.debug_controller.get_debug(remaining)


if __name__ == "__main__":
    controller = MainController()
    controller.run()
