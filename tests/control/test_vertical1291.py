#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1291 guard: control vertical defects D03-D08 of
vertical1284 (448 cases, mismatches 19 -> 12 after D01/D02).

D03 is not a defect: MathWorks documents bandwidth's default
as a literal -3 dB drop, "gain drops below 70.79% (-3 dB) of
its DC value", so 1/(s+1) gives sqrt(10^0.3-1)=0.997628...,
not the half-power point 1 the 1284 oracle used.  Pinned here
as documented behaviour; the 3 fuzz cases stay mismatched
against that oracle by design.

Closed here, each against a closed-form oracle:
  D04 series/parallel/feedback with a numeric gain inherit
      the dynamic system's Ts (discrete stays discrete).
  D05 rlocus r is poles x gains (column j = roots for k(j)),
      k a column (documented; step-1291 transpose corrected 1296).
  D06 c2d 'matched' with infinite/zero DC gain matches the
      Laurent coefficient lim s^q H(s) at the origin:
      1/s -> (Ts/2)(z+1)/(z-1), 1/s^2 -> (Ts/2)^2 (z+1)^2/(z-1)^2,
      s/(s+1) -> ((1-e^-Ts)/Ts)(z-1)/(z-e^-Ts).
  D07 tfdata trims leading near-zero coefficients (the ~1e-14
      a d2c 'zoh' round trip leaves in the numerator).
  D08 allmargin no-crossover frequencies are NaN, the margin
      Wcg/Wcp convention, not Inf.
Octave is not installed in this environment, so no Octave
differential was run; oracles are the closed forms above and
the documented MathWorks contracts.
"""
import math
import unittest

import numpy as np

import mr


def num(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=complex)


class TestD03DocumentedBandwidth(unittest.TestCase):
    def test_literal_minus_3db(self):
        for src, want in (
                ("y=bandwidth(tf(1,[1 1]));",
                 math.sqrt(10 ** 0.3 - 1)),
                ("y=bandwidth(tf(1,[1 1]),-6);",
                 math.sqrt(10 ** 0.6 - 1)),
                # half power is -3.0103 dB, reachable explicitly
                ("y=bandwidth(tf(1,[1 1]),-3.0102999566398121);",
                 1.0)):
            np.testing.assert_allclose(num(src), [[want]],
                                       atol=1e-9)


class TestD04DiscreteScalarGain(unittest.TestCase):
    def test_feedback_series_parallel(self):
        np.testing.assert_allclose(
            num("sys=feedback(tf(1,[1 -0.9],0.1),1);"
                "[n,d]=tfdata(sys,'v'); y=[n d sys.Ts];"),
            [[1, 1, 0.1, 0.1]], atol=1e-12)
        np.testing.assert_allclose(
            num("sys=series(tf(1,[1 -0.9],0.1),2);"
                "[n,d]=tfdata(sys,'v'); y=[n d sys.Ts];"),
            [[2, 1, -0.9, 0.1]], atol=1e-12)
        np.testing.assert_allclose(
            num("sys=parallel(tf(1,[1 -0.9],0.1),1);"
                "[n,d]=tfdata(sys,'v'); y=[n d sys.Ts];"),
            [[1, 0.1, 1, -0.9, 0.1]], atol=1e-12)

    def test_gain_first_and_continuous(self):
        # 1/(1+G), G=1/(z-0.9) -> (z-0.9)/(z+0.1)
        np.testing.assert_allclose(
            num("sys=feedback(1,tf(1,[1 -0.9],0.1));"
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[1, -0.9, 1, 0.1]], atol=1e-12)
        np.testing.assert_allclose(
            num("sys=feedback(tf(1,[1 1]),1);"
                "[n,d]=tfdata(sys,'v'); y=[n d sys.Ts];"),
            [[1, 1, 2, 0]], atol=1e-12)
        np.testing.assert_allclose(
            num("sys=series(3,tf(1,[1 1]));"
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[3, 1, 1]], atol=1e-12)


class TestD05RlocusOrientation(unittest.TestCase):
    def test_shape_and_rows(self):
        np.testing.assert_allclose(
            num("[r,k]=rlocus(tf(1,[1 3 2]),[0 1 10 100]);"
                "y=[size(r) size(k)];"),
            [[2, 4, 4, 1]], atol=0)
        # column per gain: k=0 poles {-1,-2}, k=1 poles of
        # s^2+3s+3, sorted by real then imag in the source
        y = num("[r,k]=rlocus(tf(1,[1 3 2]),[0 1]);"
                "y=[sortrows([real(r(:,1)) imag(r(:,1))]).'(:).'"
                " sortrows([real(r(:,2)) imag(r(:,2))]).'(:).'"
                " k(:).'];")
        np.testing.assert_allclose(
            y, [[-2, 0, -1, 0, -1.5, -math.sqrt(3) / 2,
                 -1.5, math.sqrt(3) / 2, 0, 1]], atol=1e-12)


class TestD06MatchedInfiniteDc(unittest.TestCase):
    def test_integrators(self):
        np.testing.assert_allclose(
            num("sys=c2d(tf(1,[1 0]),0.1,'matched');"
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[0.05, 0.05, 1, -1]], atol=1e-12)
        np.testing.assert_allclose(
            num("sys=c2d(tf(1,[1 0 0]),0.1,'matched');"
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[0.0025, 0.005, 0.0025, 1, -2, 1]], atol=1e-12)

    def test_zero_dc_and_finite_dc_unchanged(self):
        e = math.exp(-0.1)
        k = (1 - e) / 0.1
        np.testing.assert_allclose(
            num("sys=c2d(tf([1 0],[1 1]),0.1,'matched');"
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[k, -k, 1, -e]], atol=1e-12)
        # finite DC: DC matching as before, (1-e^-Ts)/2 * (z+1)
        np.testing.assert_allclose(
            num("sys=c2d(tf(1,[1 1]),0.1,'matched');"
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[(1 - e) / 2, (1 - e) / 2, 1, -e]], atol=1e-12)


class TestD07TfdataTrim(unittest.TestCase):
    def test_d2c_roundtrip(self):
        np.testing.assert_allclose(
            num("sys=d2c(c2d(tf(1,[1 2 5]),0.05,'zoh'),'zoh');"
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[1, 1, 2, 5]], atol=1e-6)

    def test_genuine_leading_coefficient_kept(self):
        np.testing.assert_allclose(
            num("[n,d]=tfdata(tf([0.001 1],[1 1]),'v'); y=[n d];"),
            [[0.001, 1, 1, 1]], atol=1e-15)


class TestD08AllmarginNanFrequency(unittest.TestCase):
    def test_no_gain_crossover(self):
        y = num("a=allmargin(tf(1,[1 1 0]));"
                "y=[a.GainMargin a.GMFrequency"
                " a.PhaseMargin a.PMFrequency];")
        self.assertTrue(np.isinf(y.ravel()[0].real))
        self.assertTrue(np.isnan(y.ravel()[1].real))
        np.testing.assert_allclose(
            y.ravel()[2:], [51.827292372987756,
                            0.7861513777574233], atol=1e-9)

    def test_no_crossover_at_all_and_finite_unchanged(self):
        y = num("a=allmargin(tf(1,[1 1]));"
                "y=[a.GMFrequency a.PMFrequency a.DMFrequency];")
        self.assertTrue(np.all(np.isnan(y.real)))
        np.testing.assert_allclose(
            num("a=allmargin(tf(10,[1 3 3 1]));"
                "y=[a.GainMargin a.GMFrequency];"),
            [[0.8, math.sqrt(3)]], atol=1e-9)


if __name__ == "__main__":
    unittest.main()
