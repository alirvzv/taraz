#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1082 (Lane 1, compat): single-class preservation in the
Fourier/convolution family -- fuzz1078 defect D1 (14/16 class
cases dropped single to double).  Oracle: documented MATLAB
semantics (single support for the fft family and conv; dct/idct/
dct2/idct2 single in, single out per Signal Processing Toolbox
documentation), with Octave 8.4.0 on this machine agreeing on
every case it can run (2026-12-29): fft/ifft/fft2/ifft2/fftn/
ifftn/conv either operand/conv2/nextpow2, conv2's three-argument
form, fft(double, single(n)) staying double, and the empty
single fft.  Octave core has no dct, so the dct family rests on
MATLAB documentation alone.

Witness: fuzz/fuzz1078.py, seed 10781078, same script before
and after the mr.py fix -- 3,564 runs, 70,578 cases, mismatches
14 -> 0.  Values are checked alongside class so narrowing
cannot silently corrupt a result.
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


def cls(expr):
    return val(f"y=class({expr});")


class TestSingleFourier1082(unittest.TestCase):
    def test_fft_family_single(self):
        for expr in ("fft(single([1 2 3]))", "ifft(single([1 2 3]))",
                     "fft2(single([1 2;3 4]))",
                     "ifft2(single([1 2;3 4]))",
                     "fftn(single([1 2;3 4]))",
                     "ifftn(single([1 2;3 4]))",
                     "fft(single([1+2i 3]))",
                     "fft(single([1 2 3]),5)",
                     "fft2(single([1 2;3 4]),4,4)",
                     "fft(single(zeros(0,3)))"):
            self.assertEqual(cls(expr), "single", expr)

    def test_conv_nextpow2_single(self):
        for expr in ("conv(single([1 2]),[3 4])",
                     "conv([1 2],single([3 4]))",
                     "conv(single([1+2i]),[3])",
                     "conv2(single([1 2]),[3 4])",
                     "conv2([1 2],single([3 4]))",
                     "conv2([1;1],[1 1],single([1 2;3 4]))",
                     "conv2(single([1;1]),[1 1],[1 2;3 4])",
                     "nextpow2(single(100))",
                     "nextpow2(single([1 100]))"):
            self.assertEqual(cls(expr), "single", expr)

    def test_dct_family_single(self):
        for expr in ("dct(single([1 2 3]))",
                     "idct(single([1 2 3]))",
                     "dct2(single([1 2;3 4]))",
                     "idct2(single([1 2;3 4]))"):
            self.assertEqual(cls(expr), "single", expr)

    def test_double_regression(self):
        for expr in ("fft([1 2 3])", "ifft([1 2 3])",
                     "fft2([1 2;3 4])", "fftn([1 2;3 4])",
                     "conv([1 2],[3 4])", "conv2([1 2],[3 4])",
                     "nextpow2(100)", "dct([1 2 3])",
                     "idct([1 2 3])", "dct2([1 2;3 4])",
                     "idct2([1 2;3 4])",
                     # a single length argument does not dominate
                     "fft([1 2 3],single(4))"):
            self.assertEqual(cls(expr), "double", expr)

    def test_values_survive_narrowing(self):
        np.testing.assert_allclose(
            np.asarray(val("y=fft(single([1 2 3 4]));"), dtype=complex),
            [[10, -2 + 2j, -2, -2 - 2j]], atol=1e-6)
        np.testing.assert_allclose(
            np.asarray(val("y=conv(single([1 2]),[3 4]);"), dtype=float),
            [[3, 10, 8]], atol=0)
        np.testing.assert_allclose(
            np.asarray(val("y=nextpow2(single(100));"), dtype=float),
            [[7]], atol=0)
        np.testing.assert_allclose(
            np.asarray(val("y=idct(dct(single([1 2 3 4])));"),
                       dtype=float),
            [[1, 2, 3, 4]], atol=1e-6)
        self.assertEqual(
            val("y=class(idct(dct(single([1 2 3 4]))));"), "single")


if __name__ == "__main__":
    unittest.main()
