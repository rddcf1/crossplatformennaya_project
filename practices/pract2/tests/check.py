#!/usr/bin/env python3
import ctypes as C
import math
import os
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / 'python'))
import practice as p

def run(*cmd):
    subprocess.run([str(x) for x in cmd], check=True)

run('build/lua', '-e', 'print("Standalone Lua:", _VERSION)')
run('build/host')
run('build/host', 'lua/tasks1_7.lua')
run('build/lua', 'lua/task12.lua')
run('build/lua', 'tests/game_test.lua')

rng = p.Random(1)
assert [rng.rnd() for _ in range(3)] == [270369, 67634689, 2647435461]
assert p.Random(0).rnd() != 0
assert p.sum([]) == 0 and p.sum([1,2,3], 10) == 16
assert p.sum([1.5, -2.5, 3]) == 2
for x in [2**-149, 2**-126, 0.001, 0.5, 1, 2, 4, 123, 10000, 2**120]:
    actual = p.rsqrt(x)
    assert abs(actual * math.sqrt(x) - 1) < 0.0018, (x, actual)
assert math.isinf(p.rsqrt(0)) and math.isnan(p.rsqrt(-1))
assert p.rsqrt(math.inf) == 0 and math.isnan(p.rsqrt(math.nan))
values = [10,20,30,40]
assert p.smooth(values, 0.5) == [10,15,22.5,31.25]
for alpha in [0, 0.3, 0.5, 1]:
    for data in [[], [5], values, list(range(1000))]:
        actual, expected = p.smooth(data, alpha), p.smooth_python(data, alpha)
        assert len(actual) == len(expected)
        # C may fuse multiply-add on ARM; compare with floating-point tolerance.
        assert all(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
                   for a, b in zip(actual, expected))
for alpha in [-0.1, 1.1, math.nan, math.inf]:
    try:
        p.smooth(values, alpha)
        raise AssertionError('invalid alpha accepted')
    except ValueError:
        pass
assert p._lib.smooth(None, None, 1, 0.5) == -1
assert p._lib.smooth(None, None, 0, 0.5) == 0
data = (C.c_double * 4)(*values)
assert p._lib.smooth(data, data, 4, 0.5) == 0
assert list(data) == [10,15,22.5,31.25]
print('C library + Python: PASS', flush=True)

if (ROOT/'build/engine').exists():
    bmp = ROOT/'build/square.bmp'
    run('build/engine', 'lua/square.lua', '--headless', '--frames', '1', '--bmp', bmp)
    raw = bmp.read_bytes()
    offset = struct.unpack_from('<I', raw, 10)[0]
    width, height = struct.unpack_from('<ii', raw, 18)
    bpp = struct.unpack_from('<H', raw, 28)[0]
    assert (width, height, bpp) == (640,480,32)
    def pixel(x,y):
        pos = offset + ((height-1-y)*width + x)*4
        return tuple(raw[pos:pos+3])
    for x,y in [(0,0),(169,90),(470,390),(639,479)]:
        assert pixel(x,y) == (255,255,255)
    for x,y in [(170,90),(320,240),(469,389)]:
        assert pixel(x,y) == (0,0,0)
    run('build/engine', 'lua/game.lua', '--headless', '--frames', '120', '--bmp', 'build/game.bmp')
    print('SDL offscreen rendering: PASS', flush=True)
else:
    print('SDL checks: SKIPPED (engine not built)', flush=True)
print('All available checks passed. Run the C# example separately (README).')
