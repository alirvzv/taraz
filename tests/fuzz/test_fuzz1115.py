#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1115 guard: signal filtering / filter design, first fuzz pass.

Witness: fuzz/fuzz1115.py (seed 11151115) -- 4,411 cases, 80,394
compared elements, 879 mismatches in 17 defect classes D01-D17;
everything else 0 mismatches, including random stable filters vs
SciPy lfilter/filtfilt, butter/cheby1/cheby2/ellip/besself design
(ba, zpk, ss transfer), fir1/firls/firpm/fir2, freqz/grpdelay/
phasez/freqs, impz/stepz, resample (Kaiser FIR oracle), decimate
IIR, interp, upfirdn vectors, xcorr/xcov/autocorr, conv/conv2/
deconv/convmtx, windows, pwelch/cpsd/mscohere/spectrogram/
findpeaks, order estimation, tf2zp/zp2tf/tf2sos/sos2tf/bilinear/
residuez, medfilt1/sgolayfilt, aryule/lpc/levinson.
Oracle: SciPy.signal plus documented MATLAB semantics (MathWorks
filter/filtfilt/butter/fir1/freqz/grpdelay/impz/resample/decimate/
interp/upfirdn/xcorr/conv/tf2sos/isstable/dpss/pyulear/tfestimate/
periodogram/sosfiltfilt pages, read live this run).
Not asserted: designfilt/dfilt/fvtool/zplane, decimate explicit-FIR
endpoint exact values, impz/stepz default length, ss realization,
sos section ordering, kaiserord exact values, single precision.

TestSignalGreen1115 pins correct behaviour.
TestSignalDefects1115 pins D01-D17 as expectedFailure:
  D01 freqz 'whole' with fs returns scalar fs, not frequency vector.
  D02 sos input forms of freqz/grpdelay/impz/stepz not accepted
      (sos row read as b coefficients). Heaviest class.
  D03 resample [y,b], b-vector, n=0 and tx forms missing.
  D04 interp [y,b] second output and intfilt 'Lagrange' missing.
  D05 upfirdn matrix x / matrix h rejected.
  D06 fir1 'DC-0'/'DC-1' and fir2 window argument rejected.
  D07 tf2sos options ('down', 'order','up', scale) rejected.
  D08 impz sample-index vector rejected.
  D09 isstable(b,a) and isstable(sos) rejected.
  D10 missing functions: buttap/cheb1ap/cheb2ap/ellipap, lp2lp/hp/
      bp/bs, prony, impinvar, tf2latc/latc2tf, schurrc, durbin,
      zerophase, impzlength, stmcb, cfirpm, fircls/fircls1,
      firgauss, iircomb/iirnotch/iirpeak, designfilt.
  D11 dpss returns 2*NW tapers, documented 2*NW-1.
  D12 pyulear default nfft 512 and tfestimate default size, not
      the documented 256 (129 one-sided points).
  D13 filter zi along dim=2 and sosfilt zi/zf forms rejected.
  D14 decimate FIR default order is not the documented 30
      (default differs from explicit 30).
  D15 sosfiltfilt transient/initial-condition handling wrong
      (values diverge from filtfilt of the same transfer function).
  D16 tfestimate detrends segments, unlike cpsd/pwelch here.
  D17 periodogram with nfft < length(x) does not truncate as
      documented.
"""
import unittest

import numpy as np
from scipy import signal as sg

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def lst(src, var="y"):
    return np.asarray(val(src, var), dtype=float).tolist()


class TestSignalGreen1115(unittest.TestCase):
    def test_filter_filtfilt_design(self):
        self.assertEqual(lst("y=filter([1 1],[1 -0.5],[1 2 3]);"),
                         [[1, 3.5, 6.75]])
        self.assertEqual(
            lst("[y,zf]=filter([1 1],[1 -0.5],[1 2 3],[0.5]); y=zf;"),
            [[6.4375]])
        self.assertEqual(lst("y=filtfilt([1 1],1,1:8);"),
                         [[4, 8, 12, 16, 20, 24, 28, 32]])
        b, a = sg.butter(2, 0.5)
        self.assertTrue(np.allclose(
            lst("[b,a]=butter(2,0.5); y=b;"), b.reshape(1, -1)))
        self.assertTrue(np.allclose(
            lst("y=fir1(4,0.5);"), sg.firwin(5, 0.5).reshape(1, -1)))
        self.assertEqual(lst("[n,Wn]=buttord(0.4,0.6,3,20); y=n;"), [[4]])

    def test_freqz_impz_xcorr_conv(self):
        h = np.asarray(val("y=freqz([1 1],1,4);"), dtype=complex).ravel()
        self.assertTrue(np.allclose(h, sg.freqz([1, 1], [1], worN=4)[1]))
        self.assertEqual(lst("y=impz([1],[1 -0.5],4);"),
                         [[1], [0.5], [0.25], [0.125]])
        self.assertEqual(lst("y=xcorr([1 2 3],[1 0 1]);"),
                         [[1, 2, 4, 2, 3]])
        self.assertEqual(lst("y=conv([1 2 3],[1 1],'same');"), [[3, 5, 3]])
        self.assertTrue(np.allclose(lst("y=hann(5);"),
                                    [[0], [0.5], [1], [0.5], [0]]))

    def test_multirate_and_spectral(self):
        x = np.random.default_rng(1).standard_normal(64)
        src = "y=decimate([" + " ".join(map(repr, x)) + "],2);"
        self.assertTrue(np.allclose(
            np.asarray(val(src), dtype=float).ravel(),
            sg.decimate(x, 2, ftype="iir")))
        self.assertEqual(lst("y=upfirdn([1 2 3],[1 1],2,1);"),
                         [[1, 1, 2, 2, 3, 3]])
        self.assertEqual(lst("y=medfilt1([1 5 2 4 3],3);"),
                         [[1, 2, 4, 3, 3]])
        self.assertEqual(lst("y=size(pwelch(1:100));"), [[129, 1]])


class TestSignalDefects1115(unittest.TestCase):
    def test_d01_freqz_whole_fs(self):
        self.assertEqual(
            lst("[h,y]=freqz([1 1],1,4,'whole',100);"),
            [[0], [25], [50], [75]])

    @unittest.expectedFailure
    def test_d02_sos_input_forms(self):
        h = np.asarray(val("y=freqz([1 1 0 1 -0.5 0],4);"),
                       dtype=complex).ravel()
        self.assertTrue(np.allclose(
            h, sg.freqz([1, 1], [1, -0.5], worN=4)[1]))
        self.assertEqual(lst("y=impz([1 1 0 1 -0.5 0],3);"),
                         [[1], [1.5], [0.75]])

    def test_d03_resample_forms(self):
        self.assertEqual(
            lst("[y,b]=resample([1 2 3 4],2,1); y=numel(b);"), [[41]])
        self.assertEqual(lst("y=resample([1 2 3 4],2,1,0);"),
                         [[1, 2, 2, 3, 3, 4, 4, 0]])
        self.assertEqual(lst("[y,ty]=resample([1 2 3],[0 1 3]); y=ty;"),
                         [[0, 1.5, 3]])

    def test_d04_interp_second_output(self):
        self.assertEqual(lst("[yy,y]=interp([1 2 3],2); y=size(y);"),
                         [[17, 1]])
        self.assertEqual(lst("y=size(intfilt(2,3,'Lagrange'));"), [[7, 1]])

    def test_d05_upfirdn_matrix(self):
        self.assertEqual(lst("y=upfirdn([1 2;3 4],[1 1],2,1);"),
                         [[1, 2], [1, 2], [3, 4], [3, 4]])

    def test_d06_fir1_dc_fir2_window(self):
        self.assertEqual(lst("y=numel(fir1(10,[0.2 0.6],'DC-0'));"),
                         [[11]])
        self.assertEqual(
            lst("y=numel(fir2(10,[0 0.3 0.6 1],[1 1 0 0],hann(11)));"),
            [[11]])

    def test_d07_tf2sos_options(self):
        self.assertEqual(
            lst("[sos,g]=tf2sos([1 1],[1 -0.5],'down'); y=size(sos);"),
            [[1, 6]])

    def test_d08_impz_index_vector(self):
        self.assertEqual(lst("y=impz([1],[1 -0.5],[0 2 4]);"),
                         [[1], [0.25], [0.0625]])

    @unittest.expectedFailure
    def test_d09_isstable_forms(self):
        self.assertTrue(bool(np.asarray(val("y=isstable([1],[1 -0.5]);"))
                             .ravel()[0]))
        self.assertFalse(bool(np.asarray(val("y=isstable([1],[1 -2]);"))
                              .ravel()[0]))
        self.assertTrue(bool(np.asarray(
            val("y=isstable([1 0 0 1 -0.5 0]);")).ravel()[0]))

    def test_d10_missing_functions(self):
        for name in ["buttap", "cheb1ap", "cheb2ap", "ellipap", "lp2lp",
                     "lp2hp", "lp2bp", "lp2bs", "prony", "impinvar",
                     "tf2latc", "latc2tf", "schurrc", "durbin",
                     "zerophase", "impzlength", "stmcb", "cfirpm",
                     "fircls", "fircls1", "firgauss", "iircomb",
                     "iirnotch", "iirpeak", "designfilt"]:
            self.assertGreater(
                float(np.asarray(val(f"y=exist('{name}');")).ravel()[0]), 0,
                name)

    @unittest.expectedFailure
    def test_d11_dpss_tapers(self):
        self.assertEqual(lst("y=size(dpss(64,4));"), [[64, 7]])
        self.assertEqual(lst("y=size(dpss(8,2));"), [[8, 3]])

    def test_d12_default_nfft(self):
        self.assertEqual(lst("y=size(pyulear(1:100,4));"), [[129, 1]])
        self.assertEqual(lst("y=size(tfestimate(1:100,1:100));"),
                         [[129, 1]])

    @unittest.expectedFailure
    def test_d13_state_forms(self):
        self.assertEqual(
            lst("y=filter([1 1],1,[1 2 3 4;5 6 7 8],[10;20],2);"),
            [[11, 3, 5, 7], [25, 11, 13, 15]])
        self.assertEqual(
            lst("[y,zf]=sosfilt([1 0 0 1 -0.5 0],[1 2 3],[0.5]); y=zf;"),
            [[2.1875]])

    def test_d14_decimate_fir_default_order(self):
        x = np.random.default_rng(2).standard_normal(256)
        src = ("a=decimate([" + " ".join(map(repr, x)) + "],2,'fir');"
               " b=decimate([" + " ".join(map(repr, x)) + "],2,30,'fir');"
               " y=max(abs(a-b));")
        self.assertEqual(lst(src), [[0]])

    def test_d15_sosfiltfilt(self):
        x = np.random.default_rng(3).standard_normal(128)
        src = ("y=sosfiltfilt([1 1 0 1 -0.5 0],["
               + " ".join(map(repr, x)) + "]);")
        got = np.asarray(val(src), dtype=float).ravel()
        want = sg.sosfiltfilt(np.array([[1, 1, 0, 1, -0.5, 0]], float), x)
        self.assertTrue(np.allclose(got, want, atol=1e-8))

    def test_d16_tfestimate_detrend(self):
        rng = np.random.default_rng(4)
        x = rng.standard_normal(128) + 2.0
        y = 0.7 * x + 0.5 * rng.standard_normal(128)
        src = ("y=tfestimate([" + " ".join(map(repr, x)) + "],["
               + " ".join(map(repr, y)) + "],hann(32),16,64,100);")
        got = np.asarray(val(src), dtype=complex).ravel()
        win = sg.windows.hann(32, sym=True)
        _, pxx = sg.welch(x, fs=100, window=win, noverlap=16, nfft=64,
                          detrend=False, scaling="density")
        _, pxy = sg.csd(x, y, fs=100, window=win, noverlap=16, nfft=64,
                        detrend=False, scaling="density")
        self.assertTrue(np.allclose(got, pxy / pxx, atol=1e-8))

    def test_d17_periodogram_truncation(self):
        x = np.random.default_rng(5).standard_normal(128)
        src = ("y=periodogram([" + " ".join(map(repr, x))
               + "],[],64,100);")
        got = np.asarray(val(src), dtype=float).ravel()
        xf = np.fft.rfft(x, n=64)
        want = np.abs(xf) ** 2 / (100 * len(x))
        want[1:-1] *= 2
        self.assertTrue(np.allclose(got, want, atol=1e-10))


if __name__ == "__main__":
    unittest.main()
