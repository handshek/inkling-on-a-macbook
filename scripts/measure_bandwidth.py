"""Measure how fast this Mac's GPU can actually READ memory (GB/s).

Apple quotes 153 GB/s for the base M5. That is the hardware's peak; what a real
GPU program gets is usually lower. We time the simplest possible read-heavy GPU
job: summing a multi-gigabyte array (every byte must be read once, almost no
maths). bytes / seconds = achieved read bandwidth. This is the number the
decode-speed ceiling should really be compared against.
"""
import time

import mlx.core as mx

def best(fn, n=5):
    ts = []
    for _ in range(n):
        t = time.perf_counter(); mx.eval(fn()); ts.append(time.perf_counter() - t)
    return min(ts), sorted(ts)[len(ts) // 2]

for gb, dtype, name in [(4, mx.float32, "float32"), (2, mx.uint8, "uint8"), (4, mx.float16, "float16")]:
    n = int(gb * 1e9 / dtype.size)  # MLX arrays are limited to 2^31 elements per dimension
    a = mx.ones((n,), dtype=dtype); mx.eval(a)
    tmin, tmed = best(lambda: a.sum())
    print(f"sum {gb} GB {name:8s}: best {gb / tmin:6.1f} GB/s   median {gb / tmed:6.1f} GB/s")
    del a

# matrix-vector product: the actual shape of the work in decoding (weights read once per token)
m = mx.random.normal((32768, 16384)).astype(mx.float16); v = mx.random.normal((16384,)).astype(mx.float16); mx.eval(m, v)
gb = m.nbytes / 1e9
tmin, tmed = best(lambda: m @ v)
print(f"matvec {gb:.2f} GB float16 : best {gb / tmin:6.1f} GB/s   median {gb / tmed:6.1f} GB/s")
