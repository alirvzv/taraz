#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1068 (speed lane): sortrows lexsort delegation.

ext/misc/ext_speed1068.py seats a wrapper on
BUILTINS["sortrows"] that takes only the plain numeric-matrix
case (2-D ndarray, dtype kind fiubc) and computes the row
permutation with one stable np.lexsort whose keys replicate
the core's successive stable per-column sorts (missing group,
sign*primary, sign*tie per _order_indices). Everything else
-- char/cellstr/string/table/tall/sparse input, ND, bad
column/direction/option -- delegates whole to the captured
predecessor, so its errors are the core's own. Pinned here:
identical results (value, dtype, shape, index, error type
and message) with the predecessor seated vs the wrapper
seated, across directions, NaN placement, ComparisonMethod,
ties/stability, dtypes, empties, delegated shapes and
errors; plus one loose timing sanity (the bench numbers
live in fuzz/bench1068.py).
"""
import statistics
import time
import unittest

import numpy as np

import mr

PREV = mr._speed1068_originals
POST = mr._speed1068_patched


def seat(methods):
    mr.BUILTINS["sortrows"] = methods["sortrows"]


def run(src, env=None):
    it = mr.Interpreter()
    if env:
        it.env.update(env)
    it.run(mr.parse_source(src))
    return it.env


def same_value(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, np.ndarray):
        if a.shape != b.shape or a.dtype != b.dtype:
            return False
        if not np.array_equal(a, b, equal_nan=True):
            return False
        # -0 and +0 are distinct stored values; NaN sign is
        # not pinned (the core rebuild may canonicalise it)
        if a.dtype.kind == "f":
            nz = ~np.isnan(a)
            return bool(np.array_equal(np.signbit(a)[nz],
                                       np.signbit(b)[nz]))
        if a.dtype.kind == "c":
            for part in (np.real, np.imag):
                pa, pb = part(a), part(b)
                nz = ~np.isnan(pa)
                if not np.array_equal(np.signbit(pa)[nz],
                                      np.signbit(pb)[nz]):
                    return False
            return True
        return True
    if isinstance(a, mr.StringArray):
        return a.shape == b.shape and a.data == b.data
    if isinstance(a, mr.CellArray):
        return a.shape == b.shape and all(
            same_value(x, y)
            for ra, rb in zip(a.data, b.data)
            for x, y in zip(ra, rb))
    return a == b


class SortrowsEquality(unittest.TestCase):
    def tearDown(self):
        seat(POST)

    def check(self, src, names=("B", "I"), env=None):
        seat(PREV)
        env_pre = run(src, env)
        seat(POST)
        env_post = run(src, env)
        for name in names:
            self.assertTrue(
                same_value(env_pre[name], env_post[name]),
                f"{name} in {src!r}: {env_pre[name]!r} vs "
                f"{env_post[name]!r}")

    def check_error(self, src, env=None):
        errs = []
        for methods in (PREV, POST):
            seat(methods)
            try:
                run(src, env)
            except Exception as exc:  # noqa: BLE001 - compared
                errs.append((type(exc), str(exc)))
            else:
                errs.append(None)
        seat(POST)
        self.assertIsNotNone(errs[0], f"no error for {src!r}")
        self.assertEqual(errs[0], errs[1], src)

    def test_directions_and_columns(self):
        A = np.array([[2., 5, 1], [1, 9, 2], [2, 3, 3],
                      [1, 9, 1], [2, 5, 0]])
        for src in (
                "[B,I]=sortrows(A);",
                "[B,I]=sortrows(A,[2 -1]);",
                "[B,I]=sortrows(A,3);",
                "[B,I]=sortrows(A,[1 2],'descend');",
                "[B,I]=sortrows(A,[2 1],{'descend','ascend'});",
                "[B,I]=sortrows(A,[2;1]);",  # column spec vector
                "[B,I]=sortrows(A,[2 2 -2]);",  # duplicate column
                "[B,I]=sortrows(A,[]);",  # empty spec: identity
                "B=sortrows(A);",
        ):
            self.check(src, ("B",) if src.startswith("B=")
                       else ("B", "I"), {"A": A.copy()})

    def test_nan_inf_signed_zero(self):
        A = np.array([[np.nan, 2.], [1, 9], [np.nan, 1],
                      [np.inf, 0], [-np.inf, 5], [1, 3],
                      [-0.0, 7], [0.0, 6], [np.nan, np.nan],
                      [2, np.nan]])
        for src in (
                "[B,I]=sortrows(A);",
                "[B,I]=sortrows(A,[1 2],'descend');",
                "[B,I]=sortrows(A,[-1 2]);",
                "[B,I]=sortrows(A,'MissingPlacement','first');",
                "[B,I]=sortrows(A,'MissingPlacement','last',"
                "'descend');",
                "[B,I]=sortrows(A,[2 1],'MissingPlacement',"
                "'first');",
                "[B,I]=sortrows(A,'ComparisonMethod','abs');",
                "[B,I]=sortrows(A,[-1 -2],"
                "'ComparisonMethod','abs');",
        ):
            self.check(src, env={"A": A.copy()})

    def test_complex_methods(self):
        A = np.array([[1 + 2j, 3], [1 - 2j, 1], [-1 + 0j, 2],
                      [0 - 1j, 4], [np.nan + 1j, 5],
                      [2 + np.nan * 1j, 6], [-2 - 0j, 7]])
        for comp in ("auto", "real", "abs"):
            for direc in ("ascend", "descend"):
                self.check(
                    f"[B,I]=sortrows(A,[1 2],'{direc}',"
                    f"'ComparisonMethod','{comp}');",
                    env={"A": A.copy()})
        self.check("[B,I]=sortrows(A,[-1 2]);",
                   env={"A": A.copy()})

    def test_dtypes_and_empties(self):
        cases = [
            np.array([[2, 1], [1, 9], [2, 0]], dtype=np.int32),
            np.array([[2, 1], [1, 9]], dtype=np.uint8),
            np.array([[True, False], [False, True],
                      [True, True]]),
            np.array([[2.5, 1], [1.5, 9]], dtype=np.float32),
            np.array([[2 + 1j], [1 - 1j]], dtype=np.complex64),
            # past 2**53 the float64 key conversion ties, in
            # the core and here alike
            np.array([[2**60 + 2, 1], [2**60, 2], [2**60 + 1, 3]],
                     dtype=np.int64),
            np.empty((0, 3)),
            np.empty((3, 0)),
            np.empty((0, 0)),
            np.array([[5.]]),
            np.array([[3., 1, 2]]),
            np.array([[3.], [1], [2]]),
            np.asfortranarray(np.array([[2., 1], [1, 9],
                                        [2, 0]])),
        ]
        for A in cases:
            self.check("[B,I]=sortrows(A);", env={"A": A.copy()})
            if A.shape[1]:
                self.check("[B,I]=sortrows(A,-1);",
                           env={"A": A.copy()})

    def test_random_against_predecessor(self):
        rng = np.random.default_rng(1068)
        it_env = {}
        for trial in range(120):
            n = int(rng.integers(0, 80))
            m = int(rng.integers(1, 5))
            A = rng.integers(0, 4, size=(n, m)).astype(float)
            if n:
                A[rng.random((n, m)) < 0.15] = np.nan
                A[rng.random((n, m)) < 0.05] = np.inf
            cols = rng.choice(m, size=int(rng.integers(1, m + 1)),
                              replace=True) + 1
            spec = (cols * rng.choice([1, -1], size=len(cols))
                    ).astype(float).reshape(1, -1)
            miss = str(rng.choice(["auto", "first", "last"]))
            it_env = {"A": A, "C": spec, "M": miss}
            self.check(
                "[B,I]=sortrows(A,C,'MissingPlacement',M);",
                env=dict(it_env))

    def test_delegated_input_kinds(self):
        # char / cellstr / string rows keep the core path
        self.check("[B,I]=sortrows({'b','x';'a','y';'b','a'});")
        self.check("B=sortrows('ba');", ("B",))
        self.check("[B,I]=sortrows([\"b\";\"a\";\"b\"]);")
        self.check(
            "T=table([2;1;2],[5;6;4]); S=sortrows(T); "
            "B=S{:,:};", ("B",))

    def test_errors_identical(self):
        A = np.array([[2., 1], [1, 9]])
        for src in (
                "B=sortrows();",
                "B=sortrows(A,0);",
                "B=sortrows(A,3);",
                "B=sortrows(A,1.5);",
                "B=sortrows(A,NaN);",
                "B=sortrows(A,Inf);",
                "B=sortrows(A,[1 -2],'descend');",
                "B=sortrows(A,1,{'ascend','descend'});",
                "B=sortrows(A,'bogus');",
                "B=sortrows(A,'MissingPlacement','middle');",
                "B=sortrows(A,'ComparisonMethod','bogus');",
                "B=sortrows(A,'MissingPlacement');",
                "B=sortrows(A,1,2);",
                "B=sortrows({1,2;3,4});",
        ):
            self.check_error(src, {"A": A.copy()})
        self.check_error("B=sortrows(rand(2,2,2));")

    def test_timing_sanity(self):
        # Loose only: bench numbers live in fuzz/bench1068.py
        # (measured post/pre ~0.031 at 100000x3). Since step 1090
        # the core itself is native-fast and the wrapper delegates
        # real input to it, so post now tracks pre instead of
        # beating it; the sanity is that delegation stays cheap
        # (bench1090.py carries the before/after numbers).
        rng = np.random.default_rng(20261229)
        A = rng.random((30_000, 3))
        times = {}
        for name, methods in (("pre", PREV), ("post", POST),
                              ("pre2", PREV), ("post2", POST)):
            seat(methods)
            it = mr.Interpreter()
            it.env["A"] = A.copy()
            ast = mr.parse_source("B=sortrows(A);")
            t0 = time.process_time()
            it.run(ast)
            times.setdefault(name[:4], []).append(
                time.process_time() - t0)
        seat(POST)
        pre = statistics.median(times["pre"])
        post = statistics.median(times["post"])
        self.assertLess(post, 3.0 * pre + 0.005,
                        f"pre {pre:.4f} post {post:.4f}")


if __name__ == "__main__":
    unittest.main()
