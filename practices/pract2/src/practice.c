#include "practice.h"
#include <float.h>
#include <math.h>
#include <string.h>
/* C99 form also supported by the small TinyCC compiler in JSLinux. */
typedef char require_ieee754_float[(sizeof(float) == sizeof(uint32_t) &&
    FLT_RADIX == 2 && FLT_MANT_DIG == 24 && FLT_MAX_EXP == 128) ? 1 : -1];

uint32_t rnd(uint32_t *state) {
    uint32_t x = *state;
    if (!x) x = 2463534242u; /* xorshift cannot leave a zero state */
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return *state = x;
}
double sum(const double *values, size_t count, double start) {
    for (size_t i = 0; i < count; ++i) start += values[i];
    return start;
}
float rsqrt(float x) {
    if (isnan(x) || x < 0) return NAN;
    if (x == 0) return INFINITY;
    if (isinf(x)) return 0;
    /* Scale subnormal inputs into the normal range. */
    if (x < FLT_MIN) return rsqrt(x * 16777216.0f) * 4096.0f;
    uint32_t bits;
    float y = x;
    memcpy(&bits, &y, sizeof bits); /* no aliasing violation */
    bits = 0x5f3759dfu - (bits >> 1);
    memcpy(&y, &bits, sizeof y);
    y = y * (1.5f - (0.5f * x) * y * y); /* one Newton step */
    return y;
}
int smooth(const double *values, double *out, size_t count, double alpha) {
    if (!isfinite(alpha) || alpha < 0 || alpha > 1 ||
        (count && (!values || !out))) return -1;
    if (!count) return 0;
    out[0] = values[0];
    for (size_t i = 1; i < count; ++i)
        out[i] = alpha * values[i] + (1 - alpha) * out[i - 1];
    return 0;
}
