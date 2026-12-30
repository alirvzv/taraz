#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1079 (speed lane): single-output sort.

ext/misc/ext_speed1079.py wraps Interpreter._call_named so
a single-output sort on a large exact numeric ndarray is
answered with np.sort (real, with MATLAB NaN placement and
stable -0/+0 handling by delegation) or magnitude/phase
argsort (complex vector), replicating _call_named's
shadowing checks so a user sort still wins. Everything
else -- two outputs, small arrays, char/string/cell,
complex matrices or NaN, 'ComparisonMethod' 'abs'/'real'
mismatches, mixed +0/-0, unrecognised options -- delegates
whole to the captured predecessor. Pinned here: identical
results (value, dtype, shape, signbit outside NaN, output,
error type and message) with the predecessor seated vs the
wrapper seated, on arrays above the fast-path threshold
where the wrapper actually answers, plus delegated shapes
and errors; plus one loose timing sanity (the bench
numbers live in notes/bench/sort1079.py). NaN payload bits
are the one documented deviation (np.sort canonicalises
them), so NaN elements compare by placement only.
"""
import statistics
import time
import unittest

import numpy as np

import mr

PREV = mr._speed1079_originals
POST = mr._speed1079_patched
RNG = np.random.default_rng(1079)


def seat(methods):
    mr.Interpreter._call_named = methods["_call_named"]


def run(src, env=None):
    it = mr.Interpreter()
    if env:
        for name, value in env.items():
            it.env[name] = value.copy() \
                if isinstance(value, np.ndarray) else value
    it.run(mr.parse_source(src))
    return it


def same_value(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, np.ndarray):
        if a.shape != b.shape or a.dtype != b.dtype:
            return False
        if not np.array_equal(a, b, equal_nan=True):
            return False
        if a.dtype.kind == "f":
            keep = ~np.isnan(a)
            return np.array_equal(np.signbit(a[keep]),
                                  np.signbit(b[keep]))
        if a.dtype.kind == "c":
            keep = ~np.isnan(a)
            return np.array_equal(np.signbit(a.real[keep]),
                                  np.signbit(b.real[keep])) \
                and np.array_equal(
                    np.signbit(a.imag[keep]),
                    np.signbit(b.imag[keep]))
        return True
    if hasattr(a, "data") and hasattr(b, "data"):
        return a.data == b.data
    return a == b


class Speed1079(unittest.TestCase):
    def tearDown(self):
        seat(POST)

    def check(self, src, names, env=None):
        seat(PREV)
        pre = run(src, env)
        seat(POST)
        post = run(src, env)
        for name in names:
            self.assertIn(name, pre.env, src)
            self.assertIn(name, post.env, src)
            self.assertTrue(
                same_value(pre.env[name], post.env[name]),
                f"{src} :: {name}")
        self.assertEqual(pre.output, post.output, src)
        return post

    def check_error(self, src, env=None):
        seat(PREV)
        with self.assertRaises(Exception) as pre:
            run(src, env)
        seat(POST)
        with self.assertRaises(Exception) as post:
            run(src, env)
        self.assertEqual(type(pre.exception),
                         type(post.exception), src)
        self.assertEqual(str(pre.exception),
                         str(post.exception), src)

    def test_real_vector_and_matrix(self):
        v = RNG.random((1, 20000))
        self.check("w=sort(v);", ["w"], {"v": v})
        self.check("w=sort(v,'descend');", ["w"], {"v": v})
        self.check("w=sort(v,2,'descend');", ["w"], {"v": v})
        col = RNG.random((20000, 1))
        self.check("w=sort(v);", ["w"], {"v": col})
        self.check("w=sort(v,1,'descend');", ["w"],
                   {"v": col})
        mat = RNG.random((120, 90))
        for src in ("w=sort(A);", "w=sort(A,1);",
                    "w=sort(A,2);", "w=sort(A,2,'descend');",
                    "w=sort(A,'descend');"):
            self.check(src, ["w"], {"A": mat})
        cube = RNG.random((30, 25, 12))
        self.check("w=sort(A,3);", ["w"], {"A": cube})
        self.check("w=sort(A,3,'descend');", ["w"],
                   {"A": cube})
        # ties, inf, repeated values
        ties = RNG.integers(0, 5, (1, 20000)).astype(float)
        ties[0, ::5000] = np.inf
        ties[0, 1::7000] = -np.inf
        self.check("w=sort(v);", ["w"], {"v": ties})
        self.check("w=sort(v,'descend');", ["w"],
                   {"v": ties})
        # input is not mutated by the fast path
        seat(POST)
        post = run("w=sort(v);", {"v": v})
        self.assertTrue(np.array_equal(post.env["v"], v))

    def test_nan_placement(self):
        mat = RNG.random((120, 90))
        mat[::7, ::5] = np.nan
        for src in (
                "w=sort(A);", "w=sort(A,2);",
                "w=sort(A,'descend');",
                "w=sort(A,2,'descend');",
                "w=sort(A,'MissingPlacement','first');",
                "w=sort(A,'MissingPlacement','last');",
                "w=sort(A,2,'descend',"
                "'MissingPlacement','last');",
                "w=sort(A,2,'descend',"
                "'MissingPlacement','first');",
                "w=sort(A,'ComparisonMethod','real');"):
            self.check(src, ["w"], {"A": mat})
        vec = RNG.random((1, 20000))
        vec[0, ::999] = np.nan
        post = self.check("w=sort(v);", ["w"], {"v": vec})
        self.assertTrue(np.isnan(post.env["w"][0, -1]))
        post = self.check("w=sort(v,'descend');", ["w"],
                          {"v": vec})
        self.assertTrue(np.isnan(post.env["w"][0, 0]))

    def test_signed_zeros_and_dtypes(self):
        # mixed +0/-0 delegates (stable order is MATLAB's);
        # single-sign zeros take the fast path
        mixed = np.zeros((1, 20000))
        mixed[0, ::3] = -0.0
        mixed[0, 1::5] = 1.0
        mixed[0, 2::7] = -1.0
        self.check("w=sort(v);", ["w"], {"v": mixed})
        self.check("w=sort(v,'descend');", ["w"],
                   {"v": mixed})
        negzero = np.full((1, 20000), -0.0)
        negzero[0, ::4] = 2.0
        self.check("w=sort(v);", ["w"], {"v": negzero})
        self.check("w=sort(v,'descend');", ["w"],
                   {"v": negzero})
        for dtype in (np.float32, np.int64, np.uint8,
                      np.int16):
            arr = (RNG.random((1, 20000)) * 100).astype(dtype)
            self.check("w=sort(v);", ["w"], {"v": arr})
            self.check("w=sort(v,'descend');", ["w"],
                       {"v": arr})
        logical = RNG.random((1, 20000)) < 0.5
        self.check("w=sort(v);", ["w"], {"v": logical})
        self.check("w=sort(v,'descend');", ["w"],
                   {"v": logical})

    def test_complex(self):
        z = (RNG.standard_normal((1, 20000))
             + 1j * RNG.standard_normal((1, 20000)))
        self.check("w=sort(v);", ["w"], {"v": z})
        self.check("w=sort(v,'descend');", ["w"], {"v": z})
        self.check("w=sort(v,'ComparisonMethod','abs');",
                   ["w"], {"v": z})
        col = z.reshape(-1, 1)
        self.check("w=sort(v);", ["w"], {"v": col})
        # equal magnitudes, phases spread incl. pi and -pi
        theta = np.linspace(-np.pi, np.pi, 20000)
        ring = 2.0 * np.exp(1j * theta)
        RNG.shuffle(ring)
        ring = ring.reshape(1, -1)
        self.check("w=sort(v);", ["w"], {"v": ring})
        self.check("w=sort(v,'descend');", ["w"],
                   {"v": ring})
        # identical magnitude+phase, signed-zero components
        same = np.tile(np.array([1 + 0j, 1 - 0j, -1 + 0j,
                                 -1 - 0j]), 5000)
        same = same.reshape(1, -1)
        self.check("w=sort(v);", ["w"], {"v": same})
        self.check("w=sort(v,'descend');", ["w"],
                   {"v": same})
        # delegated complex shapes stay exact
        mat = z.reshape(100, 200)
        self.check("w=sort(A);", ["w"], {"A": mat})
        withnan = z.copy()
        withnan[0, ::1000] = complex(np.nan, 1.0)
        self.check("w=sort(v);", ["w"], {"v": withnan})
        self.check("w=sort(v,'descend');", ["w"],
                   {"v": withnan})
        self.check("w=sort(v,'ComparisonMethod','real');",
                   ["w"], {"v": z})

    def test_delegated_shapes(self):
        v = RNG.random((1, 20000))
        # two outputs: indices path unchanged, ties and NaN
        ties = RNG.integers(0, 4, (1, 20000)).astype(float)
        ties[0, ::3000] = np.nan
        self.check("[w,i]=sort(v);", ["w", "i"],
                   {"v": ties})
        self.check("[w,i]=sort(v,'descend');", ["w", "i"],
                   {"v": ties})
        # small arrays, char, cellstr, string array
        self.check("w=sort([3 1 2]);", ["w"])
        self.check("w=sort('cba');", ["w"])
        self.check("c={'pear','apple','fig'}; w=sort(c);",
                   ["w"])
        self.check('w=sort(["pear","apple","fig"]);', ["w"])
        big_char = "".join(RNG.choice(list("abcdef"),
                                      20000))
        self.check("w=sort(s);", ["w"], {"s": big_char})
        # ComparisonMethod abs on real delegates
        self.check("w=sort(v,'ComparisonMethod','abs');",
                   ["w"], {"v": v - 0.5})
        # dim past the end delegates (copy + ones indices)
        self.check("w=sort(v,3);", ["w"], {"v": v})
        self.check("[w,i]=sort(v,3);", ["w", "i"],
                   {"v": v})
        # handle to the builtin still reaches the fast path
        self.check("f=@sort; w=f(v);", ["w"], {"v": v})
        # a user function named sort shadows the builtin
        self.check("function y=sort(x); y=999; end;"
                   "w=sort(v);", ["w"], {"v": v})

    def test_errors(self):
        v = RNG.random((1, 20000))
        self.check_error("w=sort();")
        self.check_error("w=sort(v,0);", {"v": v})
        self.check_error("w=sort(v,'bogus');", {"v": v})
        self.check_error("w=sort(v,1,2);", {"v": v})
        self.check_error("[a,b,c]=sort(v);", {"v": v})
        self.check_error(
            "w=sort(v,'MissingPlacement','middle');",
            {"v": v})
        self.check_error("w=sort(v,'MissingPlacement');",
                         {"v": v})

    def test_timing_sanity(self):
        # Loose only: bench numbers live in
        # notes/bench/sort1079.py.
        v = RNG.random((1, 1_000_000))
        ast = mr.parse_source("w=sort(v);")
        times = {"pre": [], "post": []}
        for name, methods in (("pre", PREV), ("post", POST),
                              ("pre", PREV), ("post", POST)):
            seat(methods)
            it = mr.Interpreter()
            it.env["v"] = v.copy()
            t0 = time.process_time()
            it.run(ast)
            times[name].append(time.process_time() - t0)
            self.assertTrue(np.all(np.diff(
                it.env["w"].ravel()) >= 0))
        seat(POST)
        pre = statistics.median(times["pre"])
        post = statistics.median(times["post"])
        self.assertLess(post, 0.25 * pre,
                        f"pre {pre:.4f} post {post:.4f}")


if __name__ == "__main__":
    unittest.main()
