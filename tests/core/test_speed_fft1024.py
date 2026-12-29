#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for the small-fft third cut (speed lane).

ext/misc/ext_speed_fft1024.py seats one direct pocketfft c2c
layer on top of step 1022 for one-argument row/column vectors
under 2048 elements, with the snap inlined on the float view
(boolean-index write, same mask and +0.0 as copyto-where).
Pinned here: bit-equal output against the captured predecessor
fft on the fast path and on delegated forms, -0.0 normalisation
on zero/non-finite output, tiny parts still zeroed, and errors
staying the predecessor's. Timing and the snap-cost separation
live in notes/bench/speed-fft1024-fa.md; no wall-clock
assertions.
"""
import unittest

import numpy as np

import mr
from mr import EvalError, run_source

PREV = mr._speed_fft1024_originals
FFT = mr.BUILTINS["fft"]


def bits(a):
    return np.asarray(a).view(np.int64)


class FastPathBitEqual(unittest.TestCase):
    def check(self, x):
        got, ref = FFT(None, [x]), PREV["fft"](None, [x])
        self.assertEqual(got.shape, ref.shape)
        self.assertEqual(got.dtype, ref.dtype)
        np.testing.assert_array_equal(bits(got), bits(ref))

    def test_row_column_scalar(self):
        rng = np.random.default_rng(1024)
        self.check(np.sin(np.arange(1, 1025)).reshape(1, -1))
        self.check(np.cos(2 * np.pi * np.arange(64) / 64)
                   .reshape(-1, 1))
        self.check(rng.standard_normal((1, 999)))
        self.check(rng.standard_normal((2047, 1)))
        self.check(np.array([[5.0]]))
        self.check(np.zeros((1, 1024)))

    def test_complex_strided_fortran(self):
        rng = np.random.default_rng(5)
        self.check(rng.standard_normal((1024, 1))
                   + 1j * rng.standard_normal((1024, 1)))
        self.check(rng.standard_normal((1, 2048))[:, ::2])
        self.check(rng.standard_normal((2048, 1))[::2, :])
        self.check(np.asfortranarray(
            rng.standard_normal((1, 1024))))

    def test_minus_zero_and_nonfinite(self):
        self.check(np.array([[0.0, -0.0, 0.0, -0.0]]))
        self.check(np.array([[np.inf] + [0.0] * 15]))
        self.check(np.array([[np.nan] + [1.0] * 15]))
        self.check(np.array([[-np.inf] + [1.0] * 15]))

    def test_tiny_parts_still_zeroed(self):
        y = FFT(None, [np.cos(2 * np.pi * np.arange(64) / 64)
                       .reshape(1, -1)])
        self.assertTrue(np.all(y.imag == 0.0))
        self.assertEqual(y[0, 1], 32 + 0j)
        v = y.view(np.float64)
        self.assertFalse(np.any((v == 0.0) & np.signbit(v)))

    def test_language_level(self):
        env = run_source("x = sin(1:1024); y = fft(x); "
                         "m = max(abs(y));").env
        self.assertAlmostEqual(float(np.max(np.abs(env["y"]))),
                               float(env["m"]), places=12)
        self.assertEqual(env["y"].shape, (1, 1024))


class Delegation(unittest.TestCase):
    def check(self, args):
        got, ref = FFT(None, args), PREV["fft"](None, args)
        self.assertEqual(got.shape, ref.shape)
        np.testing.assert_array_equal(bits(got), bits(ref))

    def test_matrix_and_large_delegate(self):
        rng = np.random.default_rng(3)
        self.check([rng.standard_normal((37, 41))])
        self.check([np.asfortranarray(
            rng.standard_normal((37, 41)))])
        self.check([rng.standard_normal((64, 64))])
        self.check([rng.standard_normal((1, 4096))])

    def test_n_dim_empty_logical_bigendian(self):
        x = np.sin(np.arange(1, 65)).reshape(1, -1)
        self.check([x, np.array([[128.0]])])
        m = np.arange(12.0).reshape(3, 4)
        self.check([m, np.empty((0, 0)), np.array([[2.0]])])
        self.check([np.arange(64.0).reshape(4, 4, 4)])
        self.check([np.arange(8, dtype=np.float32)
                    .reshape(1, -1)])
        self.check([np.arange(8, dtype=np.complex64)
                    .reshape(1, -1)])
        self.check([np.empty((0, 0))])
        self.check([np.array([[True, False, True, False]])])
        be = np.arange(8.0).reshape(1, -1).astype(">f8")
        self.check([be])

    def test_errors_are_the_predecessors(self):
        for args in ([], [np.ones((1, 4))] * 5, ["abc"]):
            with self.assertRaises(EvalError):
                FFT(None, args)


if __name__ == "__main__":
    unittest.main()
