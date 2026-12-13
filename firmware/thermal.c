#include "thermal.h"

enum { STOP_X16 = 38 * 16, START_X16 = 40 * 16 };

fan_request_t thermal_step(int16_t temperature_x16, fan_request_t previous)
{
    if (temperature_x16 >= START_X16) {
        return FAN_ON;
    }
    if (temperature_x16 <= STOP_X16) {
        return FAN_OFF;
    }
    return previous;
}
