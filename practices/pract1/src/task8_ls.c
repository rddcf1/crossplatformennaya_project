#define _POSIX_C_SOURCE 200809L

#include <dirent.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int compare_names(const void *a, const void *b) {
    const char *const *sa = (const char *const *)a;
    const char *const *sb = (const char *const *)b;
    return strcmp(*sa, *sb);
}

static int list_directory(const char *path) {
    DIR *dir = opendir(path);
    if (dir == NULL) {
        perror(path);
        return EXIT_FAILURE;
    }

    char **names = NULL;
    size_t count = 0;
    size_t capacity = 0;
    struct dirent *entry;

    while ((entry = readdir(dir)) != NULL) {
        if (entry->d_name[0] == '.') {
            continue;
        }

        if (count == capacity) {
            size_t new_capacity = capacity == 0 ? 16U : capacity * 2U;
            char **new_names = realloc(names, new_capacity * sizeof *new_names);
            if (new_names == NULL) {
                perror("realloc");
                closedir(dir);
                for (size_t i = 0; i < count; ++i) {
                    free(names[i]);
                }
                free(names);
                return EXIT_FAILURE;
            }
            names = new_names;
            capacity = new_capacity;
        }

        names[count] = strdup(entry->d_name);
        if (names[count] == NULL) {
            perror("strdup");
            closedir(dir);
            for (size_t i = 0; i < count; ++i) {
                free(names[i]);
            }
            free(names);
            return EXIT_FAILURE;
        }
        ++count;
    }

    if (closedir(dir) != 0) {
        perror("closedir");
    }

    qsort(names, count, sizeof *names, compare_names);
    for (size_t i = 0; i < count; ++i) {
        puts(names[i]);
        free(names[i]);
    }
    free(names);

    return EXIT_SUCCESS;
}

int main(int argc, char **argv) {
    if (argc > 2) {
        fprintf(stderr, "Usage: %s [directory]\n", argv[0]);
        return EXIT_FAILURE;
    }
    return list_directory(argc == 2 ? argv[1] : ".");
}
