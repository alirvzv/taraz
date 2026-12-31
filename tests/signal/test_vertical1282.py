#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1282 guard: signal filter design vertical pass (Lane 2).

Witness: fuzz/vertical1282.py (seed 12821282) -- 354 cases
(340 exact-oracle + 14 invariant), 353 green, 1 mismatch.
Oracle: scipy.signal where MATLAB semantics coincide (IIR/FIR
design, windows, freqz/freqs/grpdelay, bilinear/lp2xx, sos<->tf,
filter/filtfilt/medfilt1/sgolayfilt, hilbert/findpeaks,
periodogram/pwelch/cpsd/mscohere/tfestimate/spectrogram with
matched window/nfft/noverlap, no detrend, PSD per rad/sample
without Fs), closed form (windowed-sinc fir1 bandpass/stop,
Yule-Walker lpc/levinson, goertzel bin), documented MATLAB
conventions (analog b zero-padded to len(a), besself delay
normalisation, fir1 odd-order highpass/stop order increment,
sos2tf length 2*sections+1, window column shape, periodic form
only for hann/hamming/blackman).
Green sections: S01 IIR design 105/105, S02 order estimation
16/16, S03 FIR 33/33, S04 windows 110/110, S05 response 11/11,
S07 filtering 16/16, S08 spectral 7/7, S09 LPC 8/8, S10 edges
11/11, S11 defaults/forms 15/15.
Defects found this pass:
  D01 sos2zp/zp2tf odd-order roundtrip: sos2zp returned the
      padding zero root of the first-order section (4 zeros /
      4 poles for a 3rd-order filter) and zp2tf left-padded the
      denominator (b length 4, a length 6 with leading zero,
      wrong transfer function).  Closed during this same run by
      the concurrent core lane editing mr.py; the test below is
      a plain green regression test, re-measured 353/354.
  D02 polystab undefined (documented Signal Processing Toolbox
      function; roots outside the unit circle reflect to 1/conj).
      Closed in step 1283 (compat lane, mr.py registry); the test
      below is now a plain green regression test.
Oracle-uncertain, not defects, not pinned: envelope default
analytic form vs exact |hilbert| (up to 22% on white noise;
MATLAB uses a finite Hilbert FIR), fir2 vs scipy firwin2
(~10% on small taps; MATLAB dense-grid interpolation variant),
grpdelay endpoint at Nyquist (8e-4 vs scipy).
"""
import unittest

import numpy as np

import mr


def num(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=complex)


class TestSignalGreen1282(unittest.TestCase):
    def test_iir_design(self):
        np.testing.assert_allclose(
            num("[b,a]=butter(2,0.5); y=[b a];"),
            [[0.2928932188134525, 0.585786437626905, 0.2928932188134525,
              1, 0, 0.17157287525381]], atol=1e-12)
        # analog: b zero-padded to len(a)
        np.testing.assert_allclose(
            num("[b,a]=butter(2,2,'s'); y=[b a];"),
            [[0, 0, 4, 1, 2.8284271247461903, 4]], atol=1e-12)
        # besself delay normalisation
        np.testing.assert_allclose(
            num("[b,a]=besself(2,2); y=[b a];"),
            [[0, 0, 12, 1, 6, 12]], atol=1e-12)
        np.testing.assert_allclose(
            num("[n,Wn]=buttord(0.4,0.6,3,40); y=[n Wn];"),
            [[8, 0.40008986]], atol=1e-6)

    def test_fir_and_windows(self):
        y = num("y=fir1(4,0.5);")
        self.assertEqual(y.shape, (1, 5))
        self.assertAlmostEqual(float(np.sum(y).real), 1.0, places=12)
        # odd-order highpass: order incremented, 7 taps
        self.assertEqual(num("y=fir1(5,0.5,'high');").size, 7)
        w = num("y=hann(5);")
        self.assertEqual(w.shape, (5, 1))
        np.testing.assert_allclose(w.ravel().real, [0, 0.5, 1, 0.5, 0],
                                   atol=1e-12)
        np.testing.assert_allclose(
            num("y=kaiser(5,2.5);").ravel().real,
            [0.30396623, 0.77916697, 1, 0.77916697, 0.30396623], atol=1e-7)

    def test_response_and_spectral(self):
        np.testing.assert_allclose(
            num("[h,w]=freqz([1 0.5],1,4); y=h.';"),
            [[1.5, 1.35355339 - 0.35355339j, 1 - 0.5j,
              0.64644661 - 0.35355339j]], atol=1e-7)
        np.testing.assert_allclose(
            num("y=grpdelay([1 1],1,4).';"), [[0.5, 0.5, 0.5, 0.5]],
            atol=1e-12)
        # periodogram default nfft 256 -> 129 points
        self.assertEqual(num("y=periodogram([1 2 3 4]);").size, 129)

    def test_sos2tf_odd_order_length(self):
        # MATLAB sos2tf length is 2*sections+1, trailing zeros kept
        y = num("[z,p,k]=butter(3,0.5); [sos,g]=zp2sos(z,p,k); "
                "[b,a]=sos2tf(sos,g); y=[b a];")
        self.assertEqual(y.size, 10)
        np.testing.assert_allclose(
            y.ravel().real,
            [1 / 6, 0.5, 0.5, 1 / 6, 0, 1, 0, 1 / 3, 0, 0], atol=1e-12)


class TestSignalDefects1282(unittest.TestCase):
    def test_d01_sos2zp_zp2tf_odd_roundtrip(self):
        y = num("[z,p,k]=butter(3,0.5); [sos,g]=zp2sos(z,p,k); "
                "[z2,p2,k2]=sos2zp(sos,g); [b,a]=zp2tf(z2,p2,k2); "
                "y=[numel(b) numel(a) b a];")
        # transfer function must round-trip with b,a each length 5
        # (trailing zeros allowed); today b has length 4 and a
        # length 6 with a leading zero
        np.testing.assert_allclose(
            y.ravel().real,
            [5, 5, 1 / 6, 0.5, 0.5, 1 / 6, 0, 1, 0, 1 / 3, 0, 0], atol=1e-9)

    def test_d02_polystab(self):
        np.testing.assert_allclose(
            num("y=polystab([1 -2.5 1]);"), [[1, -1, 0.25]], atol=1e-12)


if __name__ == "__main__":
    unittest.main()
