CC ?= cc
ZIG ?= zig
PYTHON ?= python3
CFLAGS ?= -std=c99 -O2 -Wall -Wextra -Wpedantic
SOURCES = src/main.c src/task01_04.c src/task05_06.c src/task07_09.c
ifeq ($(OS),Windows_NT)
EXE = .exe
else
EXE =
endif
.PHONY: all test web test-web serve linux-x86 windows clean
all: build/pract4$(EXE) build/task10$(EXE)
build:
	mkdir -p build
build/pract4$(EXE): $(SOURCES) src/common.h | build
	$(CC) $(CFLAGS) $(SOURCES) -o $@
build/task10$(EXE): src/task10.c | build
	$(CC) $(CFLAGS) -DNATIVE_DEMO $< -o $@
test: all
	$(PYTHON) tests/test_pract4.py
web:
	$(ZIG) build-exe -target wasm32-freestanding -O ReleaseSmall -fno-entry --export=S -femit-bin=web/task10.wasm src/task10.c
	$(ZIG) build-exe -target wasm32-freestanding -O ReleaseSmall -fno-entry --import-symbols --export=run_sum -femit-bin=web/task11.wasm src/task11.c
test-web:
	node tests/test_wasm.mjs
	node tests/test_page.mjs
serve:
	$(PYTHON) -m http.server 8000 --directory web
linux-x86: | build
	$(ZIG) cc -target x86-linux-musl -static $(CFLAGS) $(SOURCES) -o build/pract4-linux-x86
windows: | build
	$(ZIG) cc -target x86_64-windows-gnu $(CFLAGS) $(SOURCES) -o build/pract4-windows.exe
clean:
	rm -rf build
