#pragma once
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
void* memset(void*, int, size_t); void* memcpy(void*, const void*, size_t); int memcmp(const void*, const void*, size_t); int strncmp(const char*, const char*, size_t); int strcmp(const char*, const char*); size_t strlen(const char*);
#ifdef __cplusplus
}
#endif
