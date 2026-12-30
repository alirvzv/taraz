#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: sortrows native numeric path (step 1090) vs an independent
oracle implementing MATLAB semantics directly: stable lexicographic
order over the selected columns, per-column descend, NaN placed by
MissingPlacement ('auto' = last ascending, first descending) with
later columns still ordering NaN rows, -0.0 tying +0.0. Randomized
cases cover float64/float32/int/uint/logical, heavy ties, NaN/Inf,
column subsets and repeats, and every missing placement; complex
input (fallback path) is checked against the abs/real oracle too.
"""
import functools
import math

import numpy as np

import mr

it = mr.Interpreter()


def oracle_order(A, cols, signs, missing):
    """Stable lexicographic order from the MATLAB spec, by cmp."""
    def missing_first(descend):
        if missing == "first":
            return True
        if missing == "last":
            return False
        return descend

    def cmp(r1, r2):
        for c, descend in zip(cols, signs):
            x, y = float(A[r1, c - 1]), float(A[r2, c - 1])
            x_nan, y_nan = math.isnan(x), math.isnan(y)
            if x_nan and y_nan:
                continue
            if x_nan:
                return -1 if missing_first(descend) else 1
            if y_nan:
                return 1 if missing_first(descend) else -1
            if x != y:
                hit = -1 if x < y else 1
                return -hit if descend else hit
        return 0

    return sorted(range(A.shape[0]),
                  key=functools.cmp_to_key(cmp))


def run_sortrows(A, spec, extra=""):
    it.env["A"] = A
    it.run(mr.parse_source(f"[B, I] = sortrows(A, {spec}{extra});"))
    return it.env["B"], it.env["I"]


def check(A, cols, signs, missing="auto"):
    spec = "[" + " ".join(
        str(-c if s else c) for c, s in zip(cols, signs)) + "]"
    extra = "" if missing == "auto" else \
        f", 'MissingPlacement', '{missing}'"
    B, I = run_sortrows(A, spec, extra)
    want = oracle_order(np.asarray(A, dtype=float), cols, signs,
                        missing)
    got = [int(i) - 1 for i in np.asarray(I).ravel()]
    assert got == want, (A, cols, signs, missing, got, want)
    if A.shape != (1, 1):  # 1x1 results scalarize to double (old too)
        assert np.asarray(B).dtype == np.asarray(A).dtype, \
            (np.asarray(A).dtype, np.asarray(B).dtype, A.shape)
    assert np.array_equal(np.asarray(B), np.asarray(A)[want],
                          equal_nan=True)


rng = np.random.default_rng(1090)
cases = 0
for trial in range(300):
    n = int(rng.integers(0, 60))
    m = int(rng.integers(1, 5))
    style = trial % 5
    if style == 0:      # continuous float64
        A = rng.random((n, m)) * 4 - 2
    elif style == 1:    # heavy ties + NaN/Inf/-0.0
        A = rng.choice([0.0, -0.0, 1.0, 2.0, np.nan, np.inf,
                        -np.inf], size=(n, m))
    elif style == 2:    # float32 ties
        A = rng.integers(0, 4, (n, m)).astype(np.float32)
        if n:
            A[rng.random((n, m)) < 0.1] = np.nan
    elif style == 3:    # signed ints incl. extremes
        A = rng.choice([0, 1, -1, 7, -7], size=(n, m)).astype(
            np.int64)
    else:               # uint8 / logical alternating
        A = rng.integers(0, 3, (n, m)).astype(
            np.uint8 if trial % 10 == 4 else bool)
    k = int(rng.integers(1, m + 2))
    cols = [int(c) for c in rng.integers(1, m + 1, k)]
    signs = [bool(s) for s in rng.random(k) < 0.5]
    missing = ["auto", "first", "last"][trial % 3]
    check(A, cols, signs, missing)
    cases += 1

# int64 past 2**53 ties through the float64 conversion, as the
# old path tied it: 2**53 and 2**53+1 are one key, column 2 decides
big = 2**53
A = np.array([[big + 1, 2], [big, 1], [big + 2, 0]], dtype=np.int64)
check(A, [1, 2], [False, False])
check(A, [1, 2], [True, False])
cases += 2

# many tie runs (>2048) take the packed-void total-order branch
n = 20000
A = np.column_stack([np.repeat(rng.random(n // 2), 2),
                     rng.integers(0, 5, n).astype(float),
                     rng.random(n)])
check(A, [1, 2, 3], [False, True, False])
check(A, [1, 2, 3], [True, False, True], "last")
cases += 2

# default sortrows(A), direction string and cellstr forms
A = np.array([[2.0, 1.0], [1.0, 2.0], [1.0, 1.0], [np.nan, 0.0]])
it.env["A"] = A
it.run(mr.parse_source("[B, I] = sortrows(A);"))
assert [int(i) for i in it.env["I"].ravel()] == [3, 2, 1, 4]
it.run(mr.parse_source("[B, I] = sortrows(A, 'descend');"))
assert [int(i) for i in it.env["I"].ravel()] == [4, 1, 2, 3]
it.run(mr.parse_source(
    "[B, I] = sortrows(A, [1 2], {'ascend', 'descend'});"))
assert [int(i) for i in it.env["I"].ravel()] == [2, 3, 1, 4]
# single-output form
it.run(mr.parse_source("B = sortrows(A);"))
assert np.array_equal(np.asarray(it.env["B"]),
                      A[[2, 1, 0, 3]], equal_nan=True)

# complex input stays on the fallback path: abs/angle order (auto),
# real/imag order ('real'), NaN last ascending
C = np.array([[1 + 1j, 0], [1 - 1j, 0], [-2 + 0j, 0],
              [complex(np.nan, 0), 0], [0 - 3j, 0]])
it.env["A"] = C
it.run(mr.parse_source("[B, I] = sortrows(A);"))
assert [int(i) for i in it.env["I"].ravel()] == [2, 1, 3, 5, 4], \
    it.env["I"].ravel()
it.run(mr.parse_source(
    "[B, I] = sortrows(A, 1, 'ComparisonMethod', 'real');"))
assert [int(i) for i in it.env["I"].ravel()] == [3, 5, 2, 1, 4], \
    it.env["I"].ravel()

# ComparisonMethod 'abs' on real input falls back, order by |x|
R = np.array([[-3.0], [1.0], [-1.0], [2.0], [np.nan]])
it.env["A"] = R
it.run(mr.parse_source(
    "[B, I] = sortrows(A, 1, 'ComparisonMethod', 'abs');"))
assert [int(i) for i in it.env["I"].ravel()] == [2, 3, 4, 1, 5], \
    it.env["I"].ravel()

# cellstr sortrows unchanged
it.run(mr.parse_source(
    "C = {'b', 'x'; 'a', 'y'; 'a', 'x'}; [B, I] = sortrows(C);"))
assert [int(i) for i in it.env["I"].ravel()] == [3, 2, 1]

print(f"sortrows1090 guard PASS ({cases} randomized cases + forms)")
