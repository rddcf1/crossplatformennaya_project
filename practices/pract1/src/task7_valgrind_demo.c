#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *values = malloc(4U * sizeof *values);
    if (values == NULL) {
        return EXIT_FAILURE;
    }

    for (int i = 0; i <= 4; ++i) {
        /* Intentional bug for Valgrind: i == 4 writes past the allocation. */
        values[i] = i * 10;
    }

    printf("First value: %d\n", values[0]);

    /* Intentional leak: free(values) is omitted for the demonstration. */
    return EXIT_SUCCESS;
}
