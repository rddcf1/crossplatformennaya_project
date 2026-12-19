#include <stdio.h>
#include <stdlib.h>

int main(void) {
    int *values = malloc(4U * sizeof *values);
    if (values == NULL) {
        return EXIT_FAILURE;
    }

    for (int i = 0; i < 4; ++i) {
        /* Only valid indices: 0..3. */
        values[i] = i * 10;
    }

    printf("First value: %d\n", values[0]);

    free(values);
    return EXIT_SUCCESS;
}
