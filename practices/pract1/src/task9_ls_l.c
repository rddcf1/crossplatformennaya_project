#define _POSIX_C_SOURCE 200809L

#include <dirent.h>
#include <getopt.h>
#include <grp.h>
#include <inttypes.h>
#include <pwd.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

struct item {
    char *name;
};

static int compare_items(const void *a, const void *b) {
    const struct item *ia = (const struct item *)a;
    const struct item *ib = (const struct item *)b;
    return strcmp(ia->name, ib->name);
}

static void mode_string(mode_t mode, char out[11]) {
    out[0] = S_ISDIR(mode) ? 'd' : S_ISLNK(mode) ? 'l' : '-';
    out[1] = (mode & S_IRUSR) ? 'r' : '-';
    out[2] = (mode & S_IWUSR) ? 'w' : '-';
    out[3] = (mode & S_IXUSR) ? 'x' : '-';
    out[4] = (mode & S_IRGRP) ? 'r' : '-';
    out[5] = (mode & S_IWGRP) ? 'w' : '-';
    out[6] = (mode & S_IXGRP) ? 'x' : '-';
    out[7] = (mode & S_IROTH) ? 'r' : '-';
    out[8] = (mode & S_IWOTH) ? 'w' : '-';
    out[9] = (mode & S_IXOTH) ? 'x' : '-';
    out[10] = '\0';
}

static char *join_path(const char *dir, const char *name) {
    size_t dir_len = strlen(dir);
    size_t name_len = strlen(name);
    int need_slash = dir_len > 0 && dir[dir_len - 1] != '/';
    size_t total = dir_len + (size_t)need_slash + name_len + 1U;
    char *result = malloc(total);
    if (result == NULL) {
        return NULL;
    }
    snprintf(result, total, "%s%s%s", dir, need_slash ? "/" : "", name);
    return result;
}

static void print_long_entry(const char *dir, const char *name) {
    char *path = join_path(dir, name);
    if (path == NULL) {
        perror("malloc");
        return;
    }

    struct stat st;
    if (lstat(path, &st) != 0) {
        perror(path);
        free(path);
        return;
    }

    char perms[11];
    mode_string(st.st_mode, perms);

    struct passwd *pw = getpwuid(st.st_uid);
    struct group *gr = getgrgid(st.st_gid);

    char timebuf[32] = "?";
    struct tm tm_value;
    if (localtime_r(&st.st_mtime, &tm_value) != NULL) {
        (void)strftime(timebuf, sizeof timebuf, "%b %e %H:%M", &tm_value);
    }

    printf("%s %3ju %-8s %-8s %8jd %s %s\n",
           perms,
           (uintmax_t)st.st_nlink,
           pw != NULL ? pw->pw_name : "?",
           gr != NULL ? gr->gr_name : "?",
           (intmax_t)st.st_size,
           timebuf,
           name);

    free(path);
}

static int list_directory(const char *path, int long_format) {
    DIR *dir = opendir(path);
    if (dir == NULL) {
        perror(path);
        return EXIT_FAILURE;
    }

    struct item *items = NULL;
    size_t count = 0;
    size_t capacity = 0;
    struct dirent *entry;

    while ((entry = readdir(dir)) != NULL) {
        if (entry->d_name[0] == '.') {
            continue;
        }

        if (count == capacity) {
            size_t new_capacity = capacity == 0 ? 16U : capacity * 2U;
            struct item *new_items = realloc(items, new_capacity * sizeof *new_items);
            if (new_items == NULL) {
                perror("realloc");
                closedir(dir);
                for (size_t i = 0; i < count; ++i) {
                    free(items[i].name);
                }
                free(items);
                return EXIT_FAILURE;
            }
            items = new_items;
            capacity = new_capacity;
        }

        items[count].name = strdup(entry->d_name);
        if (items[count].name == NULL) {
            perror("strdup");
            closedir(dir);
            for (size_t i = 0; i < count; ++i) {
                free(items[i].name);
            }
            free(items);
            return EXIT_FAILURE;
        }
        ++count;
    }

    (void)closedir(dir);
    qsort(items, count, sizeof *items, compare_items);

    for (size_t i = 0; i < count; ++i) {
        if (long_format) {
            print_long_entry(path, items[i].name);
        } else {
            puts(items[i].name);
        }
        free(items[i].name);
    }
    free(items);

    return EXIT_SUCCESS;
}

int main(int argc, char **argv) {
    int long_format = 0;
    int option;

    while ((option = getopt(argc, argv, "l")) != -1) {
        switch (option) {
            case 'l':
                long_format = 1;
                break;
            default:
                fprintf(stderr, "Usage: %s [-l] [directory]\n", argv[0]);
                return EXIT_FAILURE;
        }
    }

    if (argc - optind > 1) {
        fprintf(stderr, "Usage: %s [-l] [directory]\n", argv[0]);
        return EXIT_FAILURE;
    }

    return list_directory(optind < argc ? argv[optind] : ".", long_format);
}
