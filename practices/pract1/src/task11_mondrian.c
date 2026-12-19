#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define WIDTH 900
#define HEIGHT 700
#define MAX_CUTS 8

static int compare_ints(const void *a, const void *b) {
    int ia = *(const int *)a;
    int ib = *(const int *)b;
    return (ia > ib) - (ia < ib);
}

static int random_between(int min_value, int max_value) {
    return min_value + rand() % (max_value - min_value + 1);
}

static void choose_color(SDL_Renderer *renderer, int r) {
    if (r < 58) {
        SDL_SetRenderDrawColor(renderer, 244, 242, 232, 255);
    } else if (r < 72) {
        SDL_SetRenderDrawColor(renderer, 214, 38, 30, 255);
    } else if (r < 86) {
        SDL_SetRenderDrawColor(renderer, 24, 63, 155, 255);
    } else {
        SDL_SetRenderDrawColor(renderer, 242, 196, 38, 255);
    }
}

static void make_cuts(int *cuts, int count, int max_value) {
    cuts[0] = 0;
    cuts[count - 1] = max_value;
    for (int i = 1; i < count - 1; ++i) {
        cuts[i] = random_between(70, max_value - 70);
    }
    qsort(cuts + 1, (size_t)(count - 2), sizeof cuts[0], compare_ints);
}

int main(void) {
    SDL_SetMainReady();
    srand((unsigned int)time(NULL));

    if (SDL_Init(SDL_INIT_VIDEO) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return EXIT_FAILURE;
    }

    SDL_Window *window = SDL_CreateWindow(
        "Task 11 - Mondrian variation",
        SDL_WINDOWPOS_CENTERED,
        SDL_WINDOWPOS_CENTERED,
        WIDTH,
        HEIGHT,
        SDL_WINDOW_SHOWN);
    if (window == NULL) {
        fprintf(stderr, "SDL_CreateWindow: %s\n", SDL_GetError());
        SDL_Quit();
        return EXIT_FAILURE;
    }

    SDL_Renderer *renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC);
    if (renderer == NULL) {
        renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE);
    }
    if (renderer == NULL) {
        fprintf(stderr, "SDL_CreateRenderer: %s\n", SDL_GetError());
        SDL_DestroyWindow(window);
        SDL_Quit();
        return EXIT_FAILURE;
    }

    int x_count = random_between(5, MAX_CUTS);
    int y_count = random_between(5, MAX_CUTS);
    int xs[MAX_CUTS];
    int ys[MAX_CUTS];
    make_cuts(xs, x_count, WIDTH);
    make_cuts(ys, y_count, HEIGHT);

    int colors[MAX_CUTS][MAX_CUTS];
    for (int y = 0; y < y_count - 1; ++y) {
        for (int x = 0; x < x_count - 1; ++x) {
            colors[y][x] = rand() % 100;
        }
    }

    int running = 1;
    while (running) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_QUIT ||
                (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE)) {
                running = 0;
            }
        }

        SDL_SetRenderDrawColor(renderer, 245, 245, 240, 255);
        SDL_RenderClear(renderer);

        for (int y = 0; y < y_count - 1; ++y) {
            for (int x = 0; x < x_count - 1; ++x) {
                SDL_Rect cell = {
                    xs[x] + 5,
                    ys[y] + 5,
                    xs[x + 1] - xs[x] - 10,
                    ys[y + 1] - ys[y] - 10
                };
                if (cell.w > 0 && cell.h > 0) {
                    choose_color(renderer, colors[y][x]);
                    SDL_RenderFillRect(renderer, &cell);
                }
            }
        }

        SDL_SetRenderDrawColor(renderer, 15, 15, 15, 255);
        for (int x = 1; x < x_count - 1; ++x) {
            SDL_Rect line = {xs[x] - 5, 0, 10, HEIGHT};
            SDL_RenderFillRect(renderer, &line);
        }
        for (int y = 1; y < y_count - 1; ++y) {
            SDL_Rect line = {0, ys[y] - 5, WIDTH, 10};
            SDL_RenderFillRect(renderer, &line);
        }

        SDL_RenderPresent(renderer);
    }

    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return EXIT_SUCCESS;
}
