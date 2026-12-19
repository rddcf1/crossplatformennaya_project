#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p build
"${CC:-cc}" -std=c99 -O2 -Wall -Wextra -Wpedantic src/main.c src/task01_04.c src/task05_06.c src/task07_09.c -o build/pract4
"${CC:-cc}" -std=c99 -O2 -DNATIVE_DEMO src/task10.c -o build/task10
