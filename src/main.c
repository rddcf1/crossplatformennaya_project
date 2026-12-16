#include "view.h"
#include <lauxlib.h>
#include <lualib.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif

static SDL_Window *window;
static SDL_Renderer *renderer;
static lua_State *L;
static Uint64 previous;
static double debt;
static int running = 1;
static const char *pending;

static void checked(int status) {
    if (status != LUA_OK) {
        fprintf(stderr, "%s\n", lua_tostring(L, -1));
        exit(EXIT_FAILURE);
    }
}

// Stack slots 1 and 2 own the module and current match respectively.
static void tick(int left, int right, const char *action) {
    lua_getfield(L, 1, "step");
    lua_pushvalue(L, 2);
    lua_pushinteger(L, left);
    lua_pushinteger(L, right);
    lua_pushstring(L, action);
    checked(lua_pcall(L, 4, 1, 0));
    lua_replace(L, 2);
}

static void frame(void) {
    SDL_Event e;
    while (SDL_PollEvent(&e)) {
        if (e.type == SDL_QUIT) running = 0;
        if (e.type == SDL_KEYDOWN && !e.key.repeat) {
            switch (e.key.keysym.scancode) {
#ifndef __EMSCRIPTEN__
                case SDL_SCANCODE_ESCAPE: running = 0; break;
#endif
                case SDL_SCANCODE_SPACE: pending = "start"; break;
                case SDL_SCANCODE_M: pending = "mode"; break;
                case SDL_SCANCODE_R: pending = "reset"; break;
                default: break;
            }
        }
        if (e.type == SDL_WINDOWEVENT && e.window.event == SDL_WINDOWEVENT_FOCUS_LOST) {
            lua_getfield(L, 2, "phase");
            pending = strcmp(lua_tostring(L,-1), "play") == 0 ? "start" : NULL;
            lua_pop(L, 1);
        }
    }
    const Uint8 *keys = SDL_GetKeyboardState(NULL);
    Uint64 now = SDL_GetPerformanceCounter();
    debt += (now - previous) * 120.0 / SDL_GetPerformanceFrequency();
    previous = now;
    if (debt > 12) debt = 12;
    while (debt >= 1) {
        tick(keys[SDL_SCANCODE_S] - keys[SDL_SCANCODE_W],
             keys[SDL_SCANCODE_DOWN] - keys[SDL_SCANCODE_UP], pending);
        pending = NULL;
        debt--;
    }
    draw(renderer, L);
    SDL_RenderPresent(renderer);
}

int main(int argc, char **argv) {
    int smoke = argc > 1 && !strcmp(argv[1], "--smoke");
    SDL_SetMainReady();
    if (SDL_Init(SDL_INIT_VIDEO)) goto error;
    const int width = 960, height = 540;
#ifdef __EMSCRIPTEN__
    SDL_SetHint(SDL_HINT_RENDER_DRIVER, "software");
    const int flags = 0;
#else
    const int flags = smoke ? SDL_WINDOW_HIDDEN : SDL_WINDOW_RESIZABLE;
#endif
    window = SDL_CreateWindow("Rally 16", SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
                              width, height, flags);
    if (!window) goto error;
    renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_PRESENTVSYNC);
    if (!renderer) renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE);
    if (!renderer || SDL_RenderSetLogicalSize(renderer, 640, 360)) goto error;

    L = luaL_newstate();
    if (!L) return 1;
    luaL_openlibs(L);
    checked(luaL_dofile(L, "game.lua"));
    lua_getfield(L, 1, "new");
    checked(lua_pcall(L, 0, 1, 0));
    printf("Rally 16 / %zu-bit\n", sizeof(void*) * 8);
    previous = SDL_GetPerformanceCounter();
    if (smoke) {
        tick(0, 0, "start");
        for (int i = 0; i < 150; i++) tick(0, 0, NULL);
        draw(renderer, L);
        SDL_RenderPresent(renderer);
        if (lua_gettop(L) != 2 || lua_getfield(L, 2, "b") != LUA_TNUMBER ||
            lua_tointeger(L, -1) != 1) return 1;
    } else {
#ifdef __EMSCRIPTEN__
        frame();
        emscripten_set_main_loop(frame, 0, 1);
#else
        while (running) { frame(); SDL_Delay(1); }
#endif
    }
    lua_close(L);
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return 0;
error:
    fprintf(stderr, "SDL: %s\n", SDL_GetError());
    return 1;
}
