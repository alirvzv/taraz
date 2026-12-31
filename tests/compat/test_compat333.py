#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 333 guard: control defects D1-D13 (fuzz330-fa.md).

Witnesses are independent of the implementation: scipy.signal
(dlsim/lsim/step/impulse references), closed forms (factor
phase, Riccati scalar solutions, second-order stepinfo,
Pade coefficients, discrete pid formulas) and the documented
MathWorks contracts.  Rejected catalogue claims are pinned
as rejected: pade of a delay-free system, stepinfo
PeakTime=Inf, gensig square starting at 1, margin Pm=12.3
for 1/(s^3+s^2+s+1), bandwidth(-6)=sqrt(3), lsim(tf) state
output, estim outputting xhat only, discrete impulse
unscaled (documented unit-area pulse, height 1/Ts).
"""
import math
import os
import sys
import unittest

import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def val(src, var="x"):
    return np.asarray(env(src)[var], dtype=float)


def num(src):
    return float(val(src).ravel()[0])


class TestD1AlgebraForms(unittest.TestCase):
    def test_operators(self):
        cases = [
            ("T=G+H;", [3, 4], [1, 3, 2]),
            ("T=G-H;", [-1, 0], [1, 3, 2]),
            ("T=G*H;", [2], [1, 3, 2]),
            ("T=G/H;", [1, 2], [2, 2]),
            ("T=G^2;", [1], [1, 2, 1]),
            ("T=-G;", [-1], [1, 1]),
            ("T=2*G;", [2], [1, 1]),
            ("T=G+1;", [1, 2], [1, 1]),
            ("T=1-G;", [1, 0], [1, 1]),
        ]
        for expr, n, d in cases:
            e = env("G=tf([1],[1 1]); H=tf([2],[1 2]); " + expr
                    + "[nn,dd]=tfdata(T,'v');")
            np.testing.assert_allclose(e['nn'], [n], atol=1e-12)
            np.testing.assert_allclose(e['dd'], [d], atol=1e-12)

    def test_inv_and_variable_forms(self):
        e = env("T=inv(tf([1 2],[1 3])); [n,d]=tfdata(T,'v');")
        np.testing.assert_array_equal(e['n'], [[1, 3]])
        np.testing.assert_array_equal(e['d'], [[1, 2]])
        self.assertEqual(num("s=tf('s'); G=1/(s+1); x=dcgain(G);"), 1)
        self.assertEqual(
            num("z=tf('z',0.1); G=1/(z-0.5); x=dcgain(G);"), 2)
        self.assertEqual(num("s=zpk('s'); G=1/(s+2); x=dcgain(G);"),
                         0.5)
        # Variable z^-1: (1+2z^-1)/(1+0.5z^-1) at z=1 is 2
        self.assertEqual(
            num("G=tf([1 2],[1 0.5],0.1,'Variable','z^-1');"
                "x=dcgain(G);"), 2)

    def test_delay_improper_unspecified_ts(self):
        e = env("G=tf([1],[1 1],'InputDelay',2);"
                "x=totaldelay(G); y=hasdelay(G);")
        self.assertEqual(float(np.asarray(e['x']).ravel()[0]), 2)
        self.assertEqual(float(np.asarray(e['y']).ravel()[0]), 1)
        e = env("G=tf([1 0 0],[1 1]); x=isproper(G); y=order(G);")
        self.assertEqual(float(np.asarray(e['x']).ravel()[0]), 0)
        self.assertEqual(float(np.asarray(e['y']).ravel()[0]), 1)
        e = env("G=tf([1],[1 -0.5],-1); x=isdt(G); y=dcgain(G);"
                "z=isstable(G);")
        self.assertEqual(float(np.asarray(e['x']).ravel()[0]), 1)
        self.assertEqual(float(np.asarray(e['y']).ravel()[0]), 2)
        self.assertEqual(float(np.asarray(e['z']).ravel()[0]), 1)
        self.assertEqual(
            num("G=ss(-1,1,1,0,'InputDelay',2); x=totaldelay(G);"),
            2)


class TestD2Mimo(unittest.TestCase):
    def test_dcgain_size_sigma(self):
        e = env("G=ss([-1 0;0 -2],[1 0;0 1],[1 0;0 1],"
                "[0 0;0 0]); x=dcgain(G); [ny,nu]=size(G);"
                "s=size(G);")
        np.testing.assert_allclose(e['x'], np.diag([1, 0.5]))
        self.assertEqual(float(np.asarray(e['ny']).ravel()[0]), 2)
        np.testing.assert_array_equal(e['s'], [[2, 2]])
        # sigma rows are the singular values at each w
        w = np.array([0.1, 1.0, 10.0])
        e = env("G=append(tf([1],[1 1]),tf([1],[1 2]));"
                "[sv,w]=sigma(G,[0.1 1 10]); x=sv;")
        want = np.column_stack([1 / np.sqrt(1 + w ** 2),
                                1 / np.sqrt(4 + w ** 2)])
        np.testing.assert_allclose(e['x'], want, atol=1e-10)

    def test_blkdiag_stack_cell_tf(self):
        self.assertTrue(np.allclose(
            val("x=dcgain(blkdiag(tf([1],[1 1]),tf([2],[1 2])));"),
            np.eye(2)))
        np.testing.assert_allclose(
            val("x=dcgain(stack(1,tf([1],[1 1]),tf([2],[1 2])));"),
            [[1], [1]])
        e = env("G=tf({[1] [2];[3] [4]},{[1 1] [1 2];"
                "[1 3] [1 4]}); x=dcgain(G); [ny,nu]=size(G);")
        np.testing.assert_allclose(e['x'], np.ones((2, 2)))
        self.assertEqual(float(np.asarray(e['ny']).ravel()[0]), 2)
        self.assertEqual(
            num("G=ss([-1 0;0 2],[1;1],[1 1],0); x=isstable(G);"),
            0)


class TestD3DiscreteTime(unittest.TestCase):
    def test_step_impulse_initial_closed_form(self):
        rng = np.random.default_rng(333)
        for _ in range(8):
            a = rng.uniform(-0.9, 0.9)
            b = rng.uniform(-2, 2)
            ts = float(rng.choice([0.1, 0.25, 0.5]))
            t = np.arange(8) * ts
            h = np.r_[0.0, b * a ** np.arange(7)]
            src = (f"G=tf([{b}],[1 {-a}],{ts});"
                   f"[y,tt]=step(G,0:{ts}:{7 * ts}); x=y';")
            np.testing.assert_allclose(val(src), [np.cumsum(h)],
                                       atol=1e-9)
            # documented discrete impulse: unit-area pulse,
            # height 1/Ts (catalogue scratch was unscaled)
            src = (f"G=tf([{b}],[1 {-a}],{ts});"
                   f"[y,tt]=impulse(G,0:{ts}:{7 * ts}); x=y';")
            np.testing.assert_allclose(val(src), [h / ts],
                                       atol=1e-9)
            x0 = rng.normal()
            src = (f"G=ss({a},1,{b},0,{ts});"
                   f"[y,tt]=initial(G,{x0},0:{ts}:{7 * ts}); x=y';")
            np.testing.assert_allclose(
                val(src), [b * x0 * a ** np.arange(8)], atol=1e-9)

    def test_lsim_vs_scipy_dlsim_and_default_grid(self):
        rng = np.random.default_rng(7)
        u = rng.normal(size=12)
        _, y = signal.dlsim(([0.5], [1, -0.5], 0.25), u)
        src = ("G=tf([0.5],[1 -0.5],0.25);"
               f"u=[{';'.join(repr(float(v)) for v in u)}];"
               "t=(0:11)'*0.25; y=lsim(G,u,t); x=y';")
        np.testing.assert_allclose(val(src), [y.ravel()],
                                   atol=1e-9)
        e = env("G=tf([0.5],[1 -0.5],0.25); [y,t]=step(G);")
        t = np.asarray(e['t'], float).ravel()
        np.testing.assert_allclose(np.diff(t), 0.25, atol=1e-12)


class TestD4TimeForms(unittest.TestCase):
    def test_tfinal_state_negative(self):
        e = env("[y,t]=step(tf([1],[1 1]),2);")
        self.assertAlmostEqual(
            float(np.asarray(e['t']).ravel()[-1]), 2.0)
        self.assertAlmostEqual(
            float(np.asarray(e['y']).ravel()[-1]),
            1 - math.exp(-2), places=6)
        e = env("[y,t,x]=impulse(ss(-1,1,1,0),0:0.5:2);")
        tt = np.arange(0, 2.01, 0.5)
        np.testing.assert_allclose(
            np.asarray(e['x']).ravel(), np.exp(-tt), atol=1e-9)
        e = env("[y,t]=step(tf([1],[1 1]),-1:0.5:1);")
        np.testing.assert_allclose(
            np.asarray(e['y']).ravel(),
            [0, 0, 0, 1 - math.exp(-0.5), 1 - math.exp(-1)],
            atol=1e-9)
        e = env("[y,t]=impulse(tf([1],[1 1]),2);")
        self.assertAlmostEqual(
            float(np.asarray(e['t']).ravel()[-1]), 2.0)

    def test_lsim_tf_state_output_rejected(self):
        # documented: state output only for state-space models
        with self.assertRaises(mr.EvalError):
            env("[y,t,x]=lsim(tf([1],[1 1]),ones(5,1),0:0.5:2);")
        with self.assertRaises(mr.EvalError):
            env("[y,t,x]=step(tf([1],[1 1]),0:0.5:2);")


class TestD5D6Frequency(unittest.TestCase):
    def test_discrete_bode_margin(self):
        e = env("[mag,phase]=bode(tf([0.5],[1 -0.5],0.5),0.1);"
                "x=[mag phase];")
        z = np.exp(0.05j)
        g = 0.5 / (z - 0.5)
        np.testing.assert_allclose(
            e['x'], [[abs(g), np.degrees(np.angle(g))]],
            atol=1e-9)
        e = env("[Gm,Pm,Wcg,Wcp]=margin(tf([1],[1 -0.5],0.5));"
                "x=[Pm Wcp];")
        # |1/(e^{jw/2}-0.5)|=1 at cos(w/2)=0.25
        wcp = 2 * math.acos(0.25)
        g = 1 / (np.exp(0.5j * wcp) - 0.5)
        np.testing.assert_allclose(
            e['x'], [[180 + np.degrees(np.angle(g)), wcp]],
            atol=1e-6)

    def test_phase_continuous_sparse(self):
        for den in ([1, 1, 1, 1, 1], [1, 4, 6, 4, 1],
                    [1, 3, 3, 1]):
            w = np.array([0.1, 1.0, 10.0, 100.0])
            # independent witness: unwrap on a dense grid
            grid = np.logspace(-4, 3, 200001)
            g = 1 / np.polyval(den, 1j * grid)
            ph = np.degrees(np.unwrap(np.angle(g)))
            want = np.interp(np.log10(w), np.log10(grid), ph)
            src = ("[m,ph]=bode(tf([1],["
                   + " ".join(str(c) for c in den)
                   + "]),[0.1 1 10 100]); x=ph';")
            np.testing.assert_allclose(val(src), [want],
                                       atol=1e-8)

    def test_margin_wrap_rejected_claim(self):
        # 1/((s+1)(s^2+1)): gain crossover w=sqrt((1+sqrt5)/2),
        # continuous phase -180-atan(w); Pm=-51.83, not 12.3
        # (closed loop s^3+s^2+s+2 is Routh-unstable)
        wcp = math.sqrt((1 + math.sqrt(5)) / 2)
        want_pm = -math.degrees(math.atan(wcp))
        e = env("[Gm,Pm,Wcg,Wcp]=margin(tf([1],[1 1 1 1]));"
                "x=[Pm Wcp];")
        np.testing.assert_allclose(e['x'], [[want_pm, wcp]],
                                   atol=1e-6)


class TestD7FreqArgs(unittest.TestCase):
    def test_bandwidth_dbdrop_literal(self):
        # documented: -3 dB is a 70.79% drop, i.e. literal
        # 10^(dbdrop/20); -6 dB of 1/(s+1) is sqrt(10^0.6-1)
        self.assertAlmostEqual(
            num("x=bandwidth(tf([1],[1 1]),-6);"),
            math.sqrt(10 ** 0.6 - 1), places=9)
        self.assertAlmostEqual(
            num("x=bandwidth(tf([1],[1 1]));"),
            math.sqrt(10 ** 0.3 - 1), places=9)

    def test_getpeakgain_band_evalfr_frd(self):
        e = env("[peak,w]=getPeakGain(tf([1],[1 1]),1e-6,"
                "[0.5 10]); x=[peak w];")
        np.testing.assert_allclose(
            e['x'], [[1 / math.sqrt(1.25), 0.5]], atol=1e-6)
        e = env("[peak,w]=getPeakGain(tf([1],[1 1]),[0.5 10]);"
                "x=[peak w];")
        np.testing.assert_allclose(
            e['x'], [[1 / math.sqrt(1.25), 0.5]], atol=1e-6)
        self.assertEqual(num("x=evalfr(tf([1],[1 1]),inf);"), 0)
        self.assertEqual(num("x=evalfr(tf([2 1],[1 1]),inf);"), 2)
        self.assertEqual(num("x=dcgain(frd([1 0.5],[0 1]));"), 1)


class TestD8Design(unittest.TestCase):
    def test_lqr_lqg_kalman_closed_form(self):
        k = math.sqrt(2) - 1
        e = env("[K,S,ev]=lqr(ss(-1,1,1,0),1,1); x=[K S ev];")
        np.testing.assert_allclose(
            e['x'], [[k, k, -math.sqrt(2)]], atol=1e-10)
        # QXU=QWV=I: K=L=k, controller dcgain -k^2/(1+2k)
        self.assertAlmostEqual(
            num("C=lqg(ss(-1,1,1,0),eye(2),eye(2));"
                "x=dcgain(C);"),
            -k * k / (1 + 2 * k), places=10)
        e = env("[kest,L,P]=kalman(ss(-1,1,1,0),1,1);"
                "x=[L P]; [ny,nu]=size(kest);")
        np.testing.assert_allclose(e['x'], [[k, k]], atol=1e-10)
        # documented kest I/O: inputs [u;y], outputs [yhat;xhat]
        self.assertEqual(float(np.asarray(e['ny']).ravel()[0]), 2)
        self.assertEqual(float(np.asarray(e['nu']).ravel()[0]), 2)

    def test_estim_documented_io(self):
        # estim(sys,L): input y, outputs [yhat;xhat];
        # A-LC=-1.5, B=L, C=[1;1], D=0
        e = env("est=estim(ss(-1,1,1,0),0.5);"
                "a=est.A; b=est.B; c=est.C; d=est.D;"
                "x=[a b c' d'];")
        np.testing.assert_allclose(
            e['x'], [[-1.5, 0.5, 1, 1, 0, 0]], atol=1e-12)
        # estim(sys,L,sensors,known): inputs [u;y]
        e = env("est=estim(ss(-1,1,1,0),0.5,1,1);"
                "b=est.B; d=est.D; x=[b d(:)'];")
        np.testing.assert_allclose(e['x'], [[1, 0.5, 0, 0, 0, 0]],
                                   atol=1e-12)


class TestD9Pid(unittest.TestCase):
    def test_discrete_pid_formulas(self):
        # Kp+Ki*Ts/(z-1), ForwardEuler default
        e = env("C=pid(1,2,0,0,0.1); [n,d]=tfdata(C,'v');"
                "x=C.Ts;")
        np.testing.assert_allclose(e['n'], [[1, -0.8]], atol=1e-12)
        np.testing.assert_allclose(e['d'], [[1, -1]], atol=1e-12)
        # BackwardEuler IF=Ts*z/(z-1), DF likewise:
        # C(z)=1+2*0.1z/(z-1)+3/(10+0.1z/(z-1))
        z = np.exp(0.3j)
        want = 1 + 0.2 * z / (z - 1) \
            + 3 / (10 + 0.1 * z / (z - 1))
        got = env("C=pid(1,2,3,10,0.1,'IFormula',"
                  "'BackwardEuler','DFormula','BackwardEuler');"
                  f"x=evalfr(C,{z.real}+{z.imag}i);")['x']
        self.assertAlmostEqual(complex(np.asarray(got).ravel()[0]),
                               want, places=9)

    def test_pidtune_pid_object(self):
        e = env("C=pidtune(tf([1],[1 2 1]),'PID');"
                "[kp,ki,kd,tf_]=piddata(C); x=[kp ki kd];")
        self.assertNotEqual(float(np.asarray(e['x']).ravel()[2]), 0)
        self.assertGreater(
            num("C=pidtune(tf([1],[1 2 1]),'PID');"
                "T=feedback(C*tf([1],[1 2 1]),1); x=isstable(T);"),
            0)


class TestD10PadeOptions(unittest.TestCase):
    def test_pade_sys(self):
        # no delay: unchanged (catalogue claim rejected)
        e = env("P=pade(tf([1],[1 1]),2); [n,d]=tfdata(P,'v');")
        np.testing.assert_array_equal(e['n'], [[1]])
        np.testing.assert_array_equal(e['d'], [[1, 1]])
        e = env("P=pade(tf([1],[1 1],'InputDelay',1),2);"
                "[n,d]=tfdata(P,'v'); x=totaldelay(P);")
        np.testing.assert_array_equal(e['n'], [[1, -6, 12]])
        np.testing.assert_array_equal(e['d'], [[1, 7, 18, 12]])
        self.assertEqual(float(np.asarray(e['x']).ravel()[0]), 0)

    def test_options_objects(self):
        e = env("Gd=c2d(tf([1],[1 1]),0.1,"
                "c2dOptions('Method','tustin')); [n,d]=tfdata(Gd,'v');")
        c = 2 / 0.1
        np.testing.assert_allclose(
            e['n'], [[1 / (c + 1), 1 / (c + 1)]], atol=1e-12)
        np.testing.assert_allclose(
            e['d'], [[1, (1 - c) / (c + 1)]], atol=1e-12)
        e = env("[y,t]=step(tf([1],[1 1]),0:0.5:1,"
                "stepDataOptions('StepAmplitude',2)); x=y';")
        np.testing.assert_allclose(
            e['x'], [2 * (1 - np.exp(-np.arange(0, 1.01, 0.5)))],
            atol=1e-9)


class TestD11Stepinfo(unittest.TestCase):
    def test_peak_refined_closed_form(self):
        for wn, zeta in [(1, 0.1), (1.5, 0.05), (2, 0.5)]:
            wd = wn * math.sqrt(1 - zeta ** 2)
            os_ = math.exp(-math.pi * zeta
                           / math.sqrt(1 - zeta ** 2)) * 100
            src = (f"s=stepinfo(tf({wn ** 2},[1 {2 * zeta * wn} "
                   f"{wn ** 2}])); x=[s.Overshoot s.PeakTime];")
            np.testing.assert_allclose(
                val(src), [[os_, math.pi / wd]], atol=1e-3)

    def test_monotone_finite_peak_and_yfinal(self):
        e = env("s=stepinfo(tf([1],[1 1]));"
                "x=[s.Peak s.PeakTime s.Overshoot];")
        x = np.asarray(e['x'], float).ravel()
        self.assertTrue(np.isfinite(x[1]))
        self.assertLessEqual(x[0], 1)
        self.assertEqual(x[2], 0)
        e = env("s=stepinfo([0 0.5 0.9 1],0:1:3,1);"
                "x=[s.Peak s.SettlingTime];")
        np.testing.assert_allclose(e['x'], [[1, 2.8]], atol=1e-9)


class TestD12Gensig(unittest.TestCase):
    def test_square_pulse_documented(self):
        e = env("[u,t]=gensig('square',4,10,0.3);")
        u = np.asarray(e['u'], float).ravel()
        t = np.asarray(e['t'], float).ravel()
        self.assertEqual(u[0], 0)
        self.assertTrue(set(np.unique(u)) <= {0.0, 1.0})
        np.testing.assert_array_equal(
            u, (np.mod(t, 4) >= 2 - 1e-9).astype(float))
        e = env("[u,t]=gensig('pulse',4,10,0.1);")
        u = np.asarray(e['u'], float).ravel()
        self.assertEqual(int(np.sum(u != 0)), 3)
        e = env("[u,t]=gensig('pulse',1.7,4,0.25); x=u';")
        np.testing.assert_array_equal(
            val("[u,t]=gensig('pulse',1.7,4,0.25); x=u';"),
            [[1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1,
              0, 0]])


class TestD13Invalid(unittest.TestCase):
    def test_non_system_rejected_matrix_forms_kept(self):
        for src in ("x=pole(1);", "x=zero(1);", "x=dcgain(1);",
                    "x=order(1);", "x=isproper(1);"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)
        # documented matrix forms still work
        self.assertEqual(num("x=isstable([-1 0;0 -2]);"), 1)
        self.assertEqual(num("x=bandwidth(eye(3));"), 0)


if __name__ == '__main__':
    unittest.main()
