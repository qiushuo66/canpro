#ifndef CANPRO_THERMAL_H
#define CANPRO_THERMAL_H

#include <stdint.h>

/* These values are decisions, not GPIO levels or measured rotor states. */
typedef enum {
    FAN_UNDECIDED,
    FAN_OFF,
    FAN_ON
} fan_request_t;

/* Valid, completed sensor sample in units of 1/16 degree Celsius.
 * If no prior request exists, pass FAN_UNDECIDED. In the dead band the
 * caller must then resolve the start-up policy before driving an output. */
fan_request_t thermal_step(int16_t temperature_x16, fan_request_t previous);

#endif
