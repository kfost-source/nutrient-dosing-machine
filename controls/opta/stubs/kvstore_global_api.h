#pragma once
#include <stddef.h>
#include <stdint.h>
int kv_set(const char*, const void*, size_t, uint32_t); int kv_get(const char*, void*, size_t, size_t*);
