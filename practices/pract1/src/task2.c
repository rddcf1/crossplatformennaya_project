#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static int save_to_file(const char *filename, const uint32_t *arr, size_t size) {
    FILE *fp = fopen(filename, "wb");
    if (fp == NULL) {
        perror("fopen");
        return 0;
    }

    for (size_t i = 0; i < size; ++i) {
        /* Canonical on-disk format: big-endian, 4 bytes per value. */
        unsigned char bytes[4] = {
            (unsigned char)((arr[i] >> 24) & 0xffU),
            (unsigned char)((arr[i] >> 16) & 0xffU),
            (unsigned char)((arr[i] >> 8) & 0xffU),
            (unsigned char)(arr[i] & 0xffU)
        };

        if (fwrite(bytes, 1, sizeof bytes, fp) != sizeof bytes) {
            perror("fwrite");
            fclose(fp);
            return 0;
        }
    }

    if (fclose(fp) != 0) {
        perror("fclose");
        return 0;
    }
    return 1;
}

static int load_from_file(const char *filename, uint32_t *arr, size_t size) {
    FILE *fp = fopen(filename, "rb");
    if (fp == NULL) {
        perror("fopen");
        return 0;
    }

    for (size_t i = 0; i < size; ++i) {
        unsigned char bytes[4];
        if (fread(bytes, 1, sizeof bytes, fp) != sizeof bytes) {
            fprintf(stderr, "Unexpected end of file or read error\n");
            fclose(fp);
            return 0;
        }

        arr[i] = ((uint32_t)bytes[0] << 24) |
                 ((uint32_t)bytes[1] << 16) |
                 ((uint32_t)bytes[2] << 8) |
                 (uint32_t)bytes[3];
    }

    if (fclose(fp) != 0) {
        perror("fclose");
        return 0;
    }
    return 1;
}

static void print_array(const uint32_t *arr, size_t size) {
    for (size_t i = 0; i < size; ++i) {
        printf("%08" PRIx32 "\n", arr[i]);
    }
}

int main(void) {
    const uint32_t arr[] = {0x0aU, 1U, 2U, 3U, 4U, 5U, 6U, 7U};
    const size_t arr_size = sizeof arr / sizeof arr[0];
    uint32_t new_arr[sizeof arr / sizeof arr[0]];

    if (!save_to_file("data.bin", arr, arr_size)) {
        return EXIT_FAILURE;
    }
    if (!load_from_file("data.bin", new_arr, arr_size)) {
        return EXIT_FAILURE;
    }

    print_array(new_arr, arr_size);
    return EXIT_SUCCESS;
}
