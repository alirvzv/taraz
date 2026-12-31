#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1298 guard: the remaining control-vertical mismatches
of fuzz/vertical1284.py (448 cases) adjudicated one by one.
All were oracle errors, none a defect; the oracle script was
corrected and now reports 448/448, mismatches 6 -> 0 on a fresh
run (the 4 the step-1296 report left -- 3 bandwidth + 1 bode --
plus 2 rlocus cases whose oracle still expected the transposed
orientation reverted in step 1296).

  bandwidth (3 cases): documented default is a literal -3 dB
    drop, gain below 70.79% of DC (10^(-3/20)=0.70795), not
    the half-power 1/sqrt(2)=0.70711 (-3.0103 dB) the oracle
    used.  Taraz values are the documented ones.
  bode rand9 (1 case): true continuous phase falls 181.07 deg
    between w=2 (-124.50) and w=5 (-305.57) while principal
    values differ by only 178.93 deg, so unwrapping the eight
    requested points alone misses the -360 branch.  Taraz
    returns the continuous phase; the oracle now unwraps on a
    dense chain between requested frequencies.
  rlocus (2 cases): documented r is poles x gains, column j =
    closed-loop roots for k(j), k a column (official example
    r is 3x53 for a 3-pole system).  Taraz already returns
    that since step 1296; the oracle expected gains x poles.

Octave is not installed in this environment; oracles are the
documented MathWorks contracts and closed-form / dense-chain
frequency response computed independently here.
"""
import math
import unittest

import numpy as np

import mr


def num(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=complex)


class TestBandwidthLiteralMinus3Db(unittest.TestCase):
    def test_three_vertical_systems(self):
        # brentq on |H(jw)| = |H(0)| * 10^(-3/20), independent
        for src, want in (
                ("y=bandwidth(tf(1,[1 1]));", 0.9976283451109839),
                ("y=bandwidth(tf(1,[1 2 5]));", 2.9699809268382786),
                ("y=bandwidth(tf(6,[1 6 11 6]));", 0.7857946904936451)):
            np.testing.assert_allclose(num(src), [[want]], atol=1e-9)

    def test_half_power_only_at_explicit_dbdrop(self):
        np.testing.assert_allclose(
            num("y=bandwidth(tf(1,[1 1]),-3.0102999566398121);"),
            [[1.0]], atol=1e-9)


# rand9 of fuzz/vertical1284.py (seed 12841284, trial 9, order 4):
# zeros in the right half plane, DC gain negative.
RAND9_NUM = [0.18728697590037374, -0.62337976743743118,
             0.93897224192181339, -1.0190788016938959]
RAND9_DEN = [1.0, 8.3098594427398353, 35.126823725057207,
             67.726255353277992, 45.321897938842412]
RAND9_W = [0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0]


def _dense_phase_deg(num_, den, w):
    pts, keep = [w[0]], [0]
    for a, b in zip(w, w[1:]):
        lo = a if a > 0 else b * 1e-12
        pts.extend(np.geomspace(lo, b, 4002)[1:-1])
        keep.append(len(pts))
        pts.append(b)
    s = 1j * np.asarray(pts)
    h = np.polyval(num_, s) / np.polyval(den, s)
    return np.unwrap(np.angle(h))[keep] * 180 / np.pi


class TestBodeRand9ContinuousPhase(unittest.TestCase):
    def test_phase_crosses_minus_180_between_samples(self):
        n = "[" + " ".join(repr(v) for v in RAND9_NUM) + "]"
        d = "[" + " ".join(repr(v) for v in RAND9_DEN) + "]"
        w = "[" + " ".join(repr(v) for v in RAND9_W) + "]"
        got = num(f"[m,p]=bode(tf({n},{d}),{w}); y=p.';").ravel().real
        want = _dense_phase_deg(RAND9_NUM, RAND9_DEN, RAND9_W)
        np.testing.assert_allclose(got, want, atol=1e-6)
        # the branch the coarse oracle missed: -305.57, not +54.43
        self.assertAlmostEqual(got[5], -305.57347059, places=6)
        self.assertAlmostEqual(got[7], -436.64886132, places=6)


class TestRlocusDocumentedOrientation(unittest.TestCase):
    def test_columns_are_gains(self):
        np.testing.assert_allclose(
            num("[r,k]=rlocus(tf(1,[1 3 2]),[0 1 10 100]);"
                "y=[size(r) size(k)];"),
            [[2, 4, 4, 1]], atol=0)
        # column 1 (k=0): open-loop poles -1,-2; column 3 (k=10):
        # roots of s^2+3s+12
        y = num("[r,k]=rlocus(tf(1,[1 3 2]),[0 1 10]);"
                "y=[sortrows([real(r(:,1)) imag(r(:,1))]).'(:).'"
                " sortrows([real(r(:,3)) imag(r(:,3))]).'(:).'"
                " k(:).'];")
        np.testing.assert_allclose(
            y, [[-2, 0, -1, 0, -1.5, -math.sqrt(39) / 2,
                 -1.5, math.sqrt(39) / 2, 0, 1, 10]], atol=1e-12)


if __name__ == "__main__":
    unittest.main()
