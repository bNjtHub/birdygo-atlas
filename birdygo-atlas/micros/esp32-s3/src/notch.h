#pragma once

#include <stdint.h>

typedef struct {
    double z1, z2;
} notch_state;

// scipy.signal.iirnotch(50, Q=20, fs=48000). Retain double precision
// because the poles and zeros are close together near DC.
static inline int16_t notch50(notch_state *state, int16_t x) {
    const double b0 = 0.9998364021498011;
    const double a1 = -1.999629974635848;
    const double a2 = 0.9996728042996021;
    double y = b0 * x + state->z1;
    state->z1 = a1 * (x - y) + state->z2;
    state->z2 = b0 * x - a2 * y;
    if (y >= INT16_MAX)
        return INT16_MAX;
    if (y <= INT16_MIN)
        return INT16_MIN;
    return (int16_t)(y + (y < 0 ? -0.5 : 0.5));
}
