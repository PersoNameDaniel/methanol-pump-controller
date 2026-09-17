from utime import sleep_ms as sleep, ticks_ms as ticks, ticks_add, ticks_diff

from read_tank_level import read_tank_level
from read_tps import read_tps
from tank_level_too_low import tank_level_too_low
from run_pump import set_pump_duty, stop_pump
from pico_debug import get_debug
from iat import iat_low_temp


last_tps = 0
period = 10
next_tick = ticks()

while True:
    if not read_tank_level():
        stop_pump()
        tank_level_too_low()
        break
    
    tps = read_tps()
    if tps != last_tps:
        set_pump_duty(tps)
        iat_low_temp(tps)
        last_tps = tps
    
    next_tick = ticks_add(next_tick, period)
    remaining = ticks_diff(next_tick, ticks())

    if remaining > 0:
        sleep(remaining)
    else:
        next_tick = ticks()
        
    get_debug(remaining)
