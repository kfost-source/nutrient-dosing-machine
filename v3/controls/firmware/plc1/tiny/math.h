#pragma once
#ifdef __cplusplus
extern "C" {
#endif
float fabsf(float); float fminf(float, float); float fmaxf(float, float); float powf(float, float); float log10f(float); float logf(float); float expf(float); float sinf(float); float sqrtf(float); float floorf(float); float fmodf(float, float); double fabs(double); double floor(double);
static inline long lroundf(float x) { return (long)(x < 0 ? x - .5f : x + .5f); }
#ifdef __cplusplus
}
#endif
