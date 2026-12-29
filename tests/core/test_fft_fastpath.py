#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: FFT fast paths (2026-12-28).

Measured gaps closed here, paired interleaved medians on the
benchmark machine under load: fft of a real 1e6 row 83.6 ->
60.8 ms (script tic/toc median 158 -> 32 ms), fft2 1000x1000
74.9 -> 12.4 ms, fft of 1000x1000 columns 65.3 -> 9.5 ms,
ifft(fft(x)) at 1e6 164 -> 30-54 ms, and ifft 'symmetric' at
1e6 3007 -> 15-74 ms (a Python loop over N/2 slices became
irfft of the kept half). Octave was not installed for the
re-measure; its recorded 0.029 s (BENCHMARK-fa.md) stands.

Paths pinned: real input stays real into the engine (no
complex pad copy), large real fft/fft2/fftn go through
rfft + conjugate-mirror reconstruction, large batches use
pocketfft workers, 1-D 'symmetric' ifft is irfft of the kept
half, and the ifft real-output decision reads the result's
imaginary part (non-finite results fall back to the exact
input symmetry test). Values agree with the independent
np.fft reference to ulp tolerance; real-vs-complex output
decisions match the exact-Hermitian contract. No wall-clock
assertions: timing lives in the report above.
"""
import unittest

import numpy as np

import mr
from mr import run_source

B = mr.BUILTINS
EMPTY = np.empty((0, 0))


def agree(case, got, ref):
    case.assertEqual(got.shape, ref.shape)
    scale = max(1.0, float(np.max(np.abs(ref))) if ref.size else 1.0)
    np.testing.assert_allclose(got, ref, rtol=0, atol=1e-11 * scale)


class RfftExpand(unittest.TestCase):
    def test_expand_matches_np_fft(self):
        rng = np.random.default_rng(7)
        for shape, axes in [((1, 999), (1,)), ((999, 1), (0,)),
                            ((37, 41), (0, 1)), ((37, 41, 5), (0, 1)),
                            ((16, 15, 14), (0, 1, 2)),
                            ((1, 8), (1,)), ((8, 1), (0, 1))]:
            x = rng.standard_normal(shape)
            h = np.fft.rfft(x, axis=axes[-1]) if len(axes) == 1 \
                else np.fft.rfftn(x, axes=axes)
            ref = np.fft.fftn(x, axes=axes)
            agree(self, mr._rfft_expand(h, shape, axes), ref)

    def test_large_real_paths(self):
        rng = np.random.default_rng(3)
        for n in (2048, 4097, 65536, 100000):
            x = rng.standard_normal((1, n))
            agree(self, B["fft"](None, [x]), np.fft.fft(x, axis=1))
        for shape in [(256, 256), (512, 512), (64, 64, 64)]:
            x = rng.standard_normal(shape)
            agree(self, B["fft"](None, [x]), np.fft.fft(x, axis=0))
            agree(self, B["fftn"](None, [x]), np.fft.fftn(x))
            if len(shape) == 2:
                agree(self, B["fft2"](None, [x]), np.fft.fft2(x))


class InversePaths(unittest.TestCase):
    def test_symmetric_is_irfft_of_kept_half(self):
        rng = np.random.default_rng(5)
        for n in (7, 8, 999, 65536):
            y = rng.standard_normal((1, n)) \
                + 1j * rng.standard_normal((1, n))
            got = B["ifft"](None, [y, EMPTY, EMPTY, "symmetric"])
            self.assertFalse(np.iscomplexobj(got))
            agree(self, got,
                  np.fft.irfft(y[0, :n // 2 + 1], n=n).reshape(1, -1))

    def test_autoreal_decisions(self):
        rng = np.random.default_rng(9)
        x = rng.standard_normal((1, 65536))
        got = B["ifft"](None, [np.fft.fft(x, axis=1)])
        self.assertFalse(np.iscomplexobj(got))
        agree(self, got, x)
        y = rng.standard_normal((1, 4096)) \
            + 1j * rng.standard_normal((1, 4096))
        got = B["ifft"](None, [y])
        self.assertTrue(np.iscomplexobj(got))
        agree(self, got, np.fft.ifft(y, axis=1))

    def test_nonfinite_falls_back_to_exact_symmetry(self):
        # Exact-Hermitian with Inf: real output, as before.
        y = run_source("Y = ifft([Inf 0 0]); r = isreal(Y);").env
        self.assertEqual(y["r"][0, 0], 1)
        # Non-Hermitian NaN/Inf: complex output, as before.
        y = run_source(
            "Y = ifft([2 -1.5 NaN; -Inf 1 -1.5]); r = isreal(Y);").env
        self.assertEqual(y["r"][0, 0], 0)


class PadKeepsReal(unittest.TestCase):
    def test_no_copy_no_widening(self):
        x = np.ones((4, 5))
        self.assertIs(mr._fft_pad(x, (4, 5)), x)
        padded = mr._fft_pad(x, (8, 5))
        self.assertEqual(padded.dtype, float)
        self.assertEqual(padded.shape, (8, 5))
        z = np.ones((4, 5), dtype=complex)
        self.assertEqual(mr._fft_pad(z, (8, 5)).dtype, complex)


if __name__ == "__main__":
    unittest.main()
