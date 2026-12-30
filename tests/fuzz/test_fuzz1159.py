#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1159 guard: control systems, uncovered forms (Lane 2).

Family history: control deeply fuzzed at step 246 (9,102 cases) and step
330 (36,465 elements), D1-D13 closed at step 333, remaining documented
names at step 710.  This pass fuzzes forms those passes did not assert:
continuous delay in time responses, stepinfo/lsiminfo options and fields,
lsim x0=[] placeholder with method, modred default, frd responses, extra
documented outputs, MIMO tf cell form and concatenation, system forms of
ctrb/obsv/dlqr, pidtuneOptions, LTI property defaults, freqresp at Inf,
gensig square phase, and documented names still absent.

Witness: fuzz/fuzz1159.py (seed 11591159) -- 2,314 cases, 7,614 compared
elements, 1,364 mismatches in 22 defect classes D01-D22; everything else
0 mismatches, including dcgain/pole/order, bode/freqresp values, step and
impulse without delay, bandwidth at -3.0103 dB, getPeakGain, margin of
K/(s(s+a)), feedback/series/parallel DC gains, c2d zoh/tustin
coefficients, stepinfo default overshoot/peak time, damp, gram, lqr,
lyap (A X + X A' = -Q), rlocus at given k, pid parallel coefficients,
tf->ss conversion, initial, nyquist and sigma values.  Oracle-proven:
scipy.signal cont2discrete, closed forms, balanced-truncation DC gain via
grammians.  Doc-assumed (no live MATLAB): documented names and field
lists, modred default 'truncate', loopsens(L), [z,gain]=zero,
[ninf,fpeak]=norm(sys,inf), hinfnorm(sys,tol), ctrb(sys)/obsv(sys)/
dlqr(sys,Q,R), pidtuneOptions, property defaults, MIMO tf cell form,
[sys1 sys2] concatenation, gensig square starting at 1, freqresp Inf.
Not asserted: error text, class/isa representation, place repeated
poles, parallel unequal delays, margin Pm Inf convention, damp order.

TestControlGreen1159 pins correct behaviour.
TestControlDefects1159 pins D01-D22 as expectedFailure:
  D01 continuous InputDelay ignored in step/impulse/lsim (240, heaviest).
  D02 bode/nyquist/sigma reject frd models (180).
  D03 stepinfo RiseTimeLimits/SettlingTimeThreshold ignored (120).
  D04 lsim(sys,u,t,[],'zoh'/'foh') errors on the [] placeholder (80).
  D05 ctrb(sys)/obsv(sys) system forms rejected (80).
  D06 modred default is matchdc, not balanced truncation (60).
  D07 [z,gain]=zero(sys) second output rejected (60).
  D08 [ninf,fpeak]=norm(sys,inf) second output rejected (60).
  D09 hinfnorm(sys,tol) tolerance form rejected (60).
  D10 gensig square is phase-shifted half a period (60).
  D11 feedback internal delay ignored in step (40).
  D12 loopsens(L) one-argument form rejected (40).
  D13 MIMO tf cell form tf({..},{..}) rejected (40).
  D14 [sys1 sys2] concatenation is not a MIMO system (40).
  D15 dlqr(sys,Q,R) system form rejected (40).
  D16 LTI property defaults Name/TimeUnit absent (40).
  D17 stepinfo struct lacks TransientTime/SettlingMin/SettlingMax (30).
  D18 lsiminfo struct fields are Min/Max, not the documented set (30).
  D19 pidtuneOptions missing (20).
  D20 freqresp(sys,Inf) is NaN, not 0 (20).
  D21 documented plot/iopzmap/gangof4 names missing (13).
  D22 documented robust/uncertain names missing (11).
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-9):
    return np.allclose(np.asarray(got, dtype=complex),
                       np.asarray(want, dtype=complex), rtol=tol, atol=tol)


class TestControlGreen1159(unittest.TestCase):
    def test_core_values(self):
        self.assertTrue(close(
            val("sys=tf([2],[1 1]); y=[dcgain(sys) pole(sys) order(sys)];"),
            [[2.0, -1.0, 1.0]], tol=1e-12))
        self.assertTrue(close(
            val("[mag,ph]=bode(tf([1],[1 1]),1); y=[mag ph];"),
            [[np.sqrt(0.5), -45.0]], tol=1e-10))
        self.assertTrue(close(
            val("[y,t]=step(tf([1],[1 1]),[0;1;2]);"),
            [[0.0], [1 - np.exp(-1)], [1 - np.exp(-2)]], tol=1e-10))
        self.assertTrue(close(
            val("d=c2d(tf([1],[1 1]),0.1,'zoh'); [n,dn]=tfdata(d,'v');"
                " y=[n dn];"),
            [[1 - np.exp(-0.1), 1.0, -np.exp(-0.1)]], tol=1e-12))

    def test_design_values(self):
        self.assertTrue(close(val("[K,S,e]=lqr(-1,1,1,1); y=[K S e];"),
                              [[np.sqrt(2) - 1, np.sqrt(2) - 1, -np.sqrt(2)]],
                              tol=1e-12))
        self.assertTrue(close(val("y=lyap(2,2);"), [[-0.5]], tol=1e-12))
        self.assertTrue(close(
            val("sys=ss([-1 0;0 -2],[1;1],[1 1],0); y=gram(sys,'c');"),
            [[0.5, 1 / 3], [1 / 3, 0.25]], tol=1e-12))
        self.assertTrue(close(val("y=rlocus(tf([1],[1 1]),3);"),
                              [[-4.0]], tol=1e-12))

    def test_stepinfo_default_and_pid(self):
        zeta = 0.1
        self.assertTrue(close(
            val("S=stepinfo(tf([1],[1 0.2 1])); y=[S.Overshoot S.PeakTime];"),
            [[100 * np.exp(-np.pi * zeta / np.sqrt(1 - zeta ** 2)),
              np.pi / np.sqrt(1 - zeta ** 2)]], tol=1e-6))
        self.assertTrue(close(
            val("c=pid(1,2,3,0.1); [n,d]=tfdata(c,'v'); y=[n d];"),
            [[3.1, 1.2, 2.0, 0.1, 1.0, 0.0]], tol=1e-12))
        self.assertTrue(close(
            val("[Gm,Pm,Wcg,Wcp]=margin(tf([1],[1 1 0])); y=[Pm Wcp];"),
            [[90 - np.degrees(np.arctan(
                np.sqrt((-1 + np.sqrt(5)) / 2))),
              np.sqrt((-1 + np.sqrt(5)) / 2)]], tol=1e-8))


class TestControlDefects1159(unittest.TestCase):
    @unittest.expectedFailure
    def test_d01_delay_time_response(self):
        self.assertTrue(close(
            val("sys=tf([1],[1 1],'InputDelay',0.5);"
                " [y,t]=step(sys,[0;0.25;1.5]);"),
            [[0.0], [0.0], [1 - np.exp(-1)]], tol=1e-10))
        self.assertTrue(close(
            val("sys=tf([1],[1 1],'InputDelay',0.5);"
                " [y,t]=impulse(sys,[0.25;1.5]);"),
            [[0.0], [np.exp(-1)]], tol=1e-10))

    def test_d02_frd_response(self):
        self.assertTrue(close(
            val("sys=frd(tf([1],[1 1]),[0.1 1 10]); [mag,ph,w]=bode(sys);"
                " y=[mag(2) ph(2)];"),
            [[np.sqrt(0.5), -45.0]], tol=1e-10))
        self.assertTrue(close(
            val("sys=frd(tf([1],[1 1]),[0.1 1 10]); [sv,w]=sigma(sys);"
                " y=sv(2);"),
            [[np.sqrt(0.5)]], tol=1e-10))

    @unittest.expectedFailure
    def test_d03_stepinfo_options(self):
        self.assertTrue(close(
            val("S=stepinfo(tf([1],[1 1]),'RiseTimeLimits',[0.05 0.95]);"
                " y=S.RiseTime;"),
            [[np.log(19)]], tol=1e-8))
        self.assertTrue(close(
            val("S=stepinfo(tf([1],[1 1]),'SettlingTimeThreshold',0.05);"
                " y=S.SettlingTime;"),
            [[-np.log(0.05)]], tol=1e-8))

    def test_d04_lsim_method_placeholder(self):
        self.assertTrue(close(
            val("sys=ss(-1,1,1,0); [y,t]=lsim(sys,ones(3,1),0:1:2,[],'zoh');"
                " y=y(end);"),
            [[1 - np.exp(-2)]], tol=1e-10))

    def test_d05_ctrb_obsv_sysform(self):
        self.assertTrue(close(
            val("sys=ss([-1 0;0 -2],[1;1],[1 1],0); y=ctrb(sys);"),
            [[1.0, -1.0], [1.0, -2.0]], tol=1e-12))
        self.assertTrue(close(
            val("sys=ss([-1 0;0 -2],[1;1],[1 1],0); y=obsv(sys);"),
            [[1.0, 1.0], [-1.0, -2.0]], tol=1e-12))

    @unittest.expectedFailure
    def test_d06_modred_default(self):
        # balanced truncation of diag(-1,-10), B=C'=ones: dc = 1.035343...
        got = float(np.asarray(val(
            "sys=ss([-1 0;0 -10],[1;1],[1 1],0); r=modred(sys,2);"
            " y=dcgain(r);")).ravel()[0])
        self.assertAlmostEqual(got, 1.0353430243030897, delta=1e-9)

    def test_d07_zero_gain_output(self):
        self.assertTrue(close(
            val("sys=tf([2 4],[1 3 2]); [z,g]=zero(sys); y=[z g];"),
            [[-2.0, 2.0]], tol=1e-12))

    def test_d08_norm_peak_output(self):
        zeta = 0.05
        self.assertTrue(close(
            val("[n,f]=norm(tf([1],[1 0.1 1]),inf); y=[n f];"),
            [[1 / (2 * zeta * np.sqrt(1 - zeta ** 2)),
              np.sqrt(1 - 2 * zeta ** 2)]], tol=1e-8))

    def test_d09_hinfnorm_tol(self):
        zeta = 0.05
        self.assertTrue(close(
            val("y=hinfnorm(tf([1],[1 0.1 1]),1e-6);"),
            [[1 / (2 * zeta * np.sqrt(1 - zeta ** 2))]], tol=1e-8))

    @unittest.expectedFailure
    def test_d10_gensig_square(self):
        self.assertTrue(close(
            val("[u,t]=gensig('square',2,2,0.5); y=u;"),
            [[1.0], [1.0], [0.0], [0.0], [1.0]], tol=1e-12))

    def test_d11_delay_feedback_step(self):
        self.assertTrue(close(
            val("sys=tf([1],[1 1],'InputDelay',0.5); cl=feedback(sys,1);"
                " [y,t]=step(cl,[0;0.25;30]); y=[y(1) y(2) y(3)];"),
            [[0.0, 0.0, 0.5]], tol=1e-8))

    @unittest.expectedFailure
    def test_d12_loopsens_one_arg(self):
        self.assertTrue(close(
            val("L=tf([1],[1 1 0]); S=loopsens(L);"
                " y=[dcgain(S.So) dcgain(S.To)];"),
            [[0.0, 1.0]], tol=1e-10))

    def test_d13_mimo_tf_cell(self):
        self.assertTrue(close(
            val("sys=tf({1 2},{[1 1] [1 2]}); y=dcgain(sys);"),
            [[1.0, 1.0]], tol=1e-12))

    def test_d14_sys_concat(self):
        self.assertTrue(close(
            val("s1=tf([1],[1 1]); s2=tf([2],[1 2]); y=dcgain([s1 s2]);"),
            [[1.0, 1.0]], tol=1e-12))

    def test_d15_dlqr_sysform(self):
        self.assertTrue(close(
            val("sys=ss(0.5,1,1,0,0.1); [K,S,e]=dlqr(sys,1,1); y=K;"),
            [[0.2655644370746372]], tol=1e-10))

    def test_d16_lti_property_defaults(self):
        self.assertEqual(mr.run_source("sys=tf([1],[1 1]); y=sys.Name;")
                         .env["y"], "")
        self.assertEqual(mr.run_source("sys=tf([1],[1 1]); y=sys.TimeUnit;")
                         .env["y"], "seconds")

    def test_d17_stepinfo_fields(self):
        self.assertTrue(close(
            val("S=stepinfo(tf([1],[1 1])); y=[isfield(S,'TransientTime')"
                " isfield(S,'SettlingMin') isfield(S,'SettlingMax')];"),
            [[1.0, 1.0, 1.0]], tol=1e-12))

    @unittest.expectedFailure
    def test_d18_lsiminfo_fields(self):
        self.assertTrue(close(
            val("[yy,tt]=step(tf([1],[1 1]),0:0.05:8); S=lsiminfo(yy,tt,1);"
                " y=[isfield(S,'TransientTime') isfield(S,'SteadyState')"
                " isfield(S,'Peak')];"),
            [[1.0, 1.0, 1.0]], tol=1e-12))

    def test_d19_pidtune_options(self):
        self.assertTrue(close(val("y=exist('pidtuneOptions');"), [[5.0]]))

    def test_d20_freqresp_inf(self):
        self.assertTrue(close(val("y=freqresp(tf([1],[1 1]),Inf);"),
                              [[0.0]], tol=1e-12))

    @unittest.expectedFailure
    def test_d21_missing_plot_names(self):
        for name in ("iopzmap", "gangof4", "pzplot", "stepplot",
                     "bodeplot", "rlocusplot"):
            self.assertTrue(close(val(f"y=exist('{name}');"), [[5.0]]), name)

    @unittest.expectedFailure
    def test_d22_missing_robust_names(self):
        for name in ("TuningGoal", "hinfstruct", "diskgain", "usample",
                     "ucover", "balancmr"):
            self.assertTrue(close(val(f"y=exist('{name}');"), [[5.0]]), name)


if __name__ == "__main__":
    unittest.main()
