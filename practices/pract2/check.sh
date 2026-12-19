#!/bin/sh
set -eu
cd "$(dirname "$0")"
./build/lua -e 'print("Standalone Lua:", _VERSION)'
./build/host
./build/host lua/tasks1_7.lua
./build/lua lua/task12.lua
./build/lua tests/game_test.lua
if command -v python3 >/dev/null 2>&1; then
    python3 tests/check.py
else
    echo 'Python checks: NOT RUN. Install python3 for tasks 10-11.'
    if [ -x build/engine ]; then
        ./build/engine lua/square.lua --headless --frames 1 --bmp build/square.bmp
        ./build/engine lua/game.lua --headless --frames 2 --bmp build/game.bmp
    else
        echo 'SDL checks: NOT RUN. Build with: sh build.sh sdl'
    fi
fi
echo 'Available checks passed. Task 12 Java/C# must be checked separately.'
