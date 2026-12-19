#!/usr/bin/env python3
"""Offline build for macOS/Linux. Lua sources are included in vendor/."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
parser = argparse.ArgumentParser()
parser.add_argument('--no-sdl', action='store_true', help='only console tasks')
args = parser.parse_args()
if sys.platform not in ('darwin', 'linux'):
    sys.exit('This build script targets macOS/Linux.')
cc = shlex.split(os.environ.get('CC', 'cc'))
mac = sys.platform == 'darwin'
build = ROOT / 'build'
build.mkdir(exist_ok=True)
if args.no_sdl:
    (build / 'engine').unlink(missing_ok=True)
obj = build / 'obj'
obj.mkdir(exist_ok=True)
lua = ROOT / 'vendor' / 'lua-5.4.8' / 'src'
flags = ['-std=c11', '-O2', '-fPIC', '-I' + str(lua), '-Isrc']
lua_flags = ['-DLUA_USE_MACOSX' if mac else '-DLUA_USE_LINUX']
libs = ['-lm'] + ([] if mac else ['-ldl'])

def run(cmd):
    subprocess.run(cmd, check=True)

def compile_lua(source):
    target = obj / (source.stem + '.o')
    run(cc + flags + lua_flags + ['-c', str(source), '-o', str(target)])
    return str(target)

sources = sorted(p for p in lua.glob('*.c') if p.name not in ('lua.c', 'luac.c'))
print('Building Lua 5.4.8 static library...', flush=True)
with ThreadPoolExecutor(max_workers=4) as pool:
    objects = list(pool.map(compile_lua, sources))
archive = str(build / 'liblua.a')
run(['ar', 'rcs', archive] + objects)
exports = ['-Wl,-export_dynamic'] if mac else ['-Wl,--export-dynamic']
run(cc + flags + lua_flags + [str(lua/'lua.c'), archive, '-o', str(build/'lua')] + exports + libs)
warnings = ['-Wall', '-Wextra', '-Wpedantic']
run(cc + flags + warnings + ['src/host.c', 'src/utils.c', 'src/files.c', 'src/practice.c', archive,
                           '-o', str(build/'host')] + exports + libs)
shared_name = 'libpractice.dylib' if mac else 'libpractice.so'
shared_flags = ['-dynamiclib', '-Wl,-install_name,@rpath/libpractice.dylib'] if mac else ['-shared']
run(cc + flags + warnings + shared_flags + ['src/practice.c', '-o', str(build/shared_name), '-lm'])
module_flags = ['-bundle', '-undefined', 'dynamic_lookup', '-Wl,-rpath,@loader_path'] if mac else ['-shared', '-Wl,-rpath,$ORIGIN']
run(cc + flags + warnings + module_flags + ['src/native_lua.c', '-L'+str(build), '-lpractice', '-o', str(build/'native.so')])
if not args.no_sdl:
    sdl = shutil.which('sdl2-config')
    if not sdl:
        sys.exit('Console tasks built. SDL2 missing: install SDL2, or use --no-sdl. See README.')
    sdl_flags = shlex.split(subprocess.check_output([sdl, '--cflags'], text=True))
    sdl_libs = shlex.split(subprocess.check_output([sdl, '--libs'], text=True))
    run(cc + flags + warnings + sdl_flags + ['src/engine.c', archive, '-o', str(build/'engine')] + sdl_libs + libs)
print('Build complete. Run: python3 tests/check.py', flush=True)
