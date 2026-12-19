#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "${1:-}" in
    1) ./build/lua -v; ./build/host ;;
    2|3|4|5|6|7) ./build/host "lua/task0$1.lua" ;;
    8|9)
        if [ ! -x build/engine ]; then echo 'Build SDL first: sh build.sh sdl (see JSLINUX.md)' >&2; exit 1; fi
        if [ "$1" = 8 ]; then script=square; else script=game; fi
        if [ "${2:-}" = headless ] || { [ "$(uname -s)" = Linux ] && [ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; }; then
            ./build/engine "lua/$script.lua" --headless --frames 2 --bmp "build/$script.bmp"
            echo "Image saved: build/$script.bmp"
            echo "JSLinux download command: export_file build/$script.bmp"
        else
            ./build/engine "lua/$script.lua"
        fi ;;
    10) python3 -c 'import sys; sys.path.insert(0,"python"); import practice; print("rsqrt(4) =",practice.rsqrt(4))'
        python3 python/benchmark.py --quick ;;
    11) python3 -c 'import sys; sys.path.insert(0,"python"); import practice; print("smooth =",practice.smooth([10,20,30,40],0.5))'
        python3 python/benchmark.py --quick ;;
    12) ./build/lua lua/task12.lua
        python3 python/practice.py
        case "${2:-java}" in
            java) sh run_java.sh ;;
            csharp) python3 run_csharp.py ;;
            *) echo 'Use: sh run.sh 12 java OR sh run.sh 12 csharp' >&2; exit 1 ;;
        esac ;;
    *) echo 'Usage: sh run.sh 1..12 [headless|java|csharp]' >&2; exit 1 ;;
esac
