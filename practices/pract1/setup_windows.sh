#!/usr/bin/env bash
set -e
if [ "${MSYSTEM:-}" != UCRT64 ]; then
  echo "Open MSYS2 UCRT64 and run: bash setup_windows.sh"
  exit 1
fi
pacman -S --needed make gcc mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-SDL2 mingw-w64-ucrt-x86_64-clang mingw-w64-ucrt-x86_64-cppcheck
