#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1022 (speed lane): medium-fft dispatch.

ext/misc/ext_speed1022.py extends step 1017's narrow fft form
upward to the core workers threshold: one argument, 2-D
float64/complex128, 2048 <= size < 65536, real input through
pocketfft r2c plus conjugate-mirror expansion, complex through
c2c, both probed lazily. Pinned here: bit-equal output against
the captured predecessor fft on the fast path and on delegated
forms, -0.0 normalisation on zero/non-finite output, and errors
staying the predecessor's. Timing lives in
notes/bench/speed1022-fa.md; no wall-clock assertions.
"""
import unittest

import numpy as np

import mr
from mr import EvalError, run_source

PREV = mr._speed1022_originals
FFT = mr.BUILTINS["fft"]


def bits(a):
    return np.asarray(a).view(np.float64)


class FastPathBitEqual(unittest.TestCase):
    def check(self, x):
        got, ref = FFT(None, [x]), PREV["fft"](None, [x])
        self.assertEqual(got.shape, ref.shape)
        self.assertEqual(got.dtype, ref.dtype)
        np.testing.assert_array_equal(bits(got), bits(ref))

    def test_row_column_matrix(self):
        rng = np.random.default_rng(1022)
        self.check(np.sin(np.arange(1, 4097)).reshape(1, -1))
        self.check(np.cos(2 * np.pi * np.arange(4096) / 4096)
                   .reshape(-1, 1))
        self.check(rng.standard_normal((64, 64)))
        self.check(rng.standard_normal((1024, 8)))
        self.check(rng.standard_normal((8, 1024)))
        self.check(rng.standard_normal((255, 255)))
        self.check(np.zeros((64, 64)))

    def test_odd_prime_and_boundary_sizes(self):
        rng = np.random.default_rng(7)
        self.check(rng.standard_normal((1, 2047)))   # below: 1017
        self.check(rng.standard_normal((1, 2048)))   # first here
        self.check(rng.standard_normal((999, 3)))
        self.check(rng.standard_normal((3, 999)))
        self.check(rng.standard_normal((1, 3000)))
        self.check(rng.standard_normal((3000, 1)))
        self.check(rng.standard_normal((256, 256)))  # 65536: core

    def test_complex_strided_fortran(self):
        rng = np.random.default_rng(5)
        self.check(rng.standard_normal((64, 64))
                   + 1j * rng.standard_normal((64, 64)))
        self.check(rng.standard_normal((1, 4096))
                   + 1j * rng.standard_normal((1, 4096)))
        self.check(rng.standard_normal((128, 128))[:, ::2])
        self.check(rng.standard_normal((4096, 4))[::2, :])
        self.check(np.asfortranarray(rng.standard_normal((64, 64))))
        self.check(np.asfortranarray(rng.standard_normal((1, 4096))))

    def test_zero_and_nonfinite(self):
        self.check(np.zeros((64, 64)))
        x = np.zeros((64, 64)); x[0, 0] = np.inf
        self.check(x)
        x = np.zeros((64, 64)); x[0, 0] = np.nan
        self.check(x)
        x = np.zeros((1, 4096)); x[0, 0] = -0.0
        self.check(x)

    def test_language_level(self):
        env = run_source("x = sin(1:4096); y = fft(x); "
                         "m = max(abs(y));").env
        ref = PREV["fft"](None, [np.sin(np.arange(1, 4097))
                                 .reshape(1, -1)])
        np.testing.assert_array_equal(bits(env["y"]), bits(ref))
        env = run_source("X = ones(64, 64); Y = fft(X); "
                         "s = Y(1, 1);").env
        self.assertEqual(complex(env["s"]), 64 + 0j)


class Delegation(unittest.TestCase):
    def test_extra_arguments_delegate(self):
        rng = np.random.default_rng(11)
        x = rng.standard_normal((64, 64))
        for args in ([x, np.array([[128.0]])],
                     [x, np.array([[128.0]]), np.array([[2.0]])],
                     [x, np.empty((0, 0))]):
            got, ref = FFT(None, args), PREV["fft"](None, args)
            np.testing.assert_array_equal(bits(got), bits(ref))

    def test_other_dtypes_delegate(self):
        rng = np.random.default_rng(13)
        for x in (rng.standard_normal((64, 64)).astype(np.float32),
                  (rng.standard_normal((64, 64)) > 0),
                  rng.standard_normal((64, 64)).astype(">f8")):
            got, ref = FFT(None, [x]), PREV["fft"](None, [x])
            self.assertEqual(got.shape, ref.shape)
            np.testing.assert_allclose(got, ref, rtol=1e-12,
                                       atol=1e-12)

    def test_errors_stay_predecessors(self):
        with self.assertRaises(EvalError):
            FFT(None, [])
        with self.assertRaises(EvalError):
            FFT(None, [np.ones((64, 64))] * 5)


if __name__ == "__main__":
    unittest.main()
