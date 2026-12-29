#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1070 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1060 (daemon/keep-alive, lazy SciPy, source-to-
source translation, ccache, parse cache, FFT batching, pushdown, COW
snapshot, ddmin, min-max decimation, dictionary categorical, object pool,
register slots, WAL, bloom filter, inverted help index, hash-consing,
bitmap index, bit-packing, Myers Levenshtein, sweep line, HyperLogLog,
Aho-Corasick). No repo code is imported; plain Python + NumPy only.

Pre-registered verdict rules (written before any measurement):
  1. Rope / chunk list (text editors) x string accumulation in a loop
     (measured competitor gap 162x): 2,000 chunks x 100 chars, result read
     once at the end. Baseline materialises a fresh string every step
     (MATLAB [s chunk] copy semantics, modelled with ''.join((s, chunk))
     so CPython's in-place += optimisation cannot hide the copies).
     Survive iff rope (append leaves, flatten once) >= 10x faster and the
     final string is exactly equal.
  2. Sorting network (hardware / Batcher) x sorting many short rows
     (k=8, 100,000 rows): vectorised compare-exchange across rows.
     Survive iff >= 1.5x faster than np.sort(axis=1) and output exactly
     equal on finite values (NaN excluded, declared). Network itself is
     proven on all 256 binary inputs (0-1 principle) before timing.
  3. LSD radix sort (punch-card / counting sort) x sort of doubles:
     order-preserving uint64 key transform, then 4 stable 16-bit passes,
     n=2,000,000. Survive iff >= 1.5x faster than np.argsort and the
     permutation exactly equals np.argsort(kind='stable') (no NaN in the
     sample; NaN placement is a declared implementation risk).
  4. Perfect hashing / open addressing (compiler symbol tables) x builtin
     dispatch over 7,179 names, 200,000 lookups: survive iff >= 1.5x
     faster than a Python dict lookup loop with identical results.
  5. Cache blocking (HPC) x fused elementwise y = a*b + c*d, n=4,000,000
     float64: blocked loop with reused buffers vs naive temporaries.
     Survive iff >= 1.3x faster and bitwise equal.
  6. Sparse table RMQ (data structures) x repeated range-min queries on a
     static array (IE window minima), n=262,144, 20,000 queries of mean
     length ~65,000: survive iff build+queries >= 5x faster than per-query
     np.min slice scans, all 20,000 answers exactly equal. Memory cost
     reported, not gated, but declared in the note.
  7. Sorted-array index (databases) x online median: 8,000 inserts with a
     median query after every insert, bisect.insort + O(1) median vs
     append + sorted() recompute per query. Survive iff >= 5x faster and
     the full median sequence is exactly equal.

Where a first implementation could be a slip rather than the idea
(strided columns for the network, 4-pass vs 1-pass radix, two buffers
vs one for blocking), the corrected form is also measured and the
verdict uses the best legitimate form; all numbers are printed.

Timing: interleaved ABAB repetitions, minimum reported (parallel lanes
load this machine; load noise is additive positive, so the minimum
estimates the code, not the load). Expensive baselines (6, 7) run once
and are declared as single runs. Deterministic seeds everywhere. Every
arm's result is asserted equal to its baseline/oracle before timing is
trusted.
"""
import bisect
import random
import time

import numpy as np


def interleaved(fa, fb, reps=5):
    ta, tb, oa, ob = [], [], None, None
    for r in range(reps):
        arms = [(fa, ta), (fb, tb)] if r % 2 == 0 else [(fb, tb), (fa, ta)]
        for fn, acc in arms:
            t0 = time.perf_counter(); out = fn(); acc.append((time.perf_counter() - t0) * 1e3)
            if fn is fa: oa = out
            else: ob = out
    return min(ta), oa, min(tb), ob


def once(fn):
    t0 = time.perf_counter(); out = fn()
    return (time.perf_counter() - t0) * 1e3, out


# ------------------------------------------------------------------ 1 rope
def spark1_rope():
    chunks = [f"{i:05d}" * 20 for i in range(2000)]  # 100 chars each

    def naive_copy():
        s = ""
        for c in chunks:
            s = "".join((s, c))  # fresh materialisation, MATLAB [s c] copy
        return s

    def rope():
        leaves = []
        for c in chunks:
            leaves.append(c)
        return "".join(leaves)  # flatten once, on first read

    assert naive_copy() == rope()
    tn, on, tr, orr = interleaved(naive_copy, rope, 7)
    assert on == orr and len(on) == 200_000
    ratio = tn / tr
    print(f"1 rope: naive-copy {tn:.3f} ms, rope {tr:.3f} ms, ratio {ratio:.1f}x, "
          f"final length {len(on):,}")
    print(f"  verdict: {'SURVIVE' if ratio >= 10 else 'DEAD'}")
    return ratio


# -------------------------------------------------------- 2 sorting network
def batcher_network(n):
    comps = []

    def merge(lo, length, r):
        step = r * 2
        if step < length:
            merge(lo, length, step)
            merge(lo + r, length, step)
            for i in range(lo + r, lo + length - r, step):
                comps.append((i, i + r))
        else:
            comps.append((lo, lo + r))

    def sort_range(lo, length):
        if length > 1:
            m = length // 2
            sort_range(lo, m)
            sort_range(lo + m, m)
            merge(lo, length, 1)

    sort_range(0, n)
    return comps


def spark2_network():
    comps = batcher_network(8)
    assert len(comps) == 19, len(comps)
    # 0-1 principle: prove the network on every binary input first
    for bits in range(256):
        row = [(bits >> i) & 1 for i in range(8)]
        x = row[:]
        for i, j in comps:
            if x[i] > x[j]:
                x[i], x[j] = x[j], x[i]
        assert x == sorted(row), (row, x)

    rng = np.random.default_rng(1070)
    a = rng.standard_normal((100_000, 8))

    def baseline():
        return np.sort(a, axis=1)

    lo_buf = np.empty(100_000)
    hi_buf = np.empty(100_000)

    def network():
        x = a.copy()
        for i, j in comps:
            np.minimum(x[:, i], x[:, j], out=lo_buf)
            np.maximum(x[:, i], x[:, j], out=hi_buf)
            x[:, i] = lo_buf
            x[:, j] = hi_buf
        return x

    def network_transposed():
        # contiguous per-position layout; both transposes are charged
        x = np.ascontiguousarray(a.T)
        for i, j in comps:
            np.minimum(x[i], x[j], out=lo_buf)
            np.maximum(x[i], x[j], out=hi_buf)
            x[i] = lo_buf
            x[j] = hi_buf
        return np.ascontiguousarray(x.T)

    assert np.array_equal(baseline(), network())
    assert np.array_equal(baseline(), network_transposed())
    tb, _, tn, _ = interleaved(baseline, network, 9)
    tt, _ = interleaved(baseline, network_transposed, 9)[2:]
    ratio = tb / min(tn, tt)
    print(f"2 sorting-network k=8: np.sort {tb:.3f} ms, network-strided {tn:.3f} ms, "
          f"network-transposed {tt:.3f} ms, best ratio {ratio:.2f}x, "
          f"rows 100,000, comparators {len(comps)}")
    print(f"  verdict: {'SURVIVE' if ratio >= 1.5 else 'DEAD'}")
    return ratio


# ------------------------------------------------------------ 3 radix sort
def spark3_radix():
    rng = np.random.default_rng(2070)
    n = 2_000_000
    a = rng.standard_normal(n)

    def baseline():
        return np.argsort(a)

    def radix():
        bits = a.view(np.uint64)
        # order-preserving transform: negative doubles flip all bits,
        # non-negative flip only the sign bit
        sign = np.uint64(0x8000000000000000)
        key = np.where(bits & sign, ~bits, bits | sign)
        order = np.arange(n)
        for shift in (0, 16, 32, 48):
            chunk = ((key[order] >> np.uint64(shift)) & np.uint64(0xFFFF)).astype(np.uint16)
            order = order[np.argsort(chunk, kind="stable")]
        return order

    ref = np.argsort(a, kind="stable")
    got = radix()
    assert np.array_equal(ref, got)
    assert np.array_equal(a[got], np.sort(a))
    def radix_single():
        bits = a.view(np.uint64)
        sign = np.uint64(0x8000000000000000)
        key = np.where(bits & sign, ~bits, bits | sign)
        return np.argsort(key, kind="stable")

    assert np.array_equal(ref, radix_single())
    tb, _, tr, _ = interleaved(baseline, radix, 5)
    t1, _ = interleaved(baseline, radix_single, 3)[2:]
    ratio = tb / min(tr, t1)
    print(f"3 radix-sort doubles: np.argsort {tb:.2f} ms, radix4x16 {tr:.2f} ms, "
          f"radix-single-stable {t1:.2f} ms, best ratio {ratio:.2f}x, n={n:,}")
    print(f"  verdict: {'SURVIVE' if ratio >= 1.5 else 'DEAD'}")
    return ratio


# --------------------------------------------------------- 4 perfect hashing
def spark4_perfect_hash():
    rng = random.Random(3070)
    syll = ["ma", "tri", "x", "sol", "ve", "fft", "inv", "eig", "svd", "lu",
            "qr", "chol", "pin", "rank", "norm", "det", "trace", "kron",
            "conv", "filt", "spec", "gram", "sort", "find", "sum", "mean",
            "std", "var", "cov", "corr", "lin", "log", "exp", "sqrt", "abs"]
    names = set()
    while len(names) < 7179:
        names.add("_".join(rng.choice(syll) for _ in range(rng.randint(1, 3)))
                  + (str(rng.randint(2, 99)) if rng.random() < 0.3 else ""))
    names = sorted(names)
    table_dict = {nm: i for i, nm in enumerate(names)}

    size = 16384
    mask = size - 1
    table = [None] * size
    for i, nm in enumerate(names):
        pos = hash(nm) & mask
        while table[pos] is not None:
            pos = (pos + 1) & mask
        table[pos] = (nm, i)

    queries = [rng.choice(names) for _ in range(200_000)]

    def dict_loop():
        total = 0
        d = table_dict
        for q in queries:
            total += d[q]
        return total

    def probe_loop():
        total = 0
        t = table
        m = mask
        for q in queries:
            pos = hash(q) & m
            while t[pos][0] != q:
                pos = (pos + 1) & m
            total += t[pos][1]
        return total

    assert dict_loop() == probe_loop()
    td, od, tp, op = interleaved(dict_loop, probe_loop, 5)
    assert od == op
    ratio = td / tp
    print(f"4 perfect-hash dispatch: dict {td:.2f} ms, open-addressing {tp:.2f} ms, "
          f"ratio {ratio:.2f}x, names {len(names):,}, lookups 200,000, "
          f"load {len(names)/size:.2f}")
    print(f"  verdict: {'SURVIVE' if ratio >= 1.5 else 'DEAD'}")
    return ratio


# ---------------------------------------------------------- 5 cache blocking
def spark5_blocking():
    rng = np.random.default_rng(4070)
    n = 4_000_000
    a, b, c, d = (rng.standard_normal(n) for _ in range(4))

    def naive():
        return a * b + c * d

    block = 65_536
    t1 = np.empty(block)
    t2 = np.empty(block)
    y = np.empty(n)

    def blocked():
        for s in range(0, n, block):
            e = min(s + block, n)
            m = e - s
            np.multiply(a[s:e], b[s:e], out=t1[:m])
            np.multiply(c[s:e], d[s:e], out=t2[:m])
            np.add(t1[:m], t2[:m], out=y[s:e])
        return y

    def blocked_one_buffer():
        for s in range(0, n, block):
            e = min(s + block, n)
            m = e - s
            np.multiply(a[s:e], b[s:e], out=y[s:e])
            np.multiply(c[s:e], d[s:e], out=t1[:m])
            np.add(y[s:e], t1[:m], out=y[s:e])
        return y

    assert np.array_equal(naive(), blocked())  # bitwise, same op order
    assert np.array_equal(naive(), blocked_one_buffer())
    tn, _, tb, _ = interleaved(naive, blocked, 7)
    t1, _ = interleaved(naive, blocked_one_buffer, 7)[2:]
    ratio = tn / min(tb, t1)
    print(f"5 cache-blocking fused: naive {tn:.2f} ms, blocked-2buf {tb:.2f} ms, "
          f"blocked-1buf {t1:.2f} ms, best ratio {ratio:.2f}x, n={n:,}, block {block:,}")
    print(f"  verdict: {'SURVIVE' if ratio >= 1.3 else 'DEAD'}")
    return ratio


# ------------------------------------------------------------ 6 sparse table
def spark6_sparse_table():
    rng = np.random.default_rng(5070)
    n = 262_144
    a = rng.standard_normal(n)
    q = 20_000
    starts = rng.integers(0, n - 1000, q)
    lengths = rng.integers(1000, 130_000, q)
    ends = np.minimum(starts + lengths, n)
    queries = list(zip(starts.tolist(), ends.tolist()))
    mean_len = float((ends - starts).mean())

    def baseline():
        return [float(np.min(a[l:r])) for l, r in queries]

    def build():
        levels = [a]
        step = 1
        while step * 2 <= n:
            prev = levels[-1]
            levels.append(np.minimum(prev[:-step], prev[step:]))
            step *= 2
        return levels

    t_build, levels = once(build)
    mem = sum(lv.nbytes for lv in levels)

    def sparse_queries():
        out = []
        for l, r in queries:
            k = (r - l).bit_length() - 1
            lv = levels[k]
            x = lv[l]
            y = lv[r - (1 << k)]
            out.append(float(x if x < y else y))
        return out

    tb, ob = once(baseline)  # single run, declared: ~1.3e9 elements scanned
    ts = min(once(sparse_queries)[0] for _ in range(3))
    _, os_ = once(sparse_queries)
    assert ob == os_
    total_sparse = t_build + ts
    ratio = tb / total_sparse
    print(f"6 sparse-table RMQ: slice-min {tb:.1f} ms (1 run), build {t_build:.2f} ms "
          f"+ queries {ts:.2f} ms = {total_sparse:.2f} ms, ratio {ratio:.1f}x, "
          f"n={n:,}, queries {q:,}, mean length {mean_len:,.0f}, "
          f"table {mem/1e6:.1f} MB = {mem/a.nbytes:.1f}x input")
    print(f"  verdict: {'SURVIVE' if ratio >= 5 else 'DEAD'}")
    return ratio


# ----------------------------------------------------------- 7 online median
def spark7_online_median():
    rng = random.Random(6070)
    stream = [rng.gauss(0.0, 1.0) for _ in range(8000)]

    def recompute():
        seen = []
        medians = []
        for v in stream:
            seen.append(v)
            s = sorted(seen)
            m = len(s)
            medians.append(s[m // 2] if m % 2 else (s[m // 2 - 1] + s[m // 2]) / 2.0)
        return medians

    def insort_median():
        s = []
        medians = []
        for v in stream:
            bisect.insort(s, v)
            m = len(s)
            medians.append(s[m // 2] if m % 2 else (s[m // 2 - 1] + s[m // 2]) / 2.0)
        return medians

    tb, ob = once(recompute)  # single runs, declared
    ti, oi = once(insort_median)
    assert ob == oi
    ratio = tb / ti
    print(f"7 online-median insort: recompute {tb:.1f} ms, insort {ti:.2f} ms, "
          f"ratio {ratio:.1f}x, inserts+queries 8,000 (single runs)")
    print(f"  verdict: {'SURVIVE' if ratio >= 5 else 'DEAD'}")
    return ratio


if __name__ == "__main__":
    print(f"loadavg {_os.getloadavg()}")
    spark1_rope()
    spark2_network()
    spark3_radix()
    spark4_perfect_hash()
    spark5_blocking()
    spark6_sparse_table()
    spark7_online_median()
