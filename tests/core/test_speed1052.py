#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1052 (speed lane): redundant-length fft forms.

ext/misc/ext_speed1052.py fast-paths fft/ifft/fft2/ifft2/
fftn/ifftn when the length arguments are provably redundant
(fft(x, n) with n the transform length, fft(x, [], dim),
fft2(x, m, n) with m, n the shape, fftn(x, siz) with siz the
shape) by calling the captured predecessor with the single
argument. Pinned here: bit-equal output against the
predecessor called with the original arguments, on the fast
path and on delegated forms (padding/truncating lengths, dim
naming the other axis, symflags, other dtypes, empty input),
with errors staying the predecessor's. Timing lives in
notes/bench/speed1052.py; no wall-clock assertions.
"""
import unittest

import numpy as np

import mr
from mr import run_source

PREV = mr._speed1052_originals
NAMES = ("fft", "ifft", "fft2", "ifft2", "fftn", "ifftn")


def bits(a):
    return np.asarray(a).view(np.int64)


def scalar(v):
    return np.array([[float(v)]])


EMPTY = np.empty((0, 0))


class RedundantFormsBitEqual(unittest.TestCase):
    def check(self, name, args):
        got = mr.BUILTINS[name](None, args)
        ref = PREV[name](None, args)
        self.assertEqual(got.shape, ref.shape, name)
        self.assertEqual(got.dtype, ref.dtype, name)
        np.testing.assert_array_equal(bits(got), bits(ref),
                                      err_msg=name)

    def check_redundant(self, x):
        rows, cols = x.shape
        dim = 2 if rows == 1 < cols else 1
        n = cols if dim == 2 else rows
        for name in ("fft", "ifft"):
            self.check(name, [x, scalar(n)])
            self.check(name, [x, EMPTY])
            self.check(name, [x, EMPTY, scalar(dim)])
            self.check(name, [x, scalar(n), scalar(dim)])
            self.check(name, [x, np.array([[n]], dtype=np.int64)])
        for name in ("fft2", "ifft2"):
            self.check(name, [x, scalar(rows)])
            self.check(name, [x, scalar(rows), scalar(cols)])
            self.check(name, [x, EMPTY, scalar(cols)])
            self.check(name, [x, scalar(rows), EMPTY])
        for name in ("fftn", "ifftn"):
            self.check(name, [x, np.array([[rows, cols]],
                                           dtype=float)])
            self.check(name, [x, np.array([[rows], [cols]],
                                           dtype=float)])

    def test_row_column_matrix(self):
        rng = np.random.default_rng(1052)
        self.check_redundant(
            np.sin(np.arange(1, 65)).reshape(1, -1))
        self.check_redundant(
            np.sin(np.arange(1, 1025)).reshape(1, -1))
        self.check_redundant(
            np.cos(np.arange(256)).reshape(-1, 1))
        self.check_redundant(rng.standard_normal((64, 64)))
        self.check_redundant(rng.standard_normal((37, 53)))
        self.check_redundant(np.array([[2.0]]))
        self.check_redundant(np.zeros((1, 64)))

    def test_complex_and_hermitian(self):
        rng = np.random.default_rng(7)
        self.check_redundant(
            rng.standard_normal((1, 512))
            + 1j * rng.standard_normal((1, 512)))
        self.check_redundant(
            rng.standard_normal((32, 32))
            + 1j * rng.standard_normal((32, 32)))
        # Hermitian spectrum: ifft takes the real branch.
        spec = np.fft.fft(np.sin(np.arange(1, 1025)))
        self.check_redundant(spec.reshape(1, -1))

    def test_medium_and_boundary_sizes(self):
        rng = np.random.default_rng(11)
        self.check_redundant(rng.standard_normal((1, 4096)))
        self.check_redundant(rng.standard_normal((4096, 1)))
        self.check_redundant(rng.standard_normal((256, 256)))
        self.check_redundant(rng.standard_normal((1, 65536)))

    def test_nonfinite_and_signed_zero(self):
        x = np.array([[1.0, np.inf, -0.0, np.nan]])
        self.check_redundant(x)
        self.check_redundant(np.array([[0.0, -0.0, 0.0, -0.0]]))

    def test_strided_fortran(self):
        rng = np.random.default_rng(5)
        big = rng.standard_normal((128, 128))
        self.check_redundant(big[::2, ::2])
        self.check_redundant(np.asfortranarray(big[:64, :64]))


class DelegatedFormsBitEqual(unittest.TestCase):
    def check(self, name, args):
        got = mr.BUILTINS[name](None, args)
        ref = PREV[name](None, args)
        self.assertEqual(got.shape, ref.shape, name)
        self.assertEqual(got.dtype, ref.dtype, name)
        np.testing.assert_array_equal(bits(got), bits(ref),
                                      err_msg=name)

    def test_padding_and_truncating_lengths(self):
        x = np.sin(np.arange(1, 65)).reshape(1, -1)
        for name in ("fft", "ifft"):
            self.check(name, [x, scalar(128)])
            self.check(name, [x, scalar(32)])
            self.check(name, [x, scalar(0)])
        self.check("fft2", [x, scalar(4), scalar(128)])
        self.check("fftn", [x, np.array([[1.0, 128.0]])])
        self.check("fftn", [x, np.array([[1.0, 64.0, 1.0]])])

    def test_dim_naming_other_axis(self):
        # fft(M, n, 2) transforms rows, not the one-argument
        # form's columns; fft(row, 1, 1) is the identity axis.
        rng = np.random.default_rng(3)
        m = rng.standard_normal((16, 64))
        self.check("fft", [m, scalar(64), scalar(2)])
        self.check("ifft", [m, scalar(64), scalar(2)])
        row = np.sin(np.arange(1, 65)).reshape(1, -1)
        self.check("fft", [row, scalar(1), scalar(1)])
        col = row.T.copy()
        self.check("fft", [col, scalar(1), scalar(2)])

    def test_symflag_and_other_dtypes(self):
        x = np.sin(np.arange(1, 65)).reshape(1, -1)
        spec = np.fft.fft(x[0]).reshape(1, -1)
        self.check("ifft", [spec, scalar(64), scalar(2),
                            "symmetric"])
        self.check("ifft", [spec, EMPTY, EMPTY, "symmetric"])
        self.check("ifft", [x, scalar(64), "nonsymmetric"])
        self.check("fft", [x.astype(np.float32), scalar(64)])
        self.check("fft", [np.empty((0, 0)), scalar(0)])

    def test_one_argument_untouched(self):
        x = np.sin(np.arange(1, 65)).reshape(1, -1)
        for name in NAMES:
            self.check(name, [x])
            self.assertTrue(
                getattr(mr.BUILTINS[name], "_speed1052", False),
                name)


class ErrorsStayPredecessors(unittest.TestCase):
    def check_error(self, name, args):
        with self.assertRaises(Exception) as got:
            mr.BUILTINS[name](None, args)
        with self.assertRaises(Exception) as ref:
            PREV[name](None, args)
        self.assertEqual(type(got.exception),
                         type(ref.exception), name)
        self.assertEqual(str(got.exception),
                         str(ref.exception), name)

    def test_invalid_lengths_and_flags(self):
        x = np.sin(np.arange(1, 65)).reshape(1, -1)
        self.check_error("fft", [x, scalar(2.5)])
        self.check_error("fft", [x, scalar(-4)])
        self.check_error("fft", [x, "n"])
        self.check_error("fft", [x, np.array([[64.0 + 0j]])])
        self.check_error("fft2", [x, scalar(0), scalar(64)])
        self.check_error("ifft", [x, scalar(64), "bogus"])
        self.check_error("fftn", [x, np.array([[1.0]])])


class InterpreterForms(unittest.TestCase):
    def test_run_source_redundant_forms(self):
        it = run_source(
            "x = sin(1:64);"
            "a = fft(x, length(x)); b = fft(x);"
            "c = fft(x, [], 2); d = fft2(x, 1, 64);"
            "e = fftn(x, [1 64]); f = ifft(a, 64);"
            "da = max(abs(a - b)); dc = max(abs(c - b));"
            "dd = max(abs(d - b)); de = max(abs(e - b));"
            "df = max(abs(f - x));")
        for k in ("da", "dc", "dd", "de"):
            self.assertEqual(float(it.env[k].flat[0]), 0.0, k)
        self.assertLess(float(it.env["df"].flat[0]), 1e-12)


if __name__ == "__main__":
    unittest.main()
