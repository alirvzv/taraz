#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1017 (speed lane): small-fft dispatch, second cut.

ext/misc/ext_speed1017.py seats on top of step 1012: a bound-locals
_snap_tiny (direct float view, comparison finite test, same four
passes and threshold) and an fft fast path that calls pocketfft's
c2c directly after a lazy probe, delegating everything else to the
1012 fft. Pinned here: bit-equal output against the captured 1012
fft and snap on the fast path and on delegated forms, -0.0
normalisation on zero/non-finite output, and errors staying the
predecessor's. Timing lives in notes/bench/speed1017-fa.md; no
wall-clock assertions.
"""
import unittest

import numpy as np

import mr
from mr import EvalError, run_source

PREV = mr._speed1017_originals
FFT = mr.BUILTINS["fft"]


def bits(a):
    return np.asarray(a).view(np.float64)


class FastPathBitEqual(unittest.TestCase):
    def check(self, x):
        got, ref = FFT(None, [x]), PREV["fft"](None, [x])
        self.assertEqual(got.shape, ref.shape)
        self.assertEqual(got.dtype, ref.dtype)
        np.testing.assert_array_equal(bits(got), bits(ref))

    def test_row_column_matrix_scalar(self):
        rng = np.random.default_rng(1017)
        self.check(np.sin(np.arange(1, 1025)).reshape(1, -1))
        self.check(np.cos(2 * np.pi * np.arange(64) / 64).reshape(-1, 1))
        self.check(rng.standard_normal((37, 41)))
        self.check(rng.standard_normal((1, 999)))
        self.check(rng.standard_normal((1, 2047)))
        self.check(np.array([[5.0]]))
        self.check(np.zeros((1, 16)))

    def test_complex_and_strided_and_fortran(self):
        rng = np.random.default_rng(5)
        self.check(rng.standard_normal((1, 256))
                   + 1j * rng.standard_normal((1, 256)))
        self.check(rng.standard_normal((2, 2048))[:, ::2]
                   [:1, :].copy()[:, :1024])
        self.check(np.asfortranarray(rng.standard_normal((1, 1024))))
        self.check(np.asfortranarray(rng.standard_normal((37, 41))))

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

    def test_n_and_dim_forms(self):
        x = np.sin(np.arange(1, 65)).reshape(1, -1)
        self.check([x, np.array([[128.0]])])
        m = np.arange(12.0).reshape(3, 4)
        self.check([m, np.empty((0, 0)), np.array([[2.0]])])

    def test_large_empty_logical_bigendian(self):
        rng = np.random.default_rng(3)
        self.check([rng.standard_normal((1, 4096))])
        self.check([np.empty((0, 0))])
        self.check([np.array([[True, False, True, False]])])
        be = np.arange(8.0).reshape(1, -1).astype(">f8")
        self.check([be])

    def test_errors_are_the_predecessors(self):
        for args in ([], [np.ones((1, 4))] * 5, ["abc"]):
            with self.assertRaises(EvalError):
                FFT(None, args)


class SnapBitEqual(unittest.TestCase):
    def check(self, z):
        got = mr._snap_tiny(z.copy())
        ref = PREV["snap"](z.copy())
        np.testing.assert_array_equal(bits(got), bits(ref))

    def test_shapes_and_orders(self):
        rng = np.random.default_rng(11)
        z = rng.standard_normal((1, 1024)) \
            + 1j * rng.standard_normal((1, 1024))
        self.check(z)
        self.check(np.asfortranarray(
            rng.standard_normal((37, 41))
            + 1j * rng.standard_normal((37, 41))))
        self.check(z[:, ::2])          # non-contiguous: delegates
        self.check(np.array([[1 + 1j, 1.2e-12 + 0j]]))  # 1012 band
        self.check(np.empty((0, 0), dtype=complex))

    def test_minus_zero_and_nonfinite(self):
        for z in (np.array([[-0.0 + 0j, 0.0 - 0j]]),
                  np.array([[np.inf + 0j, -0.0 + 0j]]),
                  np.array([[np.nan + 0j, -0.0 - 0j]]),
                  np.array([[-np.inf - 0j, 1.0 + 0j]])):
            self.check(z)

    def test_tiny_parts_still_zeroed(self):
        y = FFT(None, [np.cos(2 * np.pi * np.arange(64) / 64)
                       .reshape(1, -1)])
        self.assertTrue(np.all(y.imag == 0.0))
        self.assertEqual(y[0, 1], 32 + 0j)


if __name__ == "__main__":
    unittest.main()
