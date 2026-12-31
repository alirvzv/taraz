#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Batch-5 guard (issues #46, #48, #14, #12): polyval at Inf,
polyeig/mpoles, lscov weights, condest(A, t), ldl (indefinite,
'upper', 'vector'), sqrtm/funm extra outputs and funm's Jordan
derivative term, qr(A, B) solve form, lu sparse fifth output,
chol 'vector', balance [S, P, B], cholupdate [R, info],
lowpass/highpass/bandpass/pspectrum, figure property pairs."""
import unittest

import numpy as np

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


def arr(src, name="x"):
    return np.asarray(val(src, name), dtype=float)


class TestPolyvalInf(unittest.TestCase):
    def test_inf_limits(self):
        self.assertEqual(val("x = polyval([2], inf);").ravel()[0], 2)
        self.assertEqual(val("x = polyval([1 2 3], inf);").ravel()[0],
                         np.inf)
        self.assertEqual(val("x = polyval([0 0 5], -inf);").ravel()[0], 5)
        self.assertEqual(val("x = polyval([1 2 3], -inf);").ravel()[0],
                         np.inf)  # even degree
        self.assertEqual(val("x = polyval([2 1], -inf);").ravel()[0],
                         -np.inf)
        self.assertEqual(val("x = polyval([0 0], inf);").ravel()[0], 0)
        got = val("x = polyval([1 1], [inf 0 -inf]);").ravel()
        self.assertTrue(np.allclose(got, [np.inf, 1, -np.inf]))


class TestPolyeigMpoles(unittest.TestCase):
    def test_polyeig_single_output_is_eigenvalues(self):
        e = val("x = polyeig([1 0; 0 1], [-1 0; 0 -4]);").ravel()
        self.assertEqual(e.size, 2)
        np.testing.assert_allclose(np.sort(e.real), [0.25, 1.0])

    def test_mpoles(self):
        np.testing.assert_allclose(
            val("x = mpoles([-1; -1]);").ravel(), [-1, -1])
        np.testing.assert_allclose(
            val("x = mpoles([1; 2; 3]);").ravel(), [1, 2, 3])
        got = val("x = mpoles([1; 1.0000001; 2], 1e-5);").ravel()
        self.assertAlmostEqual(got[0], got[1], places=12)
        self.assertAlmostEqual(got[0], 1.00000005, places=12)
        self.assertEqual(got[2], 2)


class TestLscovCondest(unittest.TestCase):
    def test_lscov_vector_weights(self):
        # documented: minimises r' * diag(w) * r -> 303/905
        x = val("x = lscov([1; 2; 3], [1; 1; 1], [1; 1; 100]);")
        self.assertAlmostEqual(x.ravel()[0], 303 / 905, places=10)
        # weights form equals covariance form diag(1./w)
        a = val("x = lscov([1 0; 1 1; 1 2], [1; 2; 2], [1; 1; 4]);")
        b = val("x = lscov([1 0; 1 1; 1 2], [1; 2; 2], diag([1 1 1/4]));")
        np.testing.assert_allclose(a, b)

    def test_condest_t_argument(self):
        c1 = val("x = condest([2 1; 1 2]);").ravel()[0]
        c2 = val("x = condest([2 1; 1 2], 2);").ravel()[0]
        self.assertTrue(np.isfinite(c2) and c2 > 0)
        self.assertAlmostEqual(c1, c2)
        with self.assertRaises(mr.EvalError):
            mr.run_source("x = condest([2 1; 1 2], 0);")


class TestLdl(unittest.TestCase):
    A = "[0 1 2; 1 0 3; 2 3 0]"

    def test_indefinite_reconstruction(self):
        z = val(f"[L,D,P] = ldl({self.A}); A = {self.A};"
                "x = P'*A*P - L*D*L';")
        self.assertLess(np.max(np.abs(z)), 1e-10)

    def test_upper_form(self):
        z = val("[U,D,P] = ldl([0 1; 1 0], 'upper');"
                "A = [0 1; 1 0]; x = P'*A*P - U*D*U';")
        self.assertLess(np.max(np.abs(z)), 1e-10)

    def test_vector_form(self):
        z = val(f"[L,D,p] = ldl({self.A}, 'vector'); A = {self.A};"
                "x = A(p,p) - L*D*L';")
        self.assertLess(np.max(np.abs(z)), 1e-10)

    def test_spd(self):
        z = val("A = [4 1; 1 3]; [L,D,P] = ldl(A);"
                "x = P'*A*P - L*D*L';")
        self.assertLess(np.max(np.abs(z)), 1e-10)


class TestMatrixFunctions(unittest.TestCase):
    def test_sqrtm_extra_outputs(self):
        # Gholam (PR #50 merge): MATLAB semantics per the
        # step-1249 adjudication -- [X, residual] is the
        # two-output form and [X, alpha, condx] the
        # three-output one; the PR pin read alpha as the
        # residual. alpha = || |inv(X)| |X| ||_1 = 1 here.
        it = mr.run_source("[X,e] = sqrtm([4 0; 0 9]);")
        np.testing.assert_allclose(it.env["X"], [[2, 0], [0, 3]])
        self.assertLess(it.env["e"].ravel()[0], 1e-12)
        it = mr.run_source("[X,e,c] = sqrtm([4 0; 0 9]);")
        np.testing.assert_allclose(it.env["X"], [[2, 0], [0, 3]])
        self.assertAlmostEqual(it.env["e"].ravel()[0], 1.0)
        self.assertGreater(it.env["c"].ravel()[0], 0)

    def test_funm_jordan_derivative(self):
        y = arr("x = funm([1 1; 0 1], @sin);")
        np.testing.assert_allclose(
            y, [[np.sin(1), np.cos(1)], [0, np.sin(1)]], atol=1e-12)
        y = arr("x = funm([1 1; 0 1], @cos);")
        np.testing.assert_allclose(
            y, [[np.cos(1), -np.sin(1)], [0, np.cos(1)]], atol=1e-12)
        y = arr("x = funm([1 1; 0 1], @tan);")
        np.testing.assert_allclose(
            y, [[np.tan(1), 1 / np.cos(1) ** 2], [0, np.tan(1)]],
            atol=1e-9)

    def test_funm_extra_outputs_and_named_exp(self):
        it = mr.run_source("[F,a,c] = funm([4 0; 0 9], @sqrt);")
        np.testing.assert_allclose(it.env["F"], [[2, 0], [0, 3]])
        # Gholam (PR #50 merge): current MathWorks contract
        # (step-1249 adjudication) is [F, exitflag, output],
        # exitflag 0 = success; the PR pin expected the
        # retired alpha = 1 form.
        self.assertEqual(it.env["a"].ravel()[0], 0.0)
        self.assertIn("terms", it.env["c"].fields)
        y = arr("x = funm([0 1; 0 0], 'exp');")
        np.testing.assert_allclose(y, [[1, 1], [0, 1]])


class TestSparseForms(unittest.TestCase):
    def test_qr_solve_form(self):
        it = mr.run_source("[C,R] = qr(sparse([1 2; 3 4]), [1; 1]);"
                           "[Q,R2] = qr([1 2; 3 4]);")
        C = np.asarray(it.env["C"])
        Q = np.asarray(it.env["Q"])
        np.testing.assert_allclose(C, Q.T @ np.array([[1.0], [1.0]]))
        np.testing.assert_allclose(np.asarray(it.env["R"].full()
                                              if hasattr(it.env["R"], "full")
                                              else it.env["R"]),
                                   np.asarray(it.env["R2"]))

    def test_lu_sparse_five_outputs(self):
        it = mr.run_source("S = sparse([2 1; 4 3]);"
                           "[L,U,P,Q,R] = lu(S);")
        L = np.asarray(it.env["L"].full())
        U = np.asarray(it.env["U"].full())
        P = np.asarray(it.env["P"].full())
        Q = np.asarray(it.env["Q"].full())
        R = np.asarray(it.env["R"].full())
        A = np.array([[2.0, 1], [4, 3]])
        # Gholam (PR #50 merge): MATLAB sparse form is
        # P*(R\A)*Q = L*U with R the row-scaling diagonal
        # (step 1249); the PR pin assumed unscaled P*A*Q.
        np.testing.assert_allclose(
            P @ np.linalg.solve(R, A) @ Q, L @ U)
        np.testing.assert_allclose(np.diag(R), [2, 4])

    def test_chol_vector(self):
        it = mr.run_source(
            "[R,p,s] = chol(sparse([4 0; 0 9]), 'vector');")
        R = np.asarray(it.env["R"].full())
        np.testing.assert_allclose(R.T @ R, [[4, 0], [0, 9]])
        # Gholam (PR #50 merge): MATLAB [R, p, s] =
        # chol(S, 'vector') puts the failure flag in p and
        # the permutation vector in s (step 1249); the PR
        # pin had them swapped. 'vector' is sparse-only.
        self.assertEqual(it.env["p"].ravel()[0], 0)
        np.testing.assert_allclose(it.env["s"], [[1, 2]])
        with self.assertRaises(mr.EvalError):
            mr.run_source("[R,p] = chol([4 0; 0 9], 'vector');")


class TestBalanceCholupdate(unittest.TestCase):
    def test_balance_three_outputs(self):
        # Gholam (PR #50 merge): MATLAB [S, P, B] =
        # balance(A) gives scale vector S, permutation
        # vector P and balanced B = diag(1./S)*A(P,P)*
        # diag(S) (step 1249); the PR pin read S as the
        # balanced matrix and P/B as matrices.
        z = val("[S,P,B] = balance([1 1000; 0.001 2]);"
                "A = [1 1000; 0.001 2];"
                "x = B - diag(1./S)*A(P,P)*diag(S);")
        self.assertLess(np.max(np.abs(z)), 1e-8)
        # two-output form unchanged
        z2 = val("[T,B] = balance([1 1000; 0.001 2]);"
                 "A = [1 1000; 0.001 2]; x = T\\A*T - B;")
        self.assertLess(np.max(np.abs(z2)), 1e-8)

    def test_cholupdate_info(self):
        it = mr.run_source("[R1,info] = cholupdate(chol([4 0; 0 1]),"
                           " [1; 0], '+');")
        self.assertEqual(it.env["info"].ravel()[0], 0)
        R = np.array([[2.0, 0], [0, 1]])
        np.testing.assert_allclose(
            it.env["R1"].T @ it.env["R1"], R.T @ R + [[1, 0], [0, 0]])
        it = mr.run_source("R = chol([4 0; 0 1]);"
                           "[R1,info] = cholupdate(R, [3; 0], '-');")
        self.assertGreater(it.env["info"].ravel()[0], 0)
        np.testing.assert_allclose(it.env["R1"], it.env["R"])


class TestSignalOneliners(unittest.TestCase):
    @staticmethod
    def _amp(src, freq):
        it = mr.run_source(src)
        y = np.asarray(it.env["y"]).ravel()[500:1500]
        t = np.arange(500, 1500) / 1000.0
        return 2 * abs(np.mean(y * np.exp(-2j * np.pi * freq * t)))

    def test_lowpass_two_tone(self):
        src = ("fs = 1000; t = (0:1999)/fs;"
               "x = sin(2*pi*10*t) + sin(2*pi*100*t);"
               "y = lowpass(x, 20, fs);")
        self.assertAlmostEqual(self._amp(src, 10), 1.0, delta=0.05)
        self.assertLess(self._amp(src, 100), 0.01)  # >40 dB down

    def test_highpass_two_tone(self):
        src = ("fs = 1000; t = (0:1999)/fs;"
               "x = sin(2*pi*10*t) + sin(2*pi*100*t);"
               "y = highpass(x, 50, fs);")
        self.assertLess(self._amp(src, 10), 0.01)
        self.assertAlmostEqual(self._amp(src, 100), 1.0, delta=0.05)

    def test_bandpass_two_tone(self):
        src = ("fs = 1000; t = (0:3999)/fs;"
               "x = sin(2*pi*10*t) + sin(2*pi*50*t) + sin(2*pi*200*t);"
               "y = bandpass(x, [30 80], fs);")
        it = mr.run_source(src)
        y = np.asarray(it.env["y"]).ravel()[1000:3000]
        t = np.arange(1000, 3000) / 1000.0

        def amp(fr):
            return 2 * abs(np.mean(y * np.exp(-2j * np.pi * fr * t)))
        self.assertLess(amp(10), 0.01)
        self.assertAlmostEqual(amp(50), 1.0, delta=0.05)
        self.assertLess(amp(200), 0.01)

    def test_pspectrum_peak(self):
        it = mr.run_source(
            "[p,f] = pspectrum(sin(2*pi*0.1*(1:1024)), 1);")
        f = np.asarray(it.env["f"]).ravel()
        p = np.asarray(it.env["p"]).ravel()
        self.assertLess(abs(f[np.argmax(p)] - 0.1), 0.01)


class TestFigurePropsInv(unittest.TestCase):
    def test_figure_property_pairs(self):
        self.assertEqual(
            val("figure('Name', 'mine'); x = get(gcf, 'Name');"),
            "mine")
        self.assertEqual(
            val("figure('NumberTitle', 'off');"
                "x = get(gcf, 'NumberTitle');"), "off")
        z = arr("figure('Position', [10 20 300 400]);"
                "x = get(gcf, 'Position');")
        np.testing.assert_allclose(z, [[10, 20, 300, 400]])
        with self.assertRaises(mr.EvalError):
            mr.run_source("figure('BogusProp', 1);")

    def test_inv_nan_all_nan(self):
        z = val("x = inv([NaN 0; 0 1]);", "x")
        self.assertTrue(np.all(np.isnan(np.asarray(z, dtype=float))))


if __name__ == "__main__":
    unittest.main()
