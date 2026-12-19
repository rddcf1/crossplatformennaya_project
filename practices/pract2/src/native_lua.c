#include <lua.h>
#include <lauxlib.h>
#include "practice.h"
static int l_rnd(lua_State *L) {
    uint32_t *state = lua_touserdata(L, lua_upvalueindex(1));
    lua_pushinteger(L, rnd(state)); return 1;
}
static double *read_array(lua_State *L, size_t *n) {
    luaL_checktype(L, 1, LUA_TTABLE);
    *n = lua_rawlen(L, 1);
    double *a = lua_newuserdatauv(L, *n * sizeof(double), 0);
    for (size_t i = 0; i < *n; ++i) {
        lua_rawgeti(L, 1, (lua_Integer)i + 1);
        luaL_checktype(L, -1, LUA_TNUMBER);
        a[i] = lua_tonumber(L, -1); lua_pop(L, 1);
    }
    return a;
}
static int l_sum(lua_State *L) {
    double start = luaL_optnumber(L, 2, 0);
    size_t n; double *a = read_array(L, &n);
    lua_pushnumber(L, sum(a, n, start)); return 1;
}
static int l_rsqrt(lua_State *L) {
    lua_pushnumber(L, rsqrt((float)luaL_checknumber(L, 1))); return 1;
}
static int l_smooth(lua_State *L) {
    double alpha = luaL_checknumber(L, 2);
    size_t n; double *a = read_array(L, &n);
    if (smooth(a, a, n, alpha)) return luaL_error(L, "alpha must be finite and in [0, 1]");
    lua_createtable(L, (int)n, 0);
    for (size_t i = 0; i < n; ++i) { lua_pushnumber(L, a[i]); lua_rawseti(L, -2, i + 1); }
    return 1;
}
int luaopen_native(lua_State *L) {
    const luaL_Reg funcs[] = {{"sum", l_sum}, {"rsqrt", l_rsqrt}, {"smooth", l_smooth}, {NULL, NULL}};
    luaL_newlib(L, funcs);
    uint32_t *state = lua_newuserdatauv(L, sizeof *state, 0); *state = 1;
    lua_pushcclosure(L, l_rnd, 1); lua_setfield(L, -2, "rnd");
    return 1;
}
