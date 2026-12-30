#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1119 guard: signal filtering/design classes D01-D17
from fuzz1115, closed in ext_compat1119.

Witness: fuzz/fuzz1115.py, same script and seed 11151115 --
4,411 cases, 80,394 elements, 879 mismatches before the
step, 245 with the first ext_compat1119 draft, 241 after
this completion.  The remaining 241 are documented oracle
rejects, not defects (notes/compat/compat1119-fa.md):
D02 86 + D09 13 single-row sos (K >= 2 documented; freqz/
grpdelay/impz/stepz read a 1-by-6 row as a numerator
vector, isstable rejects it), D03 56 resample want values
computed with the trial n/beta against default-form calls,
D05 7 degenerate 1-by-2 h read as two filters, D07 47
tf2sos name-value 'order','up' plus a size-formula slip,
D11 8 dpss default round(2*NW) tapers (not 2*NW-1),
D13 24 sosfilt zi/zf (SciPy form, not MATLAB).  D10 was
the one real remaining class: cfirpm, fircls, fircls1 and
designfilt were missing and are implemented here.  This
guard pins each adjudicated class directly.
"""
import unittest

import numpy as np
from scipy import signal as sg

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def arr(src, var="y"):
    return np.asarray(val(src, var))


def lst(src, var="y"):
    return np.asarray(val(src, var), dtype=float).tolist()


SOS2 = "[1 0.5 0.25 1 -0.5 0.2; 0.5 0 0 1 0.1 0]"
SOS1 = "[1 0 0 1 -0.5 0.2]"


class TestD02SingleRowSos(unittest.TestCase):
    def test_freqz_reads_row_as_numerator(self):
        # documented: K must be >= 2, else numerator vector;
        # the second argument is then the denominator a
        self.assertEqual(
            lst(f"y=size(freqz({SOS1},8));"), [[512, 1]])
        got = arr(f"y=freqz({SOS1},8);").ravel()
        b = np.array([1, 0, 0, 1, -0.5, 0.2])
        _, want = sg.freqz(b, [8.0], worN=512)
        np.testing.assert_allclose(got, want, atol=1e-12)

    def test_impz_stepz_grpdelay_row_is_numerator(self):
        self.assertEqual(
            lst(f"y=size(grpdelay({SOS1},8));"), [[512, 1]])
        # impz(b, a) with a = 8: FIR impulse response / 8
        got = arr(f"y=impz({SOS1},8);").ravel()
        np.testing.assert_allclose(
            got[:6], np.array([1, 0, 0, 1, -0.5, 0.2]) / 8,
            atol=1e-12)

    def test_two_section_sos_is_sos(self):
        got = arr(f"y=freqz({SOS2},16);").ravel()
        sos = np.array([[1, 0.5, 0.25, 1, -0.5, 0.2],
                        [0.5, 0, 0, 1, 0.1, 0]])
        _, want = sg.sosfreqz(sos, worN=16)
        np.testing.assert_allclose(got, want, atol=1e-12)
        got = arr(f"y=impz({SOS2},10);").ravel()
        want = sg.sosfilt(sos, np.eye(1, 10, 0).ravel())
        np.testing.assert_allclose(got, want, atol=1e-12)


class TestD03Resample(unittest.TestCase):
    def test_default_b_and_roundtrip(self):
        b = arr("[y,b]=resample([1 2 3 4 5 6 7 8],3,2); y=b;")
        want = sg.firwin(61, 1 / 3, window=("kaiser", 5.0)) * 3
        np.testing.assert_allclose(b.ravel(), want, atol=1e-12)
        # the returned b, fed back, reproduces y exactly
        diff = arr(
            "x=[1 -2 3 0.5 2 -1 4 3]; [y,b]=resample(x,3,2);"
            " y2=resample(x,3,2,b); y=max(abs(y-y2));")
        self.assertLess(float(diff.ravel()[0]), 1e-12)

    def test_n0_and_tx_forms(self):
        # documented: Y(n) = X(round((n-1)*q/p)+1), 0 past
        # the end; round(0.5) = 1 in MATLAB
        self.assertEqual(
            lst("y=resample([10 20 30],2,1,0);"),
            [[10, 20, 20, 30, 30, 0]])
        got = arr("[y,ty]=resample([0 1 0],[0 1 3]); y=ty;")
        np.testing.assert_allclose(got.ravel(), [0, 1.5, 3],
                                   atol=1e-12)


class TestD05Upfirdn(unittest.TestCase):
    def test_matrix_forms(self):
        got = arr("y=upfirdn([1;2;3],[1 1;2 2],2,1);")
        want = np.stack(
            [sg.upfirdn([1, 2], [1, 2, 3], 2, 1)] * 2, axis=1)
        np.testing.assert_allclose(got, want, atol=1e-12)
        got = arr("y=upfirdn([1 2;3 4],[1 1],1,1);")
        want = np.stack([sg.upfirdn([1, 1], [1, 3], 1, 1),
                         sg.upfirdn([1, 1], [2, 4], 1, 1)],
                        axis=1)
        np.testing.assert_allclose(got, want, atol=1e-12)

    def test_row_h_is_one_filter(self):
        # a 1-by-2 h is a vector (one filter), not two
        # one-tap filters: output is a row vector
        got = arr("y=upfirdn([1 2 3],[0.5 -0.5],3,2);")
        self.assertEqual(got.shape[0], 1)
        np.testing.assert_allclose(
            got.ravel(),
            sg.upfirdn([0.5, -0.5], [1, 2, 3], 3, 2),
            atol=1e-12)


class TestD07Tf2sos(unittest.TestCase):
    def test_order_positional_and_size(self):
        # order 5 -> ceil(5/2) = 3 sections
        self.assertEqual(
            lst("[sos,g]=tf2sos([1],[1 -0.1 -0.2 0.3 -0.1"
                " 0.05],'down'); y=size(sos);"),
            [[3, 6]])
        self.assertEqual(
            lst("[sos,g]=tf2sos([1 0.5],[1 -0.5 0.2],'up',"
                "'inf'); y=size(sos);"),
            [[1, 6]])

    def test_name_value_order_rejected(self):
        with self.assertRaises(Exception):
            mr.run_source(
                "[sos,g]=tf2sos([1],[1 -0.5],'order','up');")


class TestD09Isstable(unittest.TestCase):
    def test_sos_and_ba(self):
        self.assertEqual(lst(f"y=isstable({SOS2});"), [[1]])
        self.assertEqual(
            lst("y=isstable([1 0 0 1 -2 0; 1 0 0 1 0 0]);"),
            [[0]])
        self.assertEqual(lst("y=isstable([1],[1 -2]);"),
                         [[0]])

    def test_single_row_rejected(self):
        # documented sos needs K >= 2 and isstable has no
        # numerator fallback, unlike freqz/impz
        with self.assertRaises(Exception):
            mr.run_source(f"y=isstable({SOS1});")


class TestD10MissingFunctions(unittest.TestCase):
    def test_exist_all_documented_names(self):
        names = ["buttap", "cheb1ap", "cheb2ap", "ellipap",
                 "lp2lp", "lp2hp", "lp2bp", "lp2bs", "prony",
                 "impinvar", "tf2latc", "latc2tf", "schurrc",
                 "durbin", "zerophase", "impzlength", "stmcb",
                 "cfirpm", "fircls", "fircls1", "firgauss",
                 "iircomb", "iirnotch", "iirpeak", "designfilt"]
        for name in names:
            self.assertNotEqual(
                float(arr(f"y=exist('{name}');").ravel()[0]),
                0.0, name)

    def test_fircls1_bounds(self):
        b = arr("y=fircls1(61,0.3,0.02,0.008);").ravel()
        self.assertEqual(len(b), 62)
        np.testing.assert_allclose(b, b[::-1], atol=1e-12)
        w, h = sg.freqz(b, 1, worN=16384)
        f = w / np.pi
        self.assertLess(
            np.max(np.abs(np.abs(h[f < 0.25]) - 1)), 0.02)
        self.assertLess(np.max(np.abs(h[f > 0.35])), 0.01)

    def test_fircls_bounds(self):
        b = arr("y=fircls(50,[0 0.4 0.8 1],[0 1 0],"
                "[0.02 1.02 0.01],[-0.02 0.98 -0.01]);").ravel()
        self.assertEqual(len(b), 51)
        w, h = sg.freqz(b, 1, worN=16384)
        f = w / np.pi
        mag = np.abs(h)
        self.assertLess(mag[f < 0.35].max(), 0.02)
        self.assertLess(
            np.max(np.abs(mag[(f > 0.45) & (f < 0.75)] - 1)),
            0.02)
        self.assertLess(mag[f > 0.85].max(), 0.02)

    def test_cfirpm_equiripple(self):
        b = arr("y=cfirpm(30,[0 0.4 0.6 1],[1 1 0 0]);").ravel()
        self.assertEqual(len(b), 31)
        np.testing.assert_allclose(b, b[::-1], atol=1e-9)
        w, h = sg.freqz(b, 1, worN=16384)
        f = w / np.pi
        # delta comparable to Parks-McClellan (remez 0.00136)
        self.assertLess(
            np.max(np.abs(np.abs(h[f < 0.4]) - 1)), 0.002)
        self.assertLess(np.max(np.abs(h[f > 0.6])), 0.002)
        delta = float(arr(
            "[b,y]=cfirpm(30,[0 0.4 0.6 1],[1 1 0 0]);"
        ).ravel()[0])
        self.assertLess(delta, 0.002)

    def test_cfirpm_multiband_and_hilbert(self):
        b = arr("y=cfirpm(38,[-1 -0.5 -0.4 0.3 0.4 0.8],"
                "{@multiband,[5 1 2 2 2 1]},[1 10 5]);").ravel()
        self.assertEqual(len(b), 39)
        b = arr("y=cfirpm(30,[0.1 0.9],@hilbfilt);").ravel()
        np.testing.assert_allclose(b, -b[::-1], atol=1e-9)
        self.assertAlmostEqual(b[15], 0.0, places=12)

    def test_designfilt_fir(self):
        src = ("d=designfilt('lowpassfir',"
               "'PassbandFrequency',0.25,"
               "'StopbandFrequency',0.35,"
               "'PassbandRipple',0.5,"
               "'StopbandAttenuation',65,"
               "'DesignMethod','kaiserwin'); ")
        self.assertEqual(val(src + "y=class(d);"),
                         "digitalFilter")
        coeff = arr(src + "y=d.Coefficients;")
        self.assertEqual(coeff.shape[0], 2)
        w, h = sg.freqz(coeff[0], 1, worN=16384)
        f = w / np.pi
        self.assertLess(
            np.max(np.abs(20 * np.log10(np.abs(h[f < 0.25])))),
            0.5)
        self.assertLess(
            np.max(20 * np.log10(np.abs(h[f > 0.35]))), -60)
        self.assertEqual(
            lst(src + "y=size(filter(d,ones(1,10)));"),
            [[1, 10]])
        self.assertEqual(
            lst(src + "y=size(freqz(d,64));"), [[64, 1]])

    def test_designfilt_iir_and_cutoff(self):
        src = ("d=designfilt('lowpassiir','FilterOrder',8,"
               "'PassbandFrequency',0.25,"
               "'StopbandFrequency',0.35,"
               "'PassbandRipple',0.2,"
               "'StopbandAttenuation',60,"
               "'DesignMethod','butter'); ")
        self.assertEqual(lst(src + "y=filtord(d);"), [[8]])
        self.assertEqual(lst(src + "y=isstable(d);"), [[1]])
        self.assertEqual(
            lst("d=designfilt('bandpassfir','FilterOrder',20,"
                "'CutoffFrequency1',400,"
                "'CutoffFrequency2',450,'SampleRate',1500);"
                " y=filtord(d);"),
            [[20]])


class TestD11Dpss(unittest.TestCase):
    def test_default_taper_count_round_2nw(self):
        # documented: first round(2*NW) sequences
        self.assertEqual(lst("y=size(dpss(8,2));"), [[8, 4]])
        self.assertEqual(lst("y=size(dpss(64,4));"),
                         [[64, 8]])
        self.assertEqual(lst("y=size(dpss(16,2.5));"),
                         [[16, 5]])
        self.assertEqual(
            lst("[e,y]=dpss(32,3); y=size(y);"), [[6, 1]])


class TestD13FilterZiDim(unittest.TestCase):
    def test_filter_zi_dim2(self):
        x = np.array([[1.0, 2, 3, 4], [0.5, -1, 2, 0]])
        zi = np.array([[0.3], [-0.2]])
        src = ("y=filter([1 1],1,[1 2 3 4;0.5 -1 2 0],"
               "[0.3;-0.2],2);")
        want = np.stack(
            [sg.lfilter([1, 1], [1], x[i], zi=zi[i])[0]
             for i in range(2)])
        np.testing.assert_allclose(arr(src), want, atol=1e-12)

    def test_sosfilt_zi_zf_not_matlab(self):
        # MATLAB sosfilt is y=sosfilt(sos,x[,dim]) only;
        # zi/zf is the SciPy form
        with self.assertRaises(Exception):
            mr.run_source(
                f"[y,zf]=sosfilt({SOS1},[1 2 3],[0.1 0.2]);")
        got = arr(f"y=sosfilt({SOS1},[1 2 3]);")
        want = sg.sosfilt(
            np.array([[1, 0, 0, 1, -0.5, 0.2]]), [1, 2, 3])
        np.testing.assert_allclose(got.ravel(), want,
                                   atol=1e-12)


if __name__ == "__main__":
    unittest.main()
