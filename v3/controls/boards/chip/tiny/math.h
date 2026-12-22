#pragma once
#ifdef __cplusplus
extern "C" {
#endif
float fabsf(float); float fminf(float,float); float fmaxf(float,float); float powf(float,float); float log10f(float); float floorf(float); float fmodf(float,float); static inline long lroundf(float x) { return (long)(x < 0 ? x - .5f : x + .5f); }
#ifdef __cplusplus
}
#endif
