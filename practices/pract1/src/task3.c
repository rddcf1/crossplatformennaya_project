#include <stddef.h>
#include <stdio.h>

struct data {
    char c;
    short s;
    double d;
};

#define PRINT_OFFSET(type, field) \
    printf(#field ": %zu\n", offsetof(type, field))

int main(void) {
    PRINT_OFFSET(struct data, c);
    PRINT_OFFSET(struct data, s);
    PRINT_OFFSET(struct data, d);
    printf("sizeof(struct data): %zu\n", sizeof(struct data));
    return 0;
}
