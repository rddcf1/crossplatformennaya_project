#include <lua.h>
#include <lauxlib.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include "practice.h"

static int l_rnd(lua_State *L) {
    uint32_t *state = lua_touserdata(L, lua_upvalueindex(1));
    lua_pushinteger(L, (lua_Integer)rnd(state));
    return 1;
}
static int l_hex(lua_State *L) {
    lua_Integer n = luaL_checkinteger(L, 1);
    /* Unsigned subtraction also works for the smallest signed integer. */
    lua_Unsigned magnitude = n < 0 ? 0 - (lua_Unsigned)n : (lua_Unsigned)n;
    char buf[2 * sizeof(lua_Integer) + 4];
    snprintf(buf, sizeof buf, "%s0x%" PRIxMAX, n < 0 ? "-" : "", (uintmax_t)magnitude);
    lua_pushstring(L, buf);
    return 1;
}
static int l_sum(lua_State *L) {
    luaL_checktype(L, 1, LUA_TTABLE);
    if (lua_isnoneornil(L, 2)) lua_pushinteger(L, 0);
    else {
        luaL_checktype(L, 2, LUA_TNUMBER);
        lua_pushvalue(L, 2);
    }
    size_t n = lua_rawlen(L, 1);
    for (size_t i = 1; i <= n; ++i) {
        lua_rawgeti(L, 1, (lua_Integer)i);
        if (lua_type(L, -1) != LUA_TNUMBER)
            return luaL_error(L, "sum expects a dense numeric sequence");
        lua_arith(L, LUA_OPADD);
    }
    return 1;
}
int luaopen_utils(lua_State *L) {
    const luaL_Reg funcs[] = {{"hex", l_hex}, {"sum", l_sum}, {NULL, NULL}};
    luaL_newlib(L, funcs);
    uint32_t *state = lua_newuserdatauv(L, sizeof *state, 0);
    *state = 1;
    lua_pushcclosure(L, l_rnd, 1);
    lua_setfield(L, -2, "rnd");
    return 1;
}
