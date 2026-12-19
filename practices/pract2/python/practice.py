"""Tasks 10-12: typed ctypes bindings to the shared C library."""
import ctypes as C
import math
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
LIBNAME = 'libpractice.dylib' if sys.platform == 'darwin' else 'libpractice.so'
_lib = C.CDLL(str(ROOT / 'build' / LIBNAME))
_lib.rnd.argtypes = [C.POINTER(C.c_uint32)]
_lib.rnd.restype = C.c_uint32
_lib.sum.argtypes = [C.POINTER(C.c_double), C.c_size_t, C.c_double]
_lib.sum.restype = C.c_double
_lib.rsqrt.argtypes = [C.c_float]
_lib.rsqrt.restype = C.c_float
_lib.smooth.argtypes = [C.POINTER(C.c_double), C.POINTER(C.c_double), C.c_size_t, C.c_double]
_lib.smooth.restype = C.c_int

class Random:
    def __init__(self, seed=1):
        self.state = C.c_uint32(seed)

    def rnd(self):
        return int(_lib.rnd(C.byref(self.state)))

_random = Random()
rnd = _random.rnd

def sum(values, start=0.0):
    values = list(values)
    data = (C.c_double * len(values))(*values)
    return float(_lib.sum(data, len(values), start))

def rsqrt(x):
    """Approximation with one Newton iteration, calculated as float32 in C."""
    return float(_lib.rsqrt(x))

def rsqrt_python(x):
    """Same bit trick in Python; intermediate arithmetic uses Python float."""
    x = struct.unpack('f', struct.pack('f', x))[0]
    if math.isnan(x) or x < 0:
        return math.nan
    if x == 0:
        return math.inf
    if math.isinf(x):
        return 0.0
    if x < 2**-126:
        return rsqrt_python(x * 2**24) * 2**12
    bits = struct.unpack('I', struct.pack('f', x))[0]
    y = struct.unpack('f', struct.pack('I', 0x5f3759df - (bits >> 1)))[0]
    return y * (1.5 - 0.5 * x * y * y)

def smooth(values, alpha):
    values = list(values)
    data = (C.c_double * len(values))(*values)
    out = (C.c_double * len(values))()
    if _lib.smooth(data, out, len(values), alpha):
        raise ValueError('alpha must be finite and in [0, 1]')
    return list(out)

def smooth_python(values, alpha):
    if not math.isfinite(alpha) or not 0 <= alpha <= 1:
        raise ValueError('alpha must be finite and in [0, 1]')
    values = list(values)
    if not values:
        return []
    out = [float(values[0])]
    for x in values[1:]:
        out.append(alpha * x + (1 - alpha) * out[-1])
    return out

if __name__ == '__main__':
    print('rnd:', rnd())
    print('sum:', sum([1, 2, 3], 10))
    print('rsqrt(4):', rsqrt(4))
    print('smooth:', smooth([10, 20, 30, 40], 0.5))
