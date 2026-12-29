#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1032 (speed lane): ifft finish/snap imag-first.

ext/misc/ext_speed1032.py wraps one-argument ifft/ifft2/ifftn in
the narrow form (2-D float64/complex128, 0 < size < 65536) with
the same direct pocketfft c2c inverse as step 1027, but the
finish scans abs(imag) first: imag_max <= 1e-12 decides the
real-output test without the interleaved 2n scan, and only
imag_max > 1e-12 takes the full scan. Pinned here: bit-equal
output against the captured predecessor on every finish branch
(Hermitian at unit, huge and subnormal scales, near-Hermitian
both sides of the 1e-12 threshold, complex output, odd/prime
and boundary sizes, strided and Fortran-ordered inputs,
zero/Inf/NaN/-0.0) and on delegated forms, with errors staying
the predecessor's. Timing lives in
notes/bench/speed1032-fa.md; no wall-clock assertions.
"""
import unittest

import numpy as np

import mr
from mr import EvalError, run_source

PREV = mr._speed1032_originals
NAMES = ("ifft", "ifft2", "ifftn")


def bits(a):
    return np.asarray(a).view(np.float64)


class FastPathBitEqual(unittest.TestCase):
    def check(self, name, x):
        got = mr.BUILTINS[name](None, [x])
        ref = PREV[name](None, [x])
        self.assertEqual(got.shape, ref.shape, name)
        self.assertEqual(got.dtype, ref.dtype, name)
        np.testing.assert_array_equal(bits(got), bits(ref),
                                      err_msg=name)

    def check_all(self, x):
        for name in NAMES:
            self.check(name, x)

    def test_row_column_matrix(self):
        rng = np.random.default_rng(1032)
        self.check_all(np.sin(np.arange(1, 1025)).reshape(1, -1))
        self.check_all(np.cos(2 * np.pi * np.arange(4096) / 4096)
                       .reshape(-1, 1))
        self.check_all(rng.standard_normal((64, 64)))
        self.check_all(rng.standard_normal((1024, 8)))
        self.check_all(rng.standard_normal((8, 1024)))
        self.check_all(rng.standard_normal((255, 255)))
        self.check_all(np.zeros((64, 64)))
        self.check_all(np.array([[2.0]]))
        self.check_all(np.array([[2.0 + 0j]]))
        self.check_all(np.array([[-0.0 + 0j]]))

    def test_hermitian_scales_and_branches(self):
        rng = np.random.default_rng(7)
        spec = np.fft.fft(np.sin(np.arange(1, 1025))).reshape(1, -1)
        # Unit scale: imag residual under 1e-12, scan skipped.
        self.check("ifft", spec)
        # Huge scale: imag_max > 1e-12 yet real branch via comp.
        self.check("ifft", spec * 1e6)
        self.check("ifft", spec * 1e150)
        # Tiny/subnormal scale: snap threshold underflows.
        self.check("ifft", spec * 1e-150)
        self.check("ifft", spec * 1e-300)
        spec2 = np.fft.fft2(rng.standard_normal((64, 64)))
        self.check("ifft2", spec2)
        self.check("ifftn", spec2)
        self.check("ifft2", spec2 * 1e8)
        # Near-Hermitian within the core's 1e-12 tolerance, and
        # just outside it: both sides of the branch.
        near = spec.copy()
        near[0, 3] += 1e-13j
        self.check("ifft", near)
        far = spec.copy()
        far[0, 3] += 1e-6j
        self.check("ifft", far)
        # Perturbation straddling the imag_max <= 1e-12 shortcut.
        for eps in (5e-13, 2e-12, 1e-9):
            pert = spec.copy()
            pert[0, 5] += eps * 1j
            self.check("ifft", pert)
        # Random Hermitian spectra across scales, both branches.
        for scale in (1e-8, 1.0, 1e4, 1e8):
            x = rng.standard_normal((1, 512)) * scale
            self.check("ifft", np.fft.fft(x, axis=1))
            y = rng.standard_normal((32, 32)) * scale
            self.check("ifft2", np.fft.fft2(y))

    def test_complex_output(self):
        rng = np.random.default_rng(3)
        self.check_all(rng.standard_normal((64, 64))
                       + 1j * rng.standard_normal((64, 64)))
        self.check_all(rng.standard_normal((1, 4096))
                       + 1j * rng.standard_normal((1, 4096)))
        # Pure imaginary spectrum: real part at rounding level.
        self.check_all(1j * rng.standard_normal((64, 64)))
        # One huge component: snap zeroes the rest relatively.
        x = rng.standard_normal((64, 64)) \
            + 1j * rng.standard_normal((64, 64))
        x[0, 0] = 1e14 + 1e14j
        self.check_all(x)

    def test_odd_prime_and_boundary_sizes(self):
        rng = np.random.default_rng(11)
        self.check_all(rng.standard_normal((1, 2047)))
        self.check_all(rng.standard_normal((1, 2048)))
        self.check_all(rng.standard_normal((999, 3)))
        self.check_all(rng.standard_normal((3, 999)))
        self.check_all(rng.standard_normal((1, 3000)))
        self.check_all(rng.standard_normal((3000, 1)))
        self.check_all(rng.standard_normal((256, 256)))  # delegate
        self.check_all(rng.standard_normal((1, 65536)))   # delegate

    def test_strided_fortran(self):
        rng = np.random.default_rng(5)
        self.check_all(rng.standard_normal((128, 128))[:, ::2])
        self.check_all(rng.standard_normal((4096, 4))[::2, :])
        self.check_all(np.asfortranarray(
            rng.standard_normal((64, 64))))
        self.check_all(np.asfortranarray(
            rng.standard_normal((1, 4096))))
        self.check_all(np.asfortranarray(
            rng.standard_normal((64, 64))
            + 1j * rng.standard_normal((64, 64))))

    def test_zero_and_nonfinite(self):
        self.check_all(np.zeros((64, 64)))
        self.check_all(np.zeros((64, 64), dtype=complex))
        self.check_all(np.full((1, 64), -0.0))
        self.check_all(np.full((1, 64), -0.0 - 0.0j))
        for val in (np.inf, np.nan, -0.0):
            x = np.zeros((64, 64)); x[0, 0] = val
            self.check_all(x)
            xc = np.zeros((1, 1024), dtype=complex)
            xc[0, 0] = val + 0j
            self.check_all(xc)
            xi = np.zeros((1, 1024), dtype=complex)
            xi[0, 0] = val * 1j
            self.check_all(xi)
        # NaN/Inf in the real part with tiny imag: delegate path.
        spec = np.fft.fft(np.sin(np.arange(1, 1025))).reshape(1, -1)
        for val in (np.inf, np.nan):
            bad = spec.copy()
            bad[0, 0] = val
            self.check("ifft", bad)

    def test_language_level(self):
        env = run_source("x = sin(1:1024); X = fft(x); "
                         "y = ifft(X); m = max(abs(y - x));").env
        self.assertLess(float(np.max(np.abs(env["y"]
                                           - env["x"]))), 1e-12)
        env = run_source("A = ones(64, 64); B = fft2(A); "
                         "C = ifft2(B); s = C(1, 1);").env
        self.assertEqual(float(np.asarray(env["s"]).ravel()[0]), 1.0)
        env = run_source("A = ones(8, 8); B = fftn(A); "
                         "C = ifftn(B); s = C(2, 2);").env
        self.assertEqual(float(np.asarray(env["s"]).ravel()[0]), 1.0)


class Delegation(unittest.TestCase):
    def test_extra_arguments_delegate(self):
        rng = np.random.default_rng(13)
        x = rng.standard_normal((64, 64))
        cases = {"ifft": [x, np.array([[128.0]])],
                 "ifft2": [x, np.array([[128.0]]),
                           np.array([[128.0]]), "symmetric"],
                 "ifftn": [x, np.array([[64.0, 64.0]])]}
        for name, args in cases.items():
            got = mr.BUILTINS[name](None, args)
            ref = PREV[name](None, args)
            self.assertEqual(got.dtype, ref.dtype, name)
            np.testing.assert_array_equal(bits(got), bits(ref),
                                          err_msg=name)

    def test_other_dtypes_delegate(self):
        rng = np.random.default_rng(17)
        for x in (rng.standard_normal((64, 64)).astype(np.float32),
                  (rng.standard_normal((64, 64)) > 0),
                  rng.standard_normal((64, 64)).astype(">f8")):
            for name in NAMES:
                got = mr.BUILTINS[name](None, [x])
                ref = PREV[name](None, [x])
                self.assertEqual(got.shape, ref.shape, name)
                np.testing.assert_allclose(got, ref, rtol=1e-12,
                                           atol=1e-12)

    def test_errors_stay_predecessors(self):
        for name in NAMES:
            with self.assertRaises(EvalError):
                mr.BUILTINS[name](None, [])
            with self.assertRaises(EvalError):
                mr.BUILTINS[name](None, [np.ones((64, 64))] * 5)


if __name__ == "__main__":
    unittest.main()
