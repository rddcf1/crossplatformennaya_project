#include "view.h"
#include <string.h>
#include <stdio.h>

enum { INK=0x0b1021, COURT=0x111b34, GRID=0x233354, MUTED=0x9daecc,
       MINT=0x54f3c5, PINK=0xff719a, WHITE=0xf5f6ef, GOLD=0xffd459 };
static SDL_Renderer *screen;

// Five rows of three pixels per glyph.
static const char glyphs[][6] = {
    "75557","26227","71747","71717","55711","74717","74757","71111","75757","75717",
    "25755","65656","34443","65556","74647","74644","34553","55755","72227",
    "11152","55655","44447","57755","57775","25552","65644","25573","65655",
    "34216","72222","55557","55552","55775","55255","55222","71247"
};

static void box(int x, int y, int w, int h, int rgb) {
    SDL_Rect rect = {x,y,w,h};
    SDL_SetRenderDrawColor(screen, rgb>>16, (rgb>>8)&255, rgb&255, 255);
    SDL_RenderFillRect(screen, &rect);
}

static void label(int cx, int y, int size, int color, const char *text) {
    int x = cx - ((int)strlen(text)*4-1)*size/2;
    for (; *text; text++, x += 4*size) {
        if (*text == ' ') continue;
        int index = *text <= '9' ? *text-'0' : *text-'A'+10;
        for (int i=0; i<5; i++)
            for (int j=0; j<3; j++)
                if ((glyphs[index][i]-'0') & (4>>j))
                    box(x+j*size,y+i*size,size,size,color);
    }
}

static double number(lua_State *L, const char *key) {
    lua_getfield(L, 2, key);
    double value = lua_tonumber(L, -1);
    lua_pop(L, 1);
    return value;
}

static void paddle(int x, int y, int color) {
    box(x-3,y-23,10,52,INK);
    box(x-4,y-26,8,52,color);
    box(x-4,y-26,8,3,WHITE);
}

void draw(SDL_Renderer *renderer, lua_State *L) {
    screen = renderer;
    lua_getfield(L, 2, "duo");
    int duo = lua_toboolean(L,-1);
    lua_getfield(L, 2, "phase");
    const char *phase = lua_tostring(L,-1);
    int a = number(L,"a"), b = number(L,"b"), gate = number(L,"gate");
    int charge = number(L,"value") == 2;
    int x = number(L,"x"), y = number(L,"y");
    int play = !strcmp(phase,"play");
    int won = !strcmp(phase,"won");
    SDL_SetRenderDrawColor(screen,11,16,33,255);
    SDL_RenderClear(screen);
    box(0,58,640,260,COURT);
    for (int i=16; i<640; i+=16)
        for (int j=76; j<318; j+=16) box(i,j,2,2,GRID);
    for (int i=60; i<318; i+=12) box(319,i,2,6,GRID);
    for (int i=0; i<2; i++) {
        int rail = i ? 318 : 55;
        box(0,rail,640,3,GRID);
        box(0,rail,68,3,MINT);
        box(572,rail,68,3,PINK);
        box(310,gate-26+48*i,20,4,GOLD);
    }
    label(70,19,4,WHITE,"RALLY 16");
    label(551,23,2,charge ? GOLD : MUTED,charge ? "DOUBLE POINT" : "FIRST TO 7");
    label(220,23,2,MINT,"P1");
    label(420,23,2,PINK,duo ? "P2" : "CPU");
    char score[] = "0";
    score[0] += a;
    label(277,10,7,MINT,score);
    score[0] = '0'+b;
    label(363,10,7,PINK,score);
    box(317,20,6,6,GRID);
    box(317,31,6,6,GRID);
    paddle(32,number(L,"left"),MINT);
    paddle(608,number(L,"right"),PINK);
    if (play) {
        for (int i=4; i>0; i--)
            box(x-number(L,"vx")*i*2-3,y-number(L,"vy")*i*2-3,7-i,7-i,GRID);
    }
    box(x-4,y-4,8,8,charge ? GOLD : WHITE);
    if (!play) {
        const char *title = won ? (a>b ? "P1 WINS" : duo ? "P2 WINS" : "CPU WINS")
                                : !strcmp(phase,"pause") ? "PAUSED" : "READY";
        box(196,99,248,54,INK);
        label(320,111,6,won ? GOLD : WHITE,title);
        box(185,226,270,50,INK);
        label(320,235,3,WHITE,won ? "SPACE  NEW MATCH" : "SPACE  PLAY");
        label(320,258,2,GOLD,"GOLD GATE  X2");
    }
    label(68,335,2,MINT,"P1  W S");
    label(320,335,2,MUTED,"M MODE   SPACE PAUSE   R RESET");
    label(565,335,2,PINK,duo ? "P2  UP DOWN" : "CPU");
    lua_pop(L,2);
}
