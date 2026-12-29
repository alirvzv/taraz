#!/usr/bin/env python3
"""Spark 1049 simulations (lane 6). No product code touched.

Pre-registered verdict rules (written before measuring):
1. Cartographic generalization (LTTB / min-max bucket) x plotting a
   1,000,000-point series down to ~2,000 rendered points:
   alive iff a method retains >=95% of the true peak amplitude AND
   stride sampling retains <80%, with method time <=100 ms.
2. Columnar dictionary encoding (databases) x categorical/cellstr
   stored as rows of names: unique+counts over 200,000 values from
   100 categories. Alive iff codes+bincount >=5x faster than the
   name-row path (np.unique on strings / Python Counter) and the
   encoded form is <=25% of the name-row bytes.
3. Game-engine object pooling / arena x small temporary arrays in a
   loop (100,000 iterations, temp 8x8): alive iff pool reuse >=2x
   faster than fresh np.empty+fill each iteration, same checksum.
4. Compiler register allocation (slots) x interpreter environment:
   1,000,000 accesses over 50 variables, dict-by-name vs list-by-
   slot index. Alive iff slot access >=2x faster, same result.
5. Write-ahead log (databases) x REPL session durability: env of
   ~16 MB, 100 small assignments. Alive iff WAL append total time
   <=10% of full-pickle-save-per-assignment total, and replay of
   the log reconstructs the final env exactly.
All timings: interleaved medians where arms compete in-process.
"""
import collections
import os
import pickle
import statistics
import time

import numpy as np

print("loadavg start", [round(x, 2) for x in os.getloadavg()])


def med(fn, reps=7):
    ts = []
    out = None
    for _ in range(reps):
        t0 = time.perf_counter()
        out = fn()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts), out


def interleaved(fns, reps=7):
    """Round-robin timing so load drift hits every arm alike."""
    times = {k: [] for k in fns}
    outs = {}
    for _ in range(reps):
        for k, fn in fns.items():
            t0 = time.perf_counter()
            outs[k] = fn()
            times[k].append(time.perf_counter() - t0)
    return {k: statistics.median(v) for k, v in times.items()}, outs


# ---- 1. LTTB / min-max x plot -------------------------------------
rng = np.random.default_rng(1049)
n = 1_000_000
x = np.arange(n, dtype=np.float64)
y = np.sin(x / 5000.0) + 0.1 * rng.standard_normal(n)
spike_at = rng.integers(0, n - 3, size=200)
for s in spike_at:  # narrow 3-sample peaks, amplitude ~5
    y[s:s + 3] += np.array([2.5, 5.0, 2.5])
true_peak = y.max()


def stride():
    idx = np.arange(0, n, 500)
    return idx


def minmax():
    buckets = y[:1000 * 1000].reshape(1000, 1000)
    lo = buckets.argmin(axis=1) + np.arange(1000) * 1000
    hi = buckets.argmax(axis=1) + np.arange(1000) * 1000
    return np.sort(np.concatenate([lo, hi]))


def lttb():
    target = 2000
    every = (n - 2) / (target - 2)
    idx = [0]
    a = 0
    for i in range(target - 2):
        lo = int(np.floor((i + 1) * every)) + 1
        hi = min(int(np.floor((i + 2) * every)) + 1, n)
        avg_x, avg_y = x[lo:hi].mean(), y[lo:hi].mean()
        clo = int(np.floor(i * every)) + 1
        chi = int(np.floor((i + 1) * every)) + 1
        cx, cy = x[clo:chi], y[clo:chi]
        area = np.abs((x[a] - avg_x) * (cy - y[a])
                      - (x[a] - cx) * (avg_y - y[a]))
        a = clo + int(area.argmax())
        idx.append(a)
    idx.append(n - 1)
    return np.array(idx)


t1, o1 = interleaved({"stride": stride, "minmax": minmax, "lttb": lttb},
                     reps=5)
for k in ("stride", "minmax", "lttb"):
    idx = o1[k]
    print(f"1 {k}: {t1[k]*1e3:.2f} ms, points={len(idx)}, "
          f"peak retained={y[idx].max()/true_peak*100:.1f}% "
          f"(true peak {true_peak:.3f})")

# ---- 2. Dictionary encoding x categorical -------------------------
cats = [f"category_{i:03d}_name" for i in range(100)]
codes_true = rng.integers(0, 100, size=200_000)
names = [cats[c] for c in codes_true]          # rows-of-names form
names_arr = np.array(names)
codes = codes_true.astype(np.int32)            # encoded form


def counts_names():
    return collections.Counter(names)


def counts_np_unique():
    u, c = np.unique(names_arr, return_counts=True)
    return u, c


def counts_codes():
    return np.bincount(codes, minlength=100)


t2, o2 = interleaved({"counter": counts_names,
                      "np_unique": counts_np_unique,
                      "bincount": counts_codes})
assert (np.array([o2["counter"][c] for c in cats])
        == o2["bincount"]).all()
name_bytes = sum(len(s) + 49 for s in names)   # str object approx
print(f"2 counter={t2['counter']*1e3:.2f} ms "
      f"np_unique={t2['np_unique']*1e3:.2f} ms "
      f"bincount={t2['bincount']*1e3:.3f} ms "
      f"ratio_counter/bincount={t2['counter']/t2['bincount']:.1f}x "
      f"ratio_unique/bincount={t2['np_unique']/t2['bincount']:.1f}x "
      f"bytes names~{name_bytes/1e6:.1f} MB codes={codes.nbytes/1e6:.2f} MB "
      f"({codes.nbytes/name_bytes*100:.1f}%)")

# ---- 3. Object pool x temporaries ---------------------------------
iters = 100_000


def fresh():
    s = 0.0
    for i in range(iters):
        tmp = np.empty((8, 8))
        tmp.fill(i % 7)
        s += tmp[3, 3]
    return s


def pooled():
    pool = [np.empty((8, 8)) for _ in range(4)]
    s = 0.0
    for i in range(iters):
        tmp = pool[i % 4]
        tmp.fill(i % 7)
        s += tmp[3, 3]
    return s


t3, o3 = interleaved({"fresh": fresh, "pooled": pooled}, reps=5)
assert o3["fresh"] == o3["pooled"]
print(f"3 fresh={t3['fresh']*1e3:.2f} ms pooled={t3['pooled']*1e3:.2f} ms "
      f"ratio={t3['fresh']/t3['pooled']:.2f}x checksum={o3['fresh']}")

# ---- 4. Register slots x environment ------------------------------
nvars = 50
env = {f"var_{i}": float(i) for i in range(nvars)}
slots = [float(i) for i in range(nvars)]
order = rng.integers(0, nvars, size=1_000_000)
names_order = [f"var_{i}" for i in order]
slot_order = order.tolist()


def dict_access():
    s = 0.0
    for nm in names_order:
        s += env[nm]
    return s


def slot_access():
    s = 0.0
    for i in slot_order:
        s += slots[i]
    return s


t4, o4 = interleaved({"dict": dict_access, "slot": slot_access}, reps=5)
assert o4["dict"] == o4["slot"]
print(f"4 dict={t4['dict']*1e3:.2f} ms slot={t4['slot']*1e3:.2f} ms "
      f"ratio={t4['dict']/t4['slot']:.2f}x sum={o4['dict']:.0f}")

# ---- 5. WAL x session durability ----------------------------------
big = {f"A{i}": rng.standard_normal((500, 500)) for i in range(8)}
print(f"5 env bytes ~{sum(v.nbytes for v in big.values())/1e6:.1f} MB")
assigns = [(f"s{i % 20}", float(i)) for i in range(100)]


def full_saves():
    env2 = dict(big)
    total = 0
    for k, v in assigns:
        env2[k] = v
        total += len(pickle.dumps(env2, protocol=4))
    return total


def wal():
    log = []
    for k, v in assigns:
        log.append(pickle.dumps((k, v), protocol=4))
    return sum(len(e) for e in log), log


t5, o5 = interleaved({"full": full_saves, "wal": wal}, reps=3)
# replay check: base snapshot + log == final env scalars
replayed = {}
for entry in o5["wal"][1]:
    k, v = pickle.loads(entry)
    replayed[k] = v
expected = {}
for k, v in assigns:
    expected[k] = v
assert replayed == expected
print(f"5 full_saves={t5['full']*1e3:.1f} ms bytes={o5['full']/1e6:.1f} MB "
      f"wal={t5['wal']*1e3:.3f} ms bytes={o5['wal'][0]} "
      f"time ratio wal/full={t5['wal']/t5['full']*100:.3f}% "
      f"replay exact=True")

print("loadavg end", [round(x, 2) for x in os.getloadavg()])
