CC ?= cc
CFLAGS ?= -O2
LUA = build/lua-5.4.8/src
FLAGS = -std=c11 -Wall -Wextra $(CFLAGS) -I$(LUA)
HASH = 4f18ddae154e793e46eeab727c59ef1c0c0c2b744e7b94219710d76f530629ae
SHA = $(shell command -v sha256sum || echo shasum -a 256)

.PHONY: all test
all: $(LUA)/lua

build/lua.tar.gz:
	mkdir -p build
	curl -fsSL https://www.lua.org/ftp/lua-5.4.8.tar.gz -o $@.tmp
	mv $@.tmp $@

$(LUA)/Makefile: build/lua.tar.gz
	echo "$(HASH)  $<" | $(SHA) -c -
	tar -xzf $< -C build
	touch $@

$(LUA)/lua: $(LUA)/Makefile
	$(MAKE) -C $(LUA) CC="$(CC)" MYCFLAGS="$(CFLAGS)" lua

test: $(LUA)/lua
	$(LUA)/lua tests/game.lua

SRC = src/main.c src/view.c
SDL = $(shell sdl2-config --cflags --libs)
all: build/rally

build/rally: $(SRC) src/view.h $(LUA)/lua
	$(CC) $(FLAGS) -DSDL_MAIN_HANDLED $(SRC) $(LUA)/liblua.a $(SDL) -lm -o $@

.PHONY: smoke
smoke: build/rally
	SDL_VIDEODRIVER=dummy ./build/rally --smoke

.PHONY: web
web: build/web/index.html

# Compile the runtime again for wasm32, excluding Lua's two standalone programs.
LUA_C = $(filter-out $(LUA)/lua.c $(LUA)/luac.c,$(wildcard $(LUA)/*.c))
.PHONY: offline
offline: build/rally.html
build/rally.html: WEB_FLAGS = -sSINGLE_FILE=1 -sMINIFY_HTML=0

build/web/index.html build/rally.html: $(SRC) src/view.h game.lua shell.html $(LUA)/Makefile
	mkdir -p build/web
	emcc -O2 -I$(LUA) $(SRC) $(LUA_C) -sUSE_SDL=2 -sALLOW_MEMORY_GROWTH=1 \
	  $(WEB_FLAGS) --embed-file game.lua --shell-file shell.html -o $@

.PHONY: web-test
web-test: build/check.js
	node build/check.js tests/game.lua

build/check.js: tests/game.lua game.lua $(LUA)/Makefile
	emcc -O1 -I$(LUA) $(LUA)/lua.c $(LUA_C) --embed-file game.lua \
	  --embed-file tests/game.lua -sEXIT_RUNTIME=1 -o $@
