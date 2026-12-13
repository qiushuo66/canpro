/* Host-only adapter. Input is prevalidated by the test harness. */
#include "thermal.h"

#include <errno.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv)
{
    fan_request_t state = FAN_UNDECIDED;
    for (int i = 1; i < argc; ++i) {
        char *end;
        errno = 0;
        long x = strtol(argv[i], &end, 10);
        if (errno || end == argv[i] || *end || x < INT16_MIN || x > INT16_MAX) {
            return 2;
        }
        state = thermal_step((int16_t)x, state);
        switch (state) {
        case FAN_UNDECIDED: puts("UNDECIDED"); break;
        case FAN_OFF: puts("OFF"); break;
        case FAN_ON: puts("ON"); break;
        default: return 3;
        }
    }
    return argc > 1 ? 0 : 2;
}
