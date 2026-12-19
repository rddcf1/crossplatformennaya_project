#!/bin/sh
# Sequential, offline build: no Python, CMake or parallel jobs required.
set -eu
cd "$(dirname "$0")"
mode=${1:-console}
case "$mode" in console|sdl) ;; *) echo 'Usage: sh build.sh [console|sdl]' >&2; exit 1;; esac
if [ -z "${CC:-}" ]; then
    for candidate in gcc cc clang tcc; do
        if command -v "$candidate" >/dev/null 2>&1; then CC=$candidate; break; fi
    done
fi
: "${CC:?No C compiler. On Alpine install gcc musl-dev binutils, or set CC=tcc.}"
case "$(uname -s)" in
    Darwin) platform=mac; define=-DLUA_USE_MACOSX; system_libs=-lm; exports=-Wl,-export_dynamic ;;
    Linux) platform=linux; define=-DLUA_USE_LINUX; system_libs='-lm -ldl'; exports=-rdynamic ;;
    *) echo 'Only macOS and Linux are supported.' >&2; exit 1 ;;
esac
lua=vendor/lua-5.4.8/src
flags='-std=c99 -O1 -fPIC'
tiny=0
case "$CC" in *tcc) flags=''; tiny=1 ;; esac
compile() {
    # Word splitting is intentional for these fixed, internal flag lists.
    "$CC" $flags -I"$lua" -Isrc "$@"
}
mkdir -p build/obj
echo "Compiler: $CC; target: $(uname -m); one source at a time"
# Do not let a previous build leave a stale engine/native module behind.
rm -f build/engine build/native.so build/liblua.a
for source in "$lua"/*.c; do
    name=${source##*/}
    case "$name" in lua.c|luac.c) continue ;; esac
    echo "  $name"
    compile "$define" -c "$source" -o "build/obj/${name%.c}.o"
done
if command -v ar >/dev/null 2>&1; then
    ar rcs build/liblua.a build/obj/*.o
elif [ "$tiny" = 1 ]; then
    "$CC" -ar rcs build/liblua.a build/obj/*.o
else
    echo 'ar missing: install binutils.' >&2; exit 1
fi
compile "$define" "$lua/lua.c" build/liblua.a $exports $system_libs -o build/lua
compile src/host.c src/utils.c src/files.c src/practice.c build/liblua.a $exports $system_libs -o build/host
if [ "$platform" = mac ]; then
    compile -dynamiclib src/practice.c -Wl,-install_name,@rpath/libpractice.dylib -lm -o build/libpractice.dylib
    compile -bundle -undefined dynamic_lookup src/native_lua.c -Lbuild -lpractice \
        -Wl,-rpath,@loader_path -o build/native.so
else
    compile -shared src/practice.c -lm -o build/libpractice.so
    compile -shared src/native_lua.c -Lbuild -lpractice '-Wl,-rpath=$ORIGIN' -o build/native.so
fi
if [ "$mode" = sdl ]; then
    if ! command -v sdl2-config >/dev/null 2>&1; then
        echo 'Console build ready. SDL2 headers missing; on Alpine: apk add sdl2-dev' >&2
        exit 1
    fi
    compile $(sdl2-config --cflags) src/engine.c build/liblua.a \
        $(sdl2-config --libs) $system_libs -o build/engine
fi
echo 'Build complete. Run: sh check.sh'
