#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define COLS 160
#define ROWS 100
#define CELL 6
#define WIDTH (COLS * CELL)
#define HEIGHT (ROWS * CELL)

static unsigned char grid[ROWS][COLS];

static void update_snow(void) {
    for (int x = 0; x < COLS; ++x) {
        if ((rand() % 100) < 18) {
            grid[0][x] = 1;
        }
    }

    for (int y = ROWS - 2; y >= 0; --y) {
        for (int x = 0; x < COLS; ++x) {
            if (!grid[y][x]) {
                continue;
            }

            if (!grid[y + 1][x]) {
                grid[y + 1][x] = 1;
                grid[y][x] = 0;
                continue;
            }

            int first = (rand() & 1) ? -1 : 1;
            int nx = x + first;
            if (nx >= 0 && nx < COLS && !grid[y + 1][nx]) {
                grid[y + 1][nx] = 1;
                grid[y][x] = 0;
                continue;
            }

            nx = x - first;
            if (nx >= 0 && nx < COLS && !grid[y + 1][nx]) {
                grid[y + 1][nx] = 1;
                grid[y][x] = 0;
            }
        }
    }
}

static void draw_snow(SDL_Renderer *renderer) {
    SDL_SetRenderDrawColor(renderer, 12, 20, 34, 255);
    SDL_RenderClear(renderer);

    SDL_SetRenderDrawColor(renderer, 245, 248, 255, 255);
    for (int y = 0; y < ROWS; ++y) {
        for (int x = 0; x < COLS; ++x) {
            if (grid[y][x]) {
                SDL_Rect r = {x * CELL, y * CELL, CELL, CELL};
                SDL_RenderFillRect(renderer, &r);
            }
        }
    }

    SDL_RenderPresent(renderer);
}

int main(void) {
    SDL_SetMainReady();
    srand((unsigned int)time(NULL));
    memset(grid, 0, sizeof grid);

    /* A small ground base so the falling cells visibly accumulate. */
    for (int x = 0; x < COLS; ++x) {
        grid[ROWS - 1][x] = 1;
    }

    if (SDL_Init(SDL_INIT_VIDEO) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return EXIT_FAILURE;
    }

    SDL_Window *window = SDL_CreateWindow(
        "Task 12 - Cellular snow",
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

    int running = 1;
    Uint32 last_update = SDL_GetTicks();
    while (running) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_QUIT ||
                (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE)) {
                running = 0;
            } else if (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_r) {
                memset(grid, 0, sizeof grid);
                for (int x = 0; x < COLS; ++x) {
                    grid[ROWS - 1][x] = 1;
                }
            }
        }

        Uint32 now = SDL_GetTicks();
        if (now - last_update >= 30U) {
            update_snow();
            last_update = now;
        }
        draw_snow(renderer);
    }

    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return EXIT_SUCCESS;
}
