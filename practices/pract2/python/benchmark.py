"""Print real timings, including wrapper overhead; no assumed C speedup."""
import argparse
import ctypes as C
import math
import platform
import timeit
import practice as p

parser = argparse.ArgumentParser()
parser.add_argument('--quick', action='store_true', help='small workload for JSLinux')
args = parser.parse_args()
repeats = 3 if args.quick else 5
scalar_calls = 1000 if args.quick else 100000
array_size = 1000 if args.quick else 100000
array_calls = 2 if args.quick else 20
buffer_calls = 5 if args.quick else 100

def measure(label, action, number):
    seconds = min(timeit.repeat(action, number=number, repeat=repeats)) / number
    print(f'{label:38} {seconds * 1e6:12.3f} us/call')
    return seconds

print(platform.platform())
print('Python', platform.python_version(), '| best of', repeats, '; mode:', 'quick' if args.quick else 'full')
print('Scalar calls:', scalar_calls, '| array length:', array_size,
      '| list calls:', array_calls, '| buffer calls:', buffer_calls)
c = measure('rsqrt C + ctypes', lambda: p.rsqrt(123.0), scalar_calls)
py = measure('rsqrt Python bit algorithm', lambda: p.rsqrt_python(123.0), scalar_calls)
measure('1 / math.sqrt (reference)', lambda: 1 / math.sqrt(123.0), scalar_calls)
print(f'Python bit algorithm / C: {py/c:.2f}x')
print('Relative error:', abs(p.rsqrt(123.0) * math.sqrt(123.0) - 1))

values = [float(i % 100) for i in range(array_size)]
c = measure('smooth C wrapper: list -> list', lambda: p.smooth(values, 0.3), array_calls)
py = measure('smooth Python: list -> list', lambda: p.smooth_python(values, 0.3), array_calls)
print(f'Python / C wrapper: {py/c:.2f}x')
data = (C.c_double * len(values))(*values)
out = (C.c_double * len(values))()
measure('smooth C: preallocated buffers', lambda: p._lib.smooth(data, out, len(values), 0.3), buffer_calls)
print('The buffer-only result excludes creating arrays and returning a Python list.')
