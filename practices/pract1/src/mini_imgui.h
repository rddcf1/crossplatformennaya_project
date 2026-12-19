#ifndef MINI_IMGUI_H
#define MINI_IMGUI_H

#include <SDL.h>

typedef struct mini_imgui {
    SDL_Renderer *renderer;
    int mouse_x;
    int mouse_y;
    int mouse_down;
    int mouse_pressed;
} mini_imgui;

void imgui_begin_frame(mini_imgui *ui, SDL_Renderer *renderer, const SDL_Event *events, int event_count);
int imgui_button(mini_imgui *ui, SDL_Rect rect);
int imgui_checkbox(mini_imgui *ui, SDL_Rect rect, int *value);
int imgui_slider_int(mini_imgui *ui, SDL_Rect rect, int *value, int min_value, int max_value);

#endif
