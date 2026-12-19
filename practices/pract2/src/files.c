/* macOS and Linux: POSIX directory iterator, closed on exhaustion or GC. */
#include <lua.h>
#include <lauxlib.h>
#include <dirent.h>
#include <errno.h>
#include <string.h>
typedef struct { DIR *dir; } Directory;
static int close_dir(lua_State *L) {
    Directory *d = luaL_checkudata(L, 1, "practice.directory");
    if (d->dir) { closedir(d->dir); d->dir = NULL; }
    return 0;
}
static int next_file(lua_State *L) {
    Directory *d = lua_touserdata(L, lua_upvalueindex(1));
    if (!d->dir) return 0;
    struct dirent *entry;
    for (;;) {
        errno = 0;
        entry = readdir(d->dir);
        if (!entry) {
            int error = errno;
            closedir(d->dir); d->dir = NULL;
            if (error) return luaL_error(L, "readdir: %s", strerror(error));
            return 0;
        }
        if (strcmp(entry->d_name, ".") && strcmp(entry->d_name, "..")) break;
    }
    lua_pushstring(L, entry->d_name);
    return 1;
}
int l_files(lua_State *L) {
    const char *path = luaL_checkstring(L, 1);
    Directory *d = lua_newuserdatauv(L, sizeof *d, 0);
    d->dir = NULL;
    if (luaL_newmetatable(L, "practice.directory")) {
        lua_pushcfunction(L, close_dir); lua_setfield(L, -2, "__gc");
        lua_pushcfunction(L, close_dir); lua_setfield(L, -2, "__close");
    }
    lua_setmetatable(L, -2);
    d->dir = opendir(path);
    if (!d->dir) return luaL_error(L, "opendir: %s", strerror(errno));
    lua_pushvalue(L, -1);
    lua_pushcclosure(L, next_file, 1);
    lua_pushnil(L); lua_pushnil(L);
    lua_pushvalue(L, -4); /* Lua 5.4 for-loop closing value, also closes on break */
    return 4;
}
