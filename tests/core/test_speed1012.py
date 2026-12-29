#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1012 (speed lane): small-fft dispatch.

ext/misc/ext_speed1012.py seats a faster _snap_tiny (four passes,
no complex-abs sqrt) and a narrow fft fast path (one argument,
2-D float64/complex128, under 2048 elements), delegating
everything else to the captured originals. Pinned here: bit-equal
output against the original builtin on the fast path, delegation
identity on the forms outside it, the one explicit tolerance --
the snap threshold is 1e-12 of the largest component magnitude
rather than of the largest modulus, so a component in
(1e-12*m, sqrt(2)*1e-12*m] may survive where the original zeroed
it -- and -0.0 normalisation on zero/non-finite output. Timing
lives in notes/bench/speed1012-fa.md; no wall-clock assertions.
"""
import unittest

import numpy as np

import mr
from mr import EvalError, run_source

ORIG = mr._speed1012_originals
FFT = mr.BUILTINS["fft"]


def bits(a):
    return np.asarray(a).view(np.float64)


class FastPathBitEqual(unittest.TestCase):
    def check(self, x):
        got, ref = FFT(None, [x]), ORIG["fft"](None, [x])
        self.assertEqual(got.shape, ref.shape)
        self.assertEqual(got.dtype, ref.dtype)
        np.testing.assert_array_equal(bits(got), bits(ref))

    def test_row_column_matrix_scalar(self):
        rng = np.random.default_rng(1012)
        self.check(np.sin(np.arange(1, 1025)).reshape(1, -1))
        self.check(np.cos(2 * np.pi * np.arange(64) / 64).reshape(-1, 1))
        self.check(rng.standard_normal((37, 41)))
        self.check(rng.standard_normal((1, 999)))
        self.check(np.array([[5.0]]))
        self.check(np.zeros((1, 16)))

    def test_complex_input(self):
        rng = np.random.default_rng(5)
        self.check(rng.standard_normal((1, 256))
                   + 1j * rng.standard_normal((1, 256)))

    def test_against_numpy_reference(self):
        x = np.sin(np.arange(1, 1025)).reshape(1, -1)
        ref = np.fft.fft(x, axis=1)
        np.testing.assert_allclose(FFT(None, [x]), ref,
                                   rtol=0, atol=1e-9)

    def test_language_level(self):
        env = run_source("x = sin(1:1024); y = fft(x); "
                         "m = max(abs(y));").env
        self.assertAlmostEqual(float(np.max(np.abs(env["y"]))),
                               float(env["m"]), places=12)
        self.assertEqual(env["y"].shape, (1, 1024))


class Delegation(unittest.TestCase):
    def check(self, args):
        got, ref = FFT(None, args), ORIG["fft"](None, args)
        self.assertEqual(got.shape, ref.shape)
        np.testing.assert_array_equal(bits(got), bits(ref))

    def test_n_and_dim_forms(self):
        x = np.sin(np.arange(1, 65)).reshape(1, -1)
        self.check([x, np.array([[128.0]])])
        self.check([x, np.array([[32.0]])])
        m = np.arange(12.0).reshape(3, 4)
        self.check([m, np.empty((0, 0)), np.array([[2.0]])])
        self.check([m, np.array([[8.0]]), np.array([[1.0]])])

    def test_large_and_empty_and_logical(self):
        rng = np.random.default_rng(3)
        self.check([rng.standard_normal((1, 4096))])
        self.check([np.empty((0, 0))])
        self.check([np.array([[True, False, True, False]])])

    def test_errors_are_the_originals(self):
        for args in ([], [np.ones((1, 4))] * 5, ["abc"]):
            with self.assertRaises(EvalError):
                FFT(None, args)


class SnapTolerance(unittest.TestCase):
    def test_band_is_the_only_divergence(self):
        # Largest modulus sqrt(2), largest component 1: the
        # original threshold sqrt(2)*1e-12 zeroes 1.2e-12, the
        # fast threshold 1e-12 keeps it. Divergence bounded by
        # sqrt(2)*1e-12 of the largest component.
        z = np.array([[1 + 1j, 1.2e-12 + 0j]])
        ref = ORIG["snap"](z.copy())
        got = mr._snap_tiny(z.copy())
        self.assertEqual(ref[0, 1], 0j)
        self.assertEqual(got[0, 1], 1.2e-12 + 0j)
        self.assertLessEqual(np.max(np.abs(got - ref)),
                             np.sqrt(2) * 1e-12)

    def test_minus_zero_normalised(self):
        for z in (np.array([[-0.0 + 0j, 0.0 - 0j]]),
                  np.array([[np.inf + 0j, -0.0 + 0j]]),
                  np.array([[np.nan + 0j, -0.0 - 0j]])):
            got = mr._snap_tiny(z.copy())
            ref = ORIG["snap"](z.copy())
            np.testing.assert_array_equal(
                np.signbit(bits(got)[np.isfinite(bits(got))]),
                np.signbit(bits(ref)[np.isfinite(bits(ref))]))

    def test_tiny_parts_still_zeroed(self):
        # The display contract the snap exists for: a cosine
        # spectrum's numerical-zero imaginary parts are exact 0.
        y = FFT(None, [np.cos(2 * np.pi * np.arange(64) / 64)
                       .reshape(1, -1)])
        self.assertTrue(np.all(y.imag == 0.0))
        self.assertEqual(y[0, 1], 32 + 0j)


if __name__ == "__main__":
    unittest.main()
