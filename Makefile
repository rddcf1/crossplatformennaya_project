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

