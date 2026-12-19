CC = gcc
CFLAGS = -std=c99 -Wall -Wextra -Wpedantic -O2
POSIX_CC = $(CC)
EXE =
ifeq ($(OS),Windows_NT)
EXE = .exe
# Keep the required POSIX API for tasks 8 and 9.
POSIX_CC = /usr/bin/gcc
endif
SDL_CFLAGS := $(shell sdl2-config --cflags 2>/dev/null)
SDL_LIBS := $(shell sdl2-config --libs 2>/dev/null)
CORE = $(addprefix bin/task,$(addsuffix $(EXE),1 2 3 8 9))
SDL = $(addprefix bin/task,$(addsuffix $(EXE),10 11 12 14))
CHECK_SOURCES = src/task1.c src/task2.c src/task3.c
.PHONY: all core sdl clean warnings task3-packed cppcheck clang-analyze valgrind
all: core sdl
core: $(CORE)
sdl: $(SDL)
bin:
	mkdir -p bin
bin/task1$(EXE): src/task1.c | bin
	$(CC) $(CFLAGS) $< -o $@
bin/task2$(EXE): src/task2.c | bin
	$(CC) $(CFLAGS) $< -o $@
bin/task3$(EXE): src/task3.c | bin
	$(CC) $(CFLAGS) $< -o $@
bin/task8$(EXE): src/task8_ls.c | bin
	$(POSIX_CC) $(CFLAGS) $< -o $@
bin/task9$(EXE): src/task9_ls_l.c | bin
	$(POSIX_CC) $(CFLAGS) $< -o $@
bin/task10$(EXE): src/task10_black_square.c | bin
	$(CC) $(CFLAGS) $(SDL_CFLAGS) $< $(SDL_LIBS) -o $@
bin/task11$(EXE): src/task11_mondrian.c | bin
	$(CC) $(CFLAGS) $(SDL_CFLAGS) $< $(SDL_LIBS) -o $@
bin/task12$(EXE): src/task12_snow.c | bin
	$(CC) $(CFLAGS) $(SDL_CFLAGS) $< $(SDL_LIBS) -o $@
bin/task14$(EXE): src/task14_imgui.c src/mini_imgui.c src/mini_imgui.h | bin
	$(CC) $(CFLAGS) $(SDL_CFLAGS) src/task14_imgui.c src/mini_imgui.c $(SDL_LIBS) -o $@
warnings: | bin
	$(CC) $(CFLAGS) -Werror src/task1.c -o bin/task1$(EXE)
	$(CC) $(CFLAGS) -Werror src/task2.c -o bin/task2$(EXE)
	$(CC) $(CFLAGS) -Werror src/task3.c -o bin/task3$(EXE)
	@echo "Tasks 1-3: compilation passed with warnings treated as errors."
task3-packed: bin/task3$(EXE)
	$(CC) $(CFLAGS) -fpack-struct=1 src/task3.c -o bin/task3_packed$(EXE)
	./bin/task3$(EXE)
	./bin/task3_packed$(EXE)
cppcheck:
	cppcheck -q --std=c99 --enable=all --inconclusive --suppress=missingIncludeSystem $(CHECK_SOURCES)
clang-analyze:
	mkdir -p reports
	@set -e; for source in $(CHECK_SOURCES); do \
	  echo "Clang Static Analyzer: $$source"; \
	  clang --analyze -std=c99 -Wall -Wextra -Wpedantic -Xanalyzer -analyzer-output=text "$$source"; \
	done
	@echo "Analysis finished. Read any diagnostics above."
bin/task7$(EXE): src/task7_valgrind_demo.c | bin
	$(CC) -std=c99 -Wall -Wextra -Wpedantic -O0 -g $< -o $@
bin/task7_fixed$(EXE): src/task7_fixed.c | bin
	$(CC) -std=c99 -Wall -Wextra -Wpedantic -O0 -g $< -o $@
valgrind: bin/task7$(EXE) bin/task7_fixed$(EXE)
	valgrind --leak-check=full --show-leak-kinds=all ./bin/task7$(EXE)
	valgrind --leak-check=full --show-leak-kinds=all --error-exitcode=1 ./bin/task7_fixed$(EXE)
clean:
	rm -rf bin reports data.bin
