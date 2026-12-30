#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1116 (speed lane): small-fft dispatch.

ext_speed1116 seats a cheaper _search_dirs/_find_plain_cached
(same folder list, same per-call folder-mtime freshness) and a
_call_named layer answering fft/ifft in one dispatch for the
taken form (exact 2-D float64/complex128/single, padded size
under 2048, optional integer n and dim 1/2 or []), delegating
everything else whole to the captured predecessor.

Every case is differential: the same call with the three
methods seated to mr._speed1116_originals (pre-1116 behaviour,
compat guards included) against mr._speed1116_patched, with
bit equality of shape, dtype and raw bytes, and identical
error type and message where the call errors. Shadowing is
covered by every route a user fft can win by: a user function,
a plain fft.m appearing in the current folder mid-session
(the freshness contract the cheaper check must keep), and a
nested function. The bench is fuzz/bench1116.py.
"""
import os
import tempfile
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1116_originals
PATCHED = mr._speed1116_patched


def seat(methods):
    for name, fn in methods.items():
        setattr(mr.Interpreter, name, fn)


class Speed1116Guard(unittest.TestCase):
    def setUp(self):
        seat(PATCHED)
        self.it = mr.Interpreter()

    def tearDown(self):
        seat(PATCHED)

    def both(self, name, args, requested=1):
        """(pre, post) results; an exception is its (type, str)."""
        out = []
        for methods in (ORIGINALS, PATCHED):
            seat(methods)
            try:
                out.append(self.it._call_named(
                    name,
                    [a.copy() if type(a) is np.ndarray else a
                     for a in args],
                    requested))
            except Exception as e:  # noqa: BLE001 - compared
                out.append((type(e).__name__, str(e)))
        seat(PATCHED)
        return out

    def assert_same(self, name, args, requested=1):
        pre, post = self.both(name, args, requested)
        if isinstance(pre, tuple):
            self.assertEqual(pre, post)
        else:
            self.assertEqual(pre.shape, post.shape)
            self.assertEqual(pre.dtype, post.dtype)
            self.assertEqual(pre.tobytes(), post.tobytes())
        return post

    def test_taken_forms_bit_equal(self):
        rng = np.random.default_rng(1116)
        for shape in [(1, 64), (64, 1), (8, 8), (3, 5), (1, 1),
                      (1, 1024), (31, 17)]:
            for dt in (np.float64, np.complex128, np.float32,
                       np.complex64):
                x = rng.standard_normal(shape).astype(dt)
                if dt in (np.complex128, np.complex64):
                    x = (x + 1j * rng.standard_normal(shape)) \
                        .astype(dt)
                for name in ("fft", "ifft"):
                    self.assert_same(name, [x])
                    self.assert_same(
                        name, [x, np.array([[16.0]])])
                    self.assert_same(
                        name, [x, np.array([[0.0]])])
                    self.assert_same(
                        name, [x, np.empty((0, 0)),
                               np.array([[2.0]])])
                    self.assert_same(
                        name, [x, np.array([[7.0]]),
                               np.array([[1.0]])])
                    self.assert_same(
                        name, [x, np.empty((0, 0)),
                               np.empty((0, 0))])

    def test_ifft_real_output_and_single(self):
        rng = np.random.default_rng(7)
        spec = np.fft.fft(rng.standard_normal((1, 64)))
        out = self.assert_same("ifft", [spec])
        self.assertEqual(out.dtype, np.float64)
        out = self.assert_same("ifft", [spec.astype(np.complex64)])
        self.assertEqual(out.dtype, np.float32)
        col = np.fft.fft(rng.standard_normal((64, 1)), axis=0)
        out = self.assert_same("ifft", [col])
        self.assertEqual(out.dtype, np.float64)

    def test_nonfinite_and_zero(self):
        for name in ("fft", "ifft"):
            self.assert_same(name, [np.array([[1.0, np.nan, 3.0]])])
            self.assert_same(name, [np.array([[1.0, np.inf, 3.0]])])
            self.assert_same(name, [np.zeros((1, 8))])
            self.assert_same(name, [np.array([[-0.0, -0.0]])])
            self.assert_same(
                name, [np.array([[complex(np.inf, 1.0), 2.0]])])

    def test_delegated_forms_and_errors(self):
        x = np.arange(8.0).reshape(1, -1)
        # delegated shapes/dtypes/forms, still bit-equal
        self.assert_same("fft", [np.arange(24.0).reshape(2, 3, 4)])
        self.assert_same("fft", [x.astype(np.int32)])
        self.assert_same("fft", [np.array([[True, False]])])
        self.assert_same("fft", [np.empty((0, 0))])
        self.assert_same("fft", [x, np.array([[4.0]]),
                                 np.array([[3.0]])])
        self.assert_same("ifft", [x, np.empty((0, 0)),
                                  np.empty((0, 0)), "symmetric"])
        self.assert_same("ifft", [x, "nonsymmetric"])
        # errors: identical type and message from the predecessor
        self.assert_same("fft", [])
        self.assert_same("fft", [x, np.array([[2.5]])])
        self.assert_same("fft", [x, np.array([[-1.0]])])
        self.assert_same("fft", [x, np.array([[1.0, 2.0]])])
        self.assert_same("fft", [x, np.array([[4.0]]),
                                 np.array([[0.0]])])
        self.assert_same("fft", ["abc"])
        self.assert_same("fft", [x], requested=2)
        self.assert_same("ifft", [x, "bogus"])

    def test_user_function_shadows(self):
        self.it.run(mr.parse_source(
            "function y = fft(x); y = x + 100; end"))
        self.it.env["x"] = np.ones((1, 4))
        for methods in (ORIGINALS, PATCHED):
            seat(methods)
            self.it.run(mr.parse_source("y = fft(x);"))
            self.assertTrue(np.array_equal(
                np.asarray(self.it.env["y"]),
                np.full((1, 4), 101.0)))
        seat(PATCHED)

    def test_plain_file_shadows_and_freshness(self):
        # an fft.m appearing in the current folder takes effect
        # on the next call under both seats (the folder-mtime
        # freshness contract), and removing it restores the
        # builtin.
        x = np.sin(np.arange(1, 9, dtype=float)).reshape(1, -1)
        with tempfile.TemporaryDirectory() as td:
            old = os.getcwd()
            os.chdir(td)
            try:
                for methods in (ORIGINALS, PATCHED):
                    seat(methods)
                    it = mr.Interpreter()
                    it.env["x"] = x
                    it.run(mr.parse_source("y = fft(x);"))
                    builtin = np.asarray(it.env["y"]).copy()
                    with open(os.path.join(td, "fft.m"), "w") as f:
                        f.write("function y = fft(x)\n"
                                "y = x + 100;\nend\n")
                    it.run(mr.parse_source("y = fft(x);"))
                    self.assertTrue(np.array_equal(
                        np.asarray(it.env["y"]), x + 100))
                    os.remove(os.path.join(td, "fft.m"))
                    # a fresh interpreter sees the builtin again
                    it = mr.Interpreter()
                    it.env["x"] = x
                    it.run(mr.parse_source("y = fft(x);"))
                    self.assertEqual(
                        np.asarray(it.env["y"]).tobytes(),
                        builtin.tobytes())
            finally:
                os.chdir(old)
                seat(PATCHED)

    def test_statement_level_shadowing(self):
        # variable, handle and profiler routes at statement
        # level, where the eval_call layer sits
        for methods in (ORIGINALS, PATCHED):
            seat(methods)
            it = mr.Interpreter()
            it.run(mr.parse_source(
                "fft = [10 20 30]; y = fft(2);"))
            self.assertEqual(float(np.asarray(it.env["y"])
                                   .ravel()[0]), 20.0)
            it.run(mr.parse_source(
                "fft = @(x) x + 100; y = fft(1);"))
            self.assertEqual(float(np.asarray(it.env["y"])
                                   .ravel()[0]), 101.0)
            it = mr.Interpreter()
            it.env["x"] = np.ones((1, 4))
            it.run(mr.parse_source(
                "profile('on'); y = fft(x); profile('off');"))
            self.assertEqual(
                it._profile_data.get("fft", [0])[0], 1)
        seat(PATCHED)

    def test_search_dirs_equivalent(self):
        # the cheaper folder list is the core's list, for the
        # plain path and for relative/duplicate entries alike
        for path in ([], ["."], ["sub", ".", "sub"],
                     ["/tmp", "rel/dir"]):
            self.it._path = list(path)
            seat(ORIGINALS)
            want = self.it._search_dirs()
            seat(PATCHED)
            self.assertEqual(self.it._search_dirs(), want)
        self.it._path = []
        seat(PATCHED)


if __name__ == "__main__":
    unittest.main()
