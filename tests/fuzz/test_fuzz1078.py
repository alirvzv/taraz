#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1078 guard: Fourier transforms + convolution.

Witness: fuzz/fuzz1078.py (seed 10781078) -- 3,564 runs, 70,578
element cases, 14 mismatches, all in the single defect class D1
below; the rest of the family (fft/ifft vectors row/column real/
complex with n pad/truncate, fft/ifft along dims, ifft 'symmetric'
and 'nonsymmetric', fft2/ifft2/fftn/ifftn plain and size
pad/truncate, fftshift/ifftshift whole and per-dim, nextpow2
scalars/matrix/specials, dct/idct vectors with n, dct matrix
columnwise, dct2/idct2, conv full/same/valid, conv2
full/same/valid, deconv quotient and right-aligned remainder,
empty shapes, 7 documented errors) had 0 mismatches.
Oracle: documented MATLAB semantics computed independently with
NumPy/SciPy, plus Octave 8.4.0 on this machine for class/empty/
error and conv-'same' centring semantics where MATLAB and Octave
agree; ifft 'symmetric' and dct single rest on MATLAB
documentation (Octave core lacks both).  See fuzz/fuzz1078.py
header for the full contract list.

TestFourierGreen pins correct behaviour.
TestFourierDefects1078 pinned D1 as expectedFailure
until step 1082 closed it in mr.py; the pins are now
ordinary passing tests:
  D1 single class dropped (14/16 fuzz class cases):
     class(fft(single([1 2 3]))) is 'double', MATLAB/Octave
     'single'; same for ifft, fft2, ifft2, fftn, ifftn, conv
     (either argument single), conv2, nextpow2, dct, idct, dct2,
     idct2.  fftshift/ifftshift already preserve single.
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


def arr(src):
    return np.asarray(val(src), dtype=complex)


class TestFourierGreen(unittest.TestCase):
    def test_fft_ifft_values(self):
        np.testing.assert_allclose(
            arr("y=fft([1 2 3 4]);"),
            [[10, -2 + 2j, -2, -2 - 2j]], atol=1e-12)
        np.testing.assert_allclose(
            arr("y=fft([1 2 3],5);"), np.fft.fft([1, 2, 3], 5).reshape(1, -1),
            atol=1e-12)
        np.testing.assert_allclose(
            arr("y=fft([1 2;3 4],[],2);"), [[3, -1], [7, -1]], atol=1e-12)
        np.testing.assert_allclose(
            arr("y=ifft([4 0 0 0],'symmetric');"), [[1, 1, 1, 1]],
            atol=1e-12)
        # scalar with n is a column (Octave fft(5,4) is 4x1)
        self.assertEqual(arr("y=fft(5,4);").shape, (4, 1))

    def test_fft2_fftn_shift(self):
        np.testing.assert_allclose(
            arr("y=fft2([1 2;3 4]);"), [[10, -2], [-4, 0]], atol=1e-12)
        np.testing.assert_allclose(
            arr("y=ifftn(fftn([1 2;3 4]));"), [[1, 2], [3, 4]], atol=1e-12)
        np.testing.assert_allclose(
            arr("y=fftshift([1 2 3 4 5]);"), [[4, 5, 1, 2, 3]], atol=0)
        np.testing.assert_allclose(
            arr("y=ifftshift([1 2 3 4 5]);"), [[3, 4, 5, 1, 2]], atol=0)
        self.assertEqual(val("y=class(fftshift(single([1 2 3])));"),
                         "single")
        self.assertEqual(val("y=class(ifftshift(single([1 2 3])));"),
                         "single")

    def test_nextpow2_dct(self):
        np.testing.assert_allclose(
            arr("y=[nextpow2(0) nextpow2(-3) nextpow2(0.5) nextpow2(100)];"),
            [[0, 2, -1, 7]], atol=0)
        np.testing.assert_allclose(
            arr("y=idct(dct([1 2 3 4]));"), [[1, 2, 3, 4]], atol=1e-12)
        np.testing.assert_allclose(
            arr("y=dct2([1 2;3 4]);"), [[5, -1], [-2, 0]], atol=1e-12)

    def test_conv_deconv(self):
        # MATLAB/Octave 'same' centring (not NumPy's)
        np.testing.assert_allclose(
            arr("y=conv([1 2 3 4],[1 1],'same');"), [[3, 5, 7, 4]], atol=0)
        np.testing.assert_allclose(
            arr("y=conv2([1 2 3;4 5 6],[1 1;1 1],'same');"),
            [[12, 16, 9], [9, 11, 6]], atol=0)
        np.testing.assert_allclose(
            arr("y=conv([1 2 3],[1 1],'valid');"), [[3, 5]], atol=0)
        # remainder same length as b, right-aligned
        np.testing.assert_allclose(
            arr("[q,r]=deconv([1 0 0 0],[1 1]); y=r;"),
            [[0, 0, 0, -1]], atol=1e-12)

    def test_empty_and_errors(self):
        np.testing.assert_allclose(
            arr("y=size(fft(zeros(0,3)));"), [[0, 3]], atol=0)
        np.testing.assert_allclose(
            arr("y=size(fft([1 2 3],0));"), [[1, 0]], atol=0)
        for src in ("y=fft([1 2 3],-1);", "y=fft([1 2 3],2.5);",
                    "y=fft([1 2 3],[],0);", "y=fft('abc');",
                    "y=conv([1 2],[3 4],'bogus');"):
            with self.assertRaises(mr.EvalError, msg=src):
                mr.run_source(src)


class TestFourierDefects1078(unittest.TestCase):
    def test_d1_single_fft_family(self):
        for expr in ("fft(single([1 2 3]))", "ifft(single([1 2 3]))",
                     "fft2(single([1 2;3 4]))",
                     "ifft2(single([1 2;3 4]))",
                     "fftn(single([1 2;3 4]))",
                     "ifftn(single([1 2;3 4]))"):
            self.assertEqual(val(f"y=class({expr});"), "single", expr)

    def test_d1_single_conv_nextpow2(self):
        for expr in ("conv(single([1 2]),[3 4])",
                     "conv([1 2],single([3 4]))",
                     "conv2(single([1 2]),[3 4])",
                     "nextpow2(single(100))"):
            self.assertEqual(val(f"y=class({expr});"), "single", expr)

    def test_d1_single_dct_family(self):
        for expr in ("dct(single([1 2 3]))", "idct(single([1 2 3]))",
                     "dct2(single([1 2;3 4]))",
                     "idct2(single([1 2;3 4]))"):
            self.assertEqual(val(f"y=class({expr});"), "single", expr)


if __name__ == "__main__":
    unittest.main()
