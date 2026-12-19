#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>

#include "mini_imgui.h"

int main(void) {
    SDL_SetMainReady();
    if (SDL_Init(SDL_INIT_VIDEO) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return EXIT_FAILURE;
    }

    SDL_Window *window = SDL_CreateWindow(
        "Task 14 - mini IMGUI",
        SDL_WINDOWPOS_CENTERED,
        SDL_WINDOWPOS_CENTERED,
        760,
        500,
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

    mini_imgui ui = {0};
    int checkbox = 0;
    int slider = 50;
    int button_count = 0;
    int running = 1;

    while (running) {
        SDL_Event events[64];
        int event_count = 0;
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_QUIT ||
                (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE)) {
                running = 0;
            }
            if (event_count < (int)(sizeof events / sizeof events[0])) {
                events[event_count++] = event;
            }
        }

        imgui_begin_frame(&ui, renderer, events, event_count);

        SDL_SetRenderDrawColor(renderer, 24, 30, 42, 255);
        SDL_RenderClear(renderer);

        SDL_Rect button = {160, 110, 440, 65};
        SDL_Rect check = {160, 220, 42, 42};
        SDL_Rect slider_rect = {160, 330, 440, 18};

        if (imgui_button(&ui, button)) {
            ++button_count;
        }
        (void)imgui_checkbox(&ui, check, &checkbox);
        (void)imgui_slider_int(&ui, slider_rect, &slider, 0, 100);

        /* Visual marker next to checkbox. */
        SDL_SetRenderDrawColor(renderer, 130, 145, 175, 255);
        SDL_Rect check_label = {220, 227, 250, 28};
        SDL_RenderDrawRect(renderer, &check_label);

        char title[160];
        snprintf(title, sizeof title,
                 "Task 14 - IMGUI | button=%d checkbox=%s slider=%d",
                 button_count,
                 checkbox ? "ON" : "OFF",
                 slider);
        SDL_SetWindowTitle(window, title);

        SDL_RenderPresent(renderer);
    }

    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return EXIT_SUCCESS;
}
