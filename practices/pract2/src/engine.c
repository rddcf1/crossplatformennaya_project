#include <SDL.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static SDL_Renderer *renderer;
static int l_clear(lua_State *L) {
    int r = (int)luaL_checkinteger(L, 1), g = (int)luaL_checkinteger(L, 2), b = (int)luaL_checkinteger(L, 3);
    SDL_SetRenderDrawColor(renderer, (Uint8)r, (Uint8)g, (Uint8)b, 255);
    SDL_RenderClear(renderer); return 0;
}
static int l_rect(lua_State *L) {
    SDL_Rect rect = {(int)luaL_checkinteger(L,1), (int)luaL_checkinteger(L,2),
                     (int)luaL_checkinteger(L,3), (int)luaL_checkinteger(L,4)};
    int r = (int)luaL_checkinteger(L,5), g = (int)luaL_checkinteger(L,6), b = (int)luaL_checkinteger(L,7);
    SDL_SetRenderDrawColor(renderer, (Uint8)r, (Uint8)g, (Uint8)b, 255);
    SDL_RenderFillRect(renderer, &rect); return 0;
}
static int l_key(lua_State *L) {
    SDL_Scancode code = SDL_GetScancodeFromName(luaL_checkstring(L, 1));
    lua_pushboolean(L, SDL_GetKeyboardState(NULL)[code]); return 1;
}
static int call(lua_State *L, const char *name, int with_dt, double dt) {
    lua_getglobal(L, name);
    if (!lua_isfunction(L, -1)) { lua_pop(L, 1); return 0; }
    if (with_dt) lua_pushnumber(L, dt);
    if (lua_pcall(L, with_dt, 0, 0)) {
        fprintf(stderr, "%s: %s\n", name, lua_tostring(L, -1)); lua_pop(L, 1); return -1;
    }
    return 0;
}
int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: engine script.lua [--headless] [--frames N] [--bmp path]\n"); return 1; }
    int headless = 0, limit = 0;
    const char *bmp = NULL;
    for (int i = 2; i < argc; ++i) {
        if (!strcmp(argv[i], "--headless")) headless = 1;
        else if (!strcmp(argv[i], "--frames") && i + 1 < argc) limit = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--bmp") && i + 1 < argc) bmp = argv[++i];
        else { fprintf(stderr, "invalid option\n"); return 1; }
    }
    if (headless) { SDL_setenv("SDL_VIDEODRIVER", "dummy", 1); if (limit <= 0) limit = 1; }
    if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_TIMER)) { fprintf(stderr, "%s\n", SDL_GetError()); return 1; }
    SDL_Window *window = SDL_CreateWindow("Practice 2: Lua + C + SDL2", SDL_WINDOWPOS_CENTERED,
        SDL_WINDOWPOS_CENTERED, 640, 480, headless ? SDL_WINDOW_HIDDEN : SDL_WINDOW_SHOWN);
    renderer = window ? SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE) : NULL;
    if (!renderer) { fprintf(stderr, "%s\n", SDL_GetError()); if (window) SDL_DestroyWindow(window); SDL_Quit(); return 1; }
    lua_State *L = luaL_newstate();
    if (!L) { SDL_DestroyRenderer(renderer); SDL_DestroyWindow(window); SDL_Quit(); return 1; }
    luaL_openlibs(L);
    const luaL_Reg funcs[] = {{"clear",l_clear},{"rect",l_rect},{"key",l_key},{NULL,NULL}};
    luaL_newlib(L, funcs); lua_setglobal(L, "gfx");
    int error = luaL_dofile(L, argv[1]);
    if (error) fprintf(stderr, "%s\n", lua_tostring(L, -1));
    int running = !error, frames = 0;
    Uint64 last = SDL_GetPerformanceCounter();
    while (running && (!limit || frames < limit)) {
        SDL_Event event;
        while (SDL_PollEvent(&event))
            if (event.type == SDL_QUIT || (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE)) running = 0;
        if (!running) break;
        Uint64 now = SDL_GetPerformanceCounter();
        double dt = headless ? 1.0 / 60.0 : (double)(now-last) / (double)SDL_GetPerformanceFrequency();
        last = now; if (dt > 0.05) dt = 0.05;
        if (call(L,"update",1,dt) || call(L,"draw",0,0)) { error = 1; break; }
        if (bmp && (limit == 0 || frames + 1 == limit)) {
            SDL_Surface *surface = SDL_CreateRGBSurfaceWithFormat(0,640,480,32,SDL_PIXELFORMAT_ARGB8888);
            if (!surface || SDL_RenderReadPixels(renderer,NULL,SDL_PIXELFORMAT_ARGB8888,surface->pixels,surface->pitch) || SDL_SaveBMP(surface,bmp)) {
                fprintf(stderr, "%s\n", SDL_GetError()); error = 1;
            }
            if (surface) SDL_FreeSurface(surface);
        }
        SDL_RenderPresent(renderer); ++frames;
        if (!headless) SDL_Delay(16);
    }
    printf("Engine: %d frames\n", frames);
    lua_close(L); SDL_DestroyRenderer(renderer); SDL_DestroyWindow(window); SDL_Quit();
    return error ? 1 : 0;
}
