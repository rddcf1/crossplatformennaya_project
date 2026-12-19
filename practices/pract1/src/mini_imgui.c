#include "mini_imgui.h"

static int point_in_rect(int x, int y, SDL_Rect rect) {
    return x >= rect.x && x < rect.x + rect.w && y >= rect.y && y < rect.y + rect.h;
}

void imgui_begin_frame(mini_imgui *ui, SDL_Renderer *renderer, const SDL_Event *events, int event_count) {
    ui->renderer = renderer;
    ui->mouse_pressed = 0;

    Uint32 buttons = SDL_GetMouseState(&ui->mouse_x, &ui->mouse_y);
    ui->mouse_down = (buttons & SDL_BUTTON(SDL_BUTTON_LEFT)) != 0;

    for (int i = 0; i < event_count; ++i) {
        if (events[i].type == SDL_MOUSEBUTTONDOWN && events[i].button.button == SDL_BUTTON_LEFT) {
            ui->mouse_pressed = 1;
            ui->mouse_x = events[i].button.x;
            ui->mouse_y = events[i].button.y;
        }
    }
}

int imgui_button(mini_imgui *ui, SDL_Rect rect) {
    int hovered = point_in_rect(ui->mouse_x, ui->mouse_y, rect);
    SDL_SetRenderDrawColor(ui->renderer, hovered ? 92 : 62, hovered ? 120 : 82, hovered ? 168 : 122, 255);
    SDL_RenderFillRect(ui->renderer, &rect);
    SDL_SetRenderDrawColor(ui->renderer, 220, 230, 245, 255);
    SDL_RenderDrawRect(ui->renderer, &rect);
    return hovered && ui->mouse_pressed;
}

int imgui_checkbox(mini_imgui *ui, SDL_Rect rect, int *value) {
    int hovered = point_in_rect(ui->mouse_x, ui->mouse_y, rect);
    SDL_SetRenderDrawColor(ui->renderer, hovered ? 88 : 55, hovered ? 105 : 70, hovered ? 135 : 100, 255);
    SDL_RenderFillRect(ui->renderer, &rect);
    SDL_SetRenderDrawColor(ui->renderer, 220, 230, 245, 255);
    SDL_RenderDrawRect(ui->renderer, &rect);

    if (*value) {
        SDL_RenderDrawLine(ui->renderer, rect.x + 5, rect.y + rect.h / 2, rect.x + rect.w / 2, rect.y + rect.h - 6);
        SDL_RenderDrawLine(ui->renderer, rect.x + rect.w / 2, rect.y + rect.h - 6, rect.x + rect.w - 5, rect.y + 5);
    }

    if (hovered && ui->mouse_pressed) {
        *value = !*value;
        return 1;
    }
    return 0;
}

int imgui_slider_int(mini_imgui *ui, SDL_Rect rect, int *value, int min_value, int max_value) {
    int hovered = point_in_rect(ui->mouse_x, ui->mouse_y, rect);
    int changed = 0;

    SDL_SetRenderDrawColor(ui->renderer, 52, 62, 80, 255);
    SDL_RenderFillRect(ui->renderer, &rect);

    if ((hovered && ui->mouse_down) || (hovered && ui->mouse_pressed)) {
        int relative = ui->mouse_x - rect.x;
        if (relative < 0) {
            relative = 0;
        }
        if (relative > rect.w) {
            relative = rect.w;
        }
        int new_value = min_value + (relative * (max_value - min_value)) / rect.w;
        if (new_value != *value) {
            *value = new_value;
            changed = 1;
        }
    }

    int range = max_value - min_value;
    int knob_x = rect.x;
    if (range > 0) {
        knob_x += ((*value - min_value) * rect.w) / range;
    }

    SDL_SetRenderDrawColor(ui->renderer, 220, 230, 245, 255);
    SDL_Rect knob = {knob_x - 5, rect.y - 4, 10, rect.h + 8};
    SDL_RenderFillRect(ui->renderer, &knob);
    return changed;
}
