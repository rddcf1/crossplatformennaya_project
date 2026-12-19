#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>
int luaopen_utils(lua_State *L);
int l_files(lua_State *L);
static int discriminant(lua_State *L) {
    luaL_checktype(L, 1, LUA_TNUMBER);
    luaL_checktype(L, 2, LUA_TNUMBER);
    luaL_checktype(L, 3, LUA_TNUMBER);
    /* a,b,c | b,b -> b*b | 4,a -> 4*a | c -> 4*a*c | subtraction */
    lua_pushvalue(L, 2); lua_pushvalue(L, 2); lua_arith(L, LUA_OPMUL);
    lua_pushinteger(L, 4); lua_pushvalue(L, 1); lua_arith(L, LUA_OPMUL);
    lua_pushvalue(L, 3); lua_arith(L, LUA_OPMUL);
    lua_arith(L, LUA_OPSUB);
    return 1;
}
int main(int argc, char **argv) {
    lua_State *L = luaL_newstate();
    if (!L) return 1;
    luaL_openlibs(L);
    luaL_requiref(L, "utils", luaopen_utils, 1);
    const char *names[] = {"rnd", "hex", "sum"};
    for (int i = 0; i < 3; ++i) { lua_getfield(L, -1, names[i]); lua_setglobal(L, names[i]); }
    lua_pop(L, 1);
    lua_register(L, "discriminant", discriminant);
    lua_register(L, "files", l_files);
    int error = argc > 1 ? luaL_dofile(L, argv[1]) : luaL_dostring(L, "print('Hello from Lua!')");
    if (error) fprintf(stderr, "%s\n", lua_tostring(L, -1));
    lua_close(L);
    return error ? 1 : 0;
}
