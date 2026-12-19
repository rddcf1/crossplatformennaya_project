#ifndef COMMON_H
#define COMMON_H
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <limits.h>
#include <ctype.h>
int fail(const char *message);
int number(const char *text, int32_t *value);
int input(int32_t *value);
int arithmetic(int op, int32_t a, int32_t b, int32_t *result);
int accumulator_task(int task, const char *path);
int stack_task(int task, int32_t a, int32_t b, int32_t c);
int register_task(int task, int32_t a, int32_t b, int32_t c, const char *path, int load_only);
#endif
