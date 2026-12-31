#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1284 guard: control systems vertical pass (Lane 2).

Witness: fuzz/vertical1284.py (seed 12841284) -- 448 cases
(443 exact-oracle + 5 invariant), 429 green, 19 mismatches in
8 defect classes.  Oracle: scipy.signal/scipy.linalg where
MATLAB semantics coincide (lti/dlti step/impulse/lsim, bode,
cont2discrete zoh/foh/tustin/impulse, place_poles, continuous/
discrete ARE and Lyapunov), closed form (interconnection
polynomial algebra, bilinear/prewarp substitution, matched
pole-zero with DC matching, Ackermann, margin/bandwidth/peak
root-finding on the exact frequency response, stepinfo from a
dense exact step), documented MATLAB conventions (discrete
impulse scaled by 1/Ts, margin no-crossover Wcg/Wcp = NaN,
pid parallel / pidstd standard N=10, rlocus r rows = gains).
Green sections: S01 models 97/97, S02 time 37/37, S07 design
30/30, S09 edges 17/17; S03 discrete 64/66, S04 frequency
47/55, S05 characteristics 33/36, S06 interconnections 35/38,
S08 seeded random systems 69/72.
Defects (all in mr.py / ext_compat333 / ext_compat246, none in
a file this lane owns, so pinned, not fixed here):
  D01 bode phase branch offset +360 deg for systems whose
      numerator leading coefficient is negative (RHP zero):
      phase starts at 360 instead of 0 (4 cases).
  D02 singular frequency (pole on the jw axis at w=0):
      bode/nyquist/freqresp return NaN (phase -180) and sigma
      errors "SVD did not converge", instead of Inf magnitude,
      -90 deg phase, re=-1, im=-Inf (4 cases).
  D03 bandwidth 0.99763 for 1/(s+1) is NOT a defect: the
      documented default is a literal -3 dB drop (70.79% of
      DC), i.e. sqrt(10^0.3-1); the 1284 oracle used the
      half-power 1/sqrt(2) point (exactly 1).  Pinned as
      documented behaviour in step 1291.
  D04 series/parallel/feedback of a discrete system with a
      scalar static gain errors on Ts mismatch; MATLAB
      inherits the discrete sample time (3 cases).
  D05 rlocus returns r transposed (poles x gains, k a row)
      instead of documented gains x poles with k a column
      (2 cases).
  D06 c2d 'matched' gain wrong when DC gain is infinite:
      integrator gives (z+1)/(z-1) instead of
      (Ts/2)(z+1)/(z-1) (1 case; double integrator likewise).
  D07 d2c 'zoh' round trip leaves a leading ~0 in the tf
      numerator ([0 1] for 1/(s^2+2s+5)); tfdata should trim
      leading zeros (1 case, representation only).
  D08 allmargin GMFrequency = Inf with no gain crossover,
      where margin gives Wcg = NaN (1 case).
Oracle-uncertain, not defects, not pinned: stepinfo PeakTime
of a monotone response (horizon choice), gensig square phase
convention, bode/nyquist default frequency grid, biproper
impulse delta (currently an error; no finite oracle), MIMO
place gain (not unique; closed-loop poles verified instead).
"""
import unittest

import numpy as np

import mr


def num(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=complex)


class TestControlGreen1284(unittest.TestCase):
    def test_models_and_interconnections(self):
        np.testing.assert_allclose(
            num("sys=zpk(-1,[-2 -3],4); [n,d]=tfdata(sys,'v'); y=[n d];"),
            [[4, 4, 1, 5, 6]], atol=1e-12)
        np.testing.assert_allclose(
            num("sys=feedback(tf(1,[1 1]),1); [n,d]=tfdata(sys,'v'); y=[n d];"),
            [[1, 1, 2]], atol=1e-12)
        np.testing.assert_allclose(
            num("sys=parallel(tf(1,[1 1]),tf(2,[1 2])); "
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[3, 4, 1, 3, 2]], atol=1e-12)
        np.testing.assert_allclose(
            num("[wn,z,p]=damp(tf(1,[1 2 5])); y=[wn(1) z(1)];"),
            [[np.sqrt(5), 1 / np.sqrt(5)]], atol=1e-12)

    def test_time_and_discrete(self):
        np.testing.assert_allclose(
            num("y=step(tf(1,[1 1]),[0 1 2]).';"),
            [[0, 0.6321205588285577, 0.8646647167633873]], atol=1e-12)
        # discrete impulse is scaled by 1/Ts (documented)
        np.testing.assert_allclose(
            num("y=impulse(tf(1,[1 1],0.5),[0 0.5 1 1.5]).';"),
            [[0, 2, -2, 2]], atol=1e-12)
        np.testing.assert_allclose(
            num("sys=c2d(tf(1,[1 1]),0.1,'zoh'); [n,d]=tfdata(sys,'v'); y=[n d];"),
            [[0.09516258196404048, 1, -0.9048374180359596]], atol=1e-12)
        np.testing.assert_allclose(
            num("sys=c2d(tf(1,[1 1]),0.1,'tustin'); [n,d]=tfdata(sys,'v'); y=[n d];"),
            [[1 / 21, 1 / 21, 1, -19 / 21]], atol=1e-12)

    def test_frequency_and_design(self):
        np.testing.assert_allclose(
            num("[Gm,Pm,Wcg,Wcp]=margin(tf(1,[1 1 0])); y=[Pm Wcp];"),
            [[51.827292372987756, 0.7861513777574233]], atol=1e-9)
        np.testing.assert_allclose(
            num("[K,S,e]=lqr(-1,1,1,1); y=[K S e];"),
            [[np.sqrt(2) - 1, np.sqrt(2) - 1, -np.sqrt(2)]], atol=1e-12)
        np.testing.assert_allclose(
            num("y=place([-1 0;0 -2],[1;1],[-3 -4]);"), [[6, -2]], atol=1e-9)
        np.testing.assert_allclose(
            num("[m,p]=bode(tf(1,[1 1]),1); y=[m p];"),
            [[1 / np.sqrt(2), -45]], atol=1e-12)


class TestControlDefects1284(unittest.TestCase):
    def test_d01_bode_phase_branch(self):
        # phase of (1-s)/(s+1)^2: 0 at w=0, -135 at w=1, -266.56 at w=50
        np.testing.assert_allclose(
            num("[m,p]=bode(tf([-1 1],[1 2 1]),[0 1 50]); y=p.';"),
            [[0, -135, -266.563]], atol=1e-3)

    def test_d02_singular_frequency(self):
        y = num("[m,p]=bode(tf(1,[1 1 0]),0); y=[m p];")
        self.assertTrue(np.isinf(y.ravel()[0].real))
        self.assertAlmostEqual(y.ravel()[1].real, -90.0, places=9)

    def test_d03_bandwidth_documented_literal_db(self):
        # documented: -3 dB = 70.79% of DC, not half power
        np.testing.assert_allclose(
            num("y=bandwidth(tf(1,[1 1]));"),
            [[np.sqrt(10 ** 0.3 - 1)]], atol=1e-9)

    def test_d04_discrete_scalar_interconnection(self):
        np.testing.assert_allclose(
            num("sys=feedback(tf(1,[1 -0.9],0.1),1); "
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[1, 1, 0.1]], atol=1e-12)

    def test_d05_rlocus_orientation(self):
        # documented: r columns = gains (column j = roots for k(j)); k column
        np.testing.assert_allclose(
            num("[r,k]=rlocus(tf(1,[1 3 2]),[0 1 10 100]); "
                "y=[size(r) size(k)];"),
            [[2, 4, 4, 1]], atol=0)

    def test_d06_c2d_matched_integrator_gain(self):
        np.testing.assert_allclose(
            num("sys=c2d(tf(1,[1 0]),0.1,'matched'); "
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[0.05, 0.05, 1, -1]], atol=1e-12)

    def test_d07_d2c_numerator_trimmed(self):
        np.testing.assert_allclose(
            num("sys=d2c(c2d(tf(1,[1 2 5]),0.05,'zoh'),'zoh'); "
                "[n,d]=tfdata(sys,'v'); y=[n d];"),
            [[1, 1, 2, 5]], atol=1e-6)

    def test_d08_allmargin_no_crossover_nan(self):
        y = num("a=allmargin(tf(1,[1 1 0])); y=a.GMFrequency;")
        self.assertTrue(np.isnan(y.ravel()[0].real))


if __name__ == "__main__":
    unittest.main()
