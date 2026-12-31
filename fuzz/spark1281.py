#!/usr/bin/env python3
"""Step 1281 spark lane: seven NEW cross-domain collisions aimed at
Taraz's measured gaps (struct field access, real-script numerical
fidelity, IE toolbox depth, parallel lane/test sharding, help-text
search and duplicate detection, polynomial/convolution surface),
simulated cheaply.

Not repeats of sparks 1060-1267 (excluded-mechanism lists are in the
earlier spark notes; step 1267's seven were kahan, count-min,
splay, moore-hodgson, dsatur, winograd, importance sampling). None
of the seven mechanisms below exists in mr.py or BACKLOG-fa.md
under its name (grep -i 2026-12-30: welford, karatsuba,
quickselect, "robin hood", "jump consistent", simhash, knuth all 0
in both, and 0 in every earlier fuzz/spark*.py and
notes/spark*-fa.md; mr.py untouched). No repo code is imported;
plain Python + NumPy only, with exact/independent witnesses inside
the script. Three seeds are declared up front (1281, 12811,
128117); a collision survives iff its criterion holds in at least
two of the three seeds. Thresholds below were written before any
measurement and are not moved after. All seven arms are
deterministic counts/objectives under the declared seeds (no wall
clock), so verdicts reproduce exactly.

Pre-registered verdict rules:
  1. Welford online algorithm (streaming statistics) x variance
     fidelity on large-offset data: n=100000 values 1e9 + N(0,1)
     (declared large-offset regime). Incumbent: textbook
     E[x^2] - mean^2 population variance. Collision arm: Welford
     one-pass update. Exact witness: two-pass math.fsum variance
     of the shifted values x - 1e9. Survives iff incumbent
     absolute error > 0 and Welford absolute error / incumbent
     absolute error <= 0.01.
  2. Karatsuba multiplication (divide-and-conquer algebra) x
     polynomial convolution surface: polynomials of length 256,
     integer coefficients uniform in [-5, 5]. Incumbent: schoolbook
     convolution, 256*256 counted coefficient multiplications.
     Collision arm: Karatsuba recursion down to length-16 blocks
     (additions not counted in either arm, declared). Exact
     witness: NumPy integer convolution. Survives iff counted
     multiplication ratio <= 0.60 and the result equals the
     witness exactly.
  3. Quickselect (selection algorithms) x median/quantile without
     a full sort: n=20001 normal values, median is the target.
     Incumbent: mergesort of the whole array, comparisons counted
     in the merge step. Collision arm: randomized-pivot quickselect
     (pivot drawn from the seeded rng), comparisons counted in
     partition. Exact witness: NumPy median. Survives iff
     quickselect comparisons / mergesort comparisons <= 0.40 and
     the selected value equals the witness exactly.
  4. Robin Hood hashing (hash-table design) x struct field table
     probe tail under high load: table size 16384, n=14000
     distinct keys (load 0.854, declared), splitmix hashing,
     successful lookup of every key, probe counts recorded.
     Incumbent: plain linear probing. Collision arm: Robin Hood
     insertion (swap when the resident entry has smaller
     displacement). Witness: every key found in both tables.
     Survives iff p99 probe ratio (Robin Hood / linear) <= 0.75
     and mean probe ratio <= 1.05.
  5. Jump consistent hash (distributed-systems sharding) x
     parallel lane/test-shard assignment when the worker count
     grows: 50000 keys, buckets 16 -> 17. Incumbent: splitmix
     hash modulo bucket count. Collision arm: Lamping-Veach jump
     consistent hash. Survives iff moved-key fraction ratio
     (jump / modulo) <= 0.20 and the largest bucket share at 17
     buckets is <= 1.30x the mean share.
  6. SimHash (web near-duplicate detection) x duplicate
     help/documentation detection: vocabulary 5000 tokens, each
     document 200 distinct tokens; per seed 200 near-duplicate
     pairs sharing 180 of 200 tokens (declared 90% overlap) and
     200 unrelated pairs. 64-bit SimHash, equal token weights,
     splitmix token hashing. A pair is predicted near-duplicate
     iff Hamming distance <= 16 (declared cut). Survives iff
     classification accuracy over the 400 pairs >= 0.95 and mean
     near-duplicate Hamming distance <= 16.
  7. Knuth-Morris-Pratt search (string algorithms) x substring
     search on repetitive text: text is a run of 'a' of length
     drawn per seed in [28000, 32000] plus a final 'b'; pattern
     is a run of 'a' of length drawn per seed in [35, 45] plus a
     final 'b' (declared adversarial repetitive regime).
     Incumbent: naive scan, character comparisons counted.
     Collision arm: KMP with prefix function, comparisons counted
     in the scan (prefix-table construction not counted,
     declared). Exact witness: bytes.find position. Survives iff
     KMP comparisons / naive comparisons <= 0.50 and the KMP match
     position equals the witness.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import math

import numpy as np

SEEDS = [1281, 12811, 128117]


def _splitmix(x):
    x = (x + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
    x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
    x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
    return x ^ (x >> 31)


def c1(rng):
    n, offset = 100000, 1e9
    x = offset + rng.standard_normal(n)
    shifted = [float(v) - offset for v in x]
    mean_s = math.fsum(shifted) / n
    exact = math.fsum((v - mean_s) ** 2 for v in shifted) / n
    mean = float(np.mean(x))
    naive = float(np.mean(x * x)) - mean * mean
    count, w_mean, m2 = 0, 0.0, 0.0
    for v in x:
        count += 1
        delta = float(v) - w_mean
        w_mean += delta / count
        m2 += delta * (float(v) - w_mean)
    welford = m2 / n
    naive_err = abs(naive - exact)
    welford_err = abs(welford - exact)
    ratio = welford_err / naive_err if naive_err > 0 else float("inf")
    return (naive_err > 0 and ratio <= 0.01,
            {"exact_var": exact, "naive_err": naive_err,
             "welford_err": welford_err, "ratio": ratio})


def _karatsuba(a, b, counter):
    n = len(a)
    if n <= 16:
        out = np.zeros(2 * n - 1, dtype=np.int64)
        for i in range(n):
            for j in range(n):
                out[i + j] += a[i] * b[j]
                counter[0] += 1
        return out
    m = n // 2
    a0, a1 = a[:m], a[m:]
    b0, b1 = b[:m], b[m:]
    z0 = _karatsuba(a0, b0, counter)
    z2 = _karatsuba(a1, b1, counter)
    z1 = _karatsuba(a0 + a1, b0 + b1, counter) - z0 - z2
    out = np.zeros(2 * n - 1, dtype=np.int64)
    out[:len(z0)] += z0
    out[m:m + len(z1)] += z1
    out[2 * m:2 * m + len(z2)] += z2
    return out


def c2(rng):
    n = 256
    a = rng.integers(-5, 6, size=n).astype(np.int64)
    b = rng.integers(-5, 6, size=n).astype(np.int64)
    witness = np.convolve(a, b)
    counter = [0]
    result = _karatsuba(a, b, counter)
    schoolbook = n * n
    ratio = counter[0] / schoolbook
    exact = bool(np.array_equal(result, witness))
    return (ratio <= 0.60 and exact,
            {"ratio": ratio, "multiplications": counter[0],
             "schoolbook": schoolbook, "exact": exact})


def _mergesort_count(values):
    comparisons = [0]

    def sort(arr):
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left, right = sort(arr[:mid]), sort(arr[mid:])
        merged, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            comparisons[0] += 1
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        return merged + left[i:] + right[j:]

    sort(values)
    return comparisons[0]


def c3(rng):
    n = 20001
    values = rng.standard_normal(n)
    witness = float(np.median(values))
    sort_comps = _mergesort_count([float(v) for v in values])
    arr = [float(v) for v in values]
    target, lo, hi, comps = n // 2, 0, n - 1, 0
    while True:
        pivot_idx = int(rng.integers(lo, hi + 1))
        arr[pivot_idx], arr[hi] = arr[hi], arr[pivot_idx]
        pivot, store = arr[hi], lo
        for i in range(lo, hi):
            comps += 1
            if arr[i] < pivot:
                arr[store], arr[i] = arr[i], arr[store]
                store += 1
        arr[store], arr[hi] = arr[hi], arr[store]
        if store == target:
            selected = arr[store]
            break
        if store < target:
            lo = store + 1
        else:
            hi = store - 1
    ratio = comps / sort_comps
    return (ratio <= 0.40 and selected == witness,
            {"ratio": ratio, "quickselect_comps": comps,
             "mergesort_comps": sort_comps,
             "exact_median": selected == witness})


def c4(rng):
    size, n = 16384, 14000
    keys = [int(k) for k in rng.choice(10 ** 9, size=n, replace=False)]
    homes = [_splitmix(k) % size for k in keys]

    linear = [None] * size
    for key, home in zip(keys, homes):
        slot = home
        while linear[slot] is not None:
            slot = (slot + 1) % size
        linear[slot] = key

    robin = [None] * size  # entries are (key, displacement)
    for key, home in zip(keys, homes):
        cur_key, cur_dist, slot = key, 0, home
        while True:
            if robin[slot] is None:
                robin[slot] = (cur_key, cur_dist)
                break
            resident_key, resident_dist = robin[slot]
            if resident_dist < cur_dist:
                robin[slot] = (cur_key, cur_dist)
                cur_key, cur_dist = resident_key, resident_dist
            slot = (slot + 1) % size
            cur_dist += 1

    def probes(table, robin_hood):
        counts, found = [], 0
        for key, home in zip(keys, homes):
            slot, count = home, 1
            while True:
                entry = table[slot]
                entry_key = entry[0] if robin_hood else entry
                if entry_key == key:
                    found += 1
                    break
                slot = (slot + 1) % size
                count += 1
            counts.append(count)
        return np.array(counts, dtype=float), found

    linear_probes, linear_found = probes(linear, False)
    robin_probes, robin_found = probes(robin, True)
    mean_ratio = float(robin_probes.mean() / linear_probes.mean())
    p99_ratio = float(np.percentile(robin_probes, 99)
                      / np.percentile(linear_probes, 99))
    witness = linear_found == n and robin_found == n
    return (p99_ratio <= 0.75 and mean_ratio <= 1.05 and witness,
            {"mean_ratio": mean_ratio, "p99_ratio": p99_ratio,
             "linear_mean": float(linear_probes.mean()),
             "robin_mean": float(robin_probes.mean()),
             "linear_p99": float(np.percentile(linear_probes, 99)),
             "robin_p99": float(np.percentile(robin_probes, 99)),
             "linear_max": int(linear_probes.max()),
             "robin_max": int(robin_probes.max()),
             "all_found": witness})


def _jump_hash(keys, buckets):
    # Lamping-Veach jump consistent hash, vectorized over keys; the
    # per-key recurrence is unchanged.
    key = np.array(keys, dtype=np.uint64)
    b = np.full(len(keys), -1, dtype=np.int64)
    j = np.zeros(len(keys), dtype=np.int64)
    while np.any(j < buckets):
        active = j < buckets
        b[active] = j[active]
        with np.errstate(over="ignore"):
            key[active] = key[active] * np.uint64(2862933555777941757) \
                + np.uint64(1)
        j[active] = ((b[active] + 1) * (1 << 31)
                     / ((key[active] >> np.uint64(33)) + 1)).astype(np.int64)
    return b


def c5(rng):
    n_keys, before, after = 50000, 16, 17
    keys = [int(k) for k in rng.integers(0, 2 ** 63, size=n_keys)]
    jump_before = _jump_hash(keys, before)
    jump_after = _jump_hash(keys, after)
    jump_moved = np.mean(jump_before != jump_after)
    hashes = [_splitmix(k) for k in keys]
    modulo_moved = np.mean([h % before != h % after for h in hashes])
    ratio = float(jump_moved / modulo_moved)
    shares = np.bincount(jump_after, minlength=after) / n_keys
    max_share_ratio = float(shares.max() * after)
    return (ratio <= 0.20 and max_share_ratio <= 1.30,
            {"ratio": ratio, "jump_moved": float(jump_moved),
             "modulo_moved": float(modulo_moved),
             "max_share_ratio": max_share_ratio})


_TOKEN_BITS = {}


def _simhash(tokens):
    # Token hashes are cached; the +/-1 bit vote is unchanged.
    rows = []
    for token in tokens:
        token = int(token)
        if token not in _TOKEN_BITS:
            h = _splitmix(token * 0x100000001B3 + 0x9E3779B1)
            _TOKEN_BITS[token] = np.array(
                [(h >> i) & 1 for i in range(64)], dtype=np.int64)
        rows.append(_TOKEN_BITS[token])
    return np.sum(2 * np.array(rows) - 1, axis=0) > 0


def c6(rng):
    vocab, doc_len, shared, trials = 5000, 200, 180, 200
    near_distances, random_distances = [], []
    correct = 0
    for _ in range(trials):
        base = rng.choice(vocab, size=doc_len, replace=False)
        rest = np.setdiff1d(np.arange(vocab), base)
        near = np.concatenate(
            [base[:shared],
             rng.choice(rest, size=doc_len - shared, replace=False)])
        unrelated = rng.choice(vocab, size=doc_len, replace=False)
        base_hash = _simhash(base)
        near_distance = int(np.sum(base_hash != _simhash(near)))
        random_distance = int(np.sum(base_hash != _simhash(unrelated)))
        near_distances.append(near_distance)
        random_distances.append(random_distance)
        correct += int(near_distance <= 16)
        correct += int(random_distance > 16)
    accuracy = correct / (2 * trials)
    mean_near = float(np.mean(near_distances))
    return (accuracy >= 0.95 and mean_near <= 16,
            {"accuracy": accuracy, "mean_near_hamming": mean_near,
             "mean_random_hamming": float(np.mean(random_distances)),
             "max_near_hamming": int(max(near_distances)),
             "min_random_hamming": int(min(random_distances))})


def c7(rng):
    text_len = int(rng.integers(28000, 32001))
    pattern_run = int(rng.integers(35, 46))
    text = b"a" * text_len + b"b"
    pattern = b"a" * pattern_run + b"b"
    witness = text.find(pattern)

    naive_comps, naive_pos = 0, -1
    for i in range(len(text) - len(pattern) + 1):
        matched = True
        for j in range(len(pattern)):
            naive_comps += 1
            if text[i + j] != pattern[j]:
                matched = False
                break
        if matched:
            naive_pos = i
            break

    lps = [0] * len(pattern)
    length = 0
    for i in range(1, len(pattern)):
        while length > 0 and pattern[i] != pattern[length]:
            length = lps[length - 1]
        if pattern[i] == pattern[length]:
            length += 1
        lps[i] = length
    kmp_comps, kmp_pos, j = 0, -1, 0
    for i in range(len(text)):
        while True:
            kmp_comps += 1
            if text[i] == pattern[j]:
                j += 1
                break
            if j == 0:
                break
            j = lps[j - 1]
        if j == len(pattern):
            kmp_pos = i - len(pattern) + 1
            break
    ratio = kmp_comps / naive_comps
    return (ratio <= 0.50 and kmp_pos == witness
            and naive_pos == witness,
            {"ratio": ratio, "kmp_comps": kmp_comps,
             "naive_comps": naive_comps, "text_len": text_len,
             "pattern_run": pattern_run, "position": kmp_pos,
             "witness": witness})


COLLISIONS = [c1, c2, c3, c4, c5, c6, c7]
NAMES = ["welford online variance", "karatsuba polynomial",
         "quickselect median", "robin-hood field table",
         "jump-consistent sharding", "simhash near-duplicate",
         "kmp repetitive search"]


def main():
    for name, fn in zip(NAMES, COLLISIONS):
        wins, details = 0, []
        for seed in SEEDS:
            ok, info = fn(np.random.default_rng(seed))
            wins += int(ok)
            details.append(info)
        verdict = "SURVIVES" if wins >= 2 else "DEAD"
        print(f"{name}: {verdict} ({wins}/3 seeds)")
        for seed, info in zip(SEEDS, details):
            print(f"  seed {seed}: {info}")


if __name__ == "__main__":
    main()
