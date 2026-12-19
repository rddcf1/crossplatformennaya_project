#ifndef PRACTICE_H
#define PRACTICE_H
#include <stddef.h>
#include <stdint.h>
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API __attribute__((visibility("default")))
#endif
API uint32_t rnd(uint32_t *state);
API double sum(const double *values, size_t count, double start);
API float rsqrt(float x);
/* Returns 0 on success, -1 for invalid arguments. In-place use is allowed. */
API int smooth(const double *values, double *out, size_t count, double alpha);
#endif
