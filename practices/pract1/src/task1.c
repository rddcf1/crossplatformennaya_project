#include <stdio.h>
#include <stddef.h>

static void print_data(const void *data, size_t size) {
    const unsigned char *bytes = (const unsigned char *)data;
    for (size_t i = 0; i < size; ++i) {
        printf("0x%02x%s", (unsigned int)bytes[i], i + 1 == size ? "" : " ");
    }
    putchar('\n');
}

int main(void) {
    short s = 127;
    int i = (int)0xaabbccddU;
    long long ll = 42;
    double f = 0.5;

    printf("s: ");
    print_data(&s, sizeof s);

    printf("i: ");
    print_data(&i, sizeof i);

    printf("ll: ");
    print_data(&ll, sizeof ll);

    printf("f: ");
    print_data(&f, sizeof f);

    return 0;
}
