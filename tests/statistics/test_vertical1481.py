#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1481 guard: coxphfit depth.

Oracles independent of the implementation path: the GNU
Octave statistics coxphfit worked examples (censored fit and
Breslow-vs-Efron ties), frequency-as-replication, single
stratum and zero-start counting process collapsing to the
plain fit, the baseline shift exp(mean(X) b) by hand, the
residual identities csres + martres = event indicator and
weighted score residuals summing to zero, and the
likelihood-ratio p-value from a hand-computed null
log-likelihood with the df=1 erfc closed form.
"""
import math
import unittest

import numpy as np

import mr

X = "[2 0;5 1;3 0;8 1;4 0;7 1;6 0;9 1;5 0;10 1]"
T = "[4;6;8;11;13;16;18;21;25;30]"


def run(src):
    return mr.run_source(src).env


def col(env, name):
    return np.asarray(env[name], dtype=float).ravel()


class Test1481(unittest.TestCase):
    def test_octave_censored_example(self):
        # Gholam: مثال مستند Octave؛ b و logl چاپ‌شدهٔ آن.
        env = run(f"[b,logl,H,stats]=coxphfit({X},{T},"
                  "'Censoring',[0;0;1;0;0;1;0;0;1;0])")
        np.testing.assert_allclose(col(env, "b"),
                                   [-1.0423, 3.3745], atol=5e-5)
        self.assertAlmostEqual(float(col(env, "logl")[0]),
                               -7.6974, places=4)
        hazard = np.asarray(env["H"], dtype=float)
        self.assertEqual(hazard.shape, (8, 2))
        np.testing.assert_allclose(hazard[0], [4, 0.0])
        self.assertTrue(np.all(np.diff(hazard[:, 1]) > 0))

    def test_octave_ties_example(self):
        env = run(f"[bb,be]=deal(coxphfit({X},"
                  "[4;4;6;6;8;8;11;11;13;13],'Ties','breslow'),"
                  f"coxphfit({X},[4;4;6;6;8;8;11;11;13;13],"
                  "'Ties','efron'))")
        np.testing.assert_allclose(col(env, "bb"),
                                   [-1.0232, 3.9741], atol=5e-5)
        np.testing.assert_allclose(col(env, "be"),
                                   [-1.1267, 4.3931], atol=5e-5)

    def test_frequency_is_replication(self):
        env = run("[b1,l1]=coxphfit([0;1;0;1;1;0],"
                  "[1;2;3;4;5;6],'Frequency',[2;1;1;1;1;1]);"
                  "[b2,l2]=coxphfit([0;0;1;0;1;1;0],"
                  "[1;1;2;3;4;5;6])")
        np.testing.assert_allclose(col(env, "b1"), col(env, "b2"),
                                   atol=1e-10)
        self.assertAlmostEqual(float(col(env, "l1")[0]),
                               float(col(env, "l2")[0]), places=10)

    def test_strata_and_counting_process_collapse(self):
        env = run(f"[b1,l1]=coxphfit({X},{T});"
                  f"[b2,l2,H2]=coxphfit({X},{T},'Strata',"
                  "ones(10,1));"
                  f"[b3,l3]=coxphfit({X},[zeros(10,1) {T}])")
        np.testing.assert_allclose(col(env, "b2"), col(env, "b1"),
                                   atol=1e-10)
        np.testing.assert_allclose(col(env, "b3"), col(env, "b1"),
                                   atol=1e-10)
        hazard = np.asarray(env["H2"], dtype=float)
        self.assertEqual(hazard.shape[1], 3)
        np.testing.assert_allclose(hazard[:, 2], 1.0)

    def test_baseline_shift_by_hand(self):
        env = run(f"[b,l,H0]=coxphfit({X},{T},'Baseline',0);"
                  f"[b2,l2,Hm]=coxphfit({X},{T})")
        x = np.array([[2, 0], [5, 1], [3, 0], [8, 1], [4, 0],
                      [7, 1], [6, 0], [9, 1], [5, 0], [10, 1]],
                     dtype=float)
        ratio = math.exp(float(x.mean(axis=0) @ col(env, "b")))
        h0 = np.asarray(env["H0"], dtype=float)
        hm = np.asarray(env["Hm"], dtype=float)
        np.testing.assert_allclose(hm[:, 1], h0[:, 1] * ratio,
                                   rtol=1e-12)

    def test_residual_identities_and_lr(self):
        env = run("[b,logl,H,stats]=coxphfit([0;1;0;1;1;0;1;0],"
                  "[1;2;3;4;5;6;7;8],'Censoring',"
                  "[0;0;1;0;0;0;1;0])")
        st = env["stats"].data[0][0]
        event = np.array([1, 1, 0, 1, 1, 1, 0, 1], dtype=float)
        np.testing.assert_allclose(
            np.asarray(st["csres"]).ravel()
            + np.asarray(st["martres"]).ravel(), event,
            atol=1e-12)
        np.testing.assert_allclose(
            np.asarray(st["scores"]).sum(axis=0), [0.0],
            atol=1e-9)
        sch = np.asarray(st["schres"], dtype=float)
        self.assertTrue(np.isnan(sch[2, 0]))
        self.assertTrue(np.isnan(sch[6, 0]))
        # Null log-likelihood by hand (Breslow, beta = 0):
        # each event time contributes -log(risk set size).
        t = np.arange(1, 9, dtype=float)
        logl0 = sum(-math.log(float(np.sum(t >= ti)))
                    for ti in t[event == 1])
        lr = 2.0 * (float(col(env, "logl")[0]) - logl0)
        p_hand = math.erfc(math.sqrt(lr / 2.0))
        self.assertAlmostEqual(
            float(np.asarray(st["LikelihoodRatioTestP"])[0, 0]),
            p_hand, places=10)

    def test_nan_drop_init_options_constant(self):
        env = run("[b1,l1]=coxphfit([0;nan;1;1;0;1],"
                  "[5;3;8;2;6;4]);"
                  "[b2,l2]=coxphfit([0;1;1;0;1],[5;8;2;6;4])")
        np.testing.assert_allclose(col(env, "b1"), col(env, "b2"),
                                   atol=1e-10)
        env = run(f"[b,l]=coxphfit({X},{T},'Init',[0;0],"
                  "'Options',statset('MaxIter',50,'TolX',1e-8))")
        np.testing.assert_allclose(col(env, "b"),
                                   [-1.3886, 4.3814], atol=5e-5)
        env = run("[b,l,H,s]=coxphfit([ones(6,1) "
                  "[0;1;0;1;1;0]],[1;2;3;4;5;6])")
        self.assertEqual(float(col(env, "b")[0]), 0.0)

    def test_named_errors(self):
        for src in (
                f"coxphfit({X},{T},'Ties','exact')",
                f"coxphfit({X},{T},'Frequency',-ones(10,1))",
                f"coxphfit({X},{T},'Baseline',[1 2 3])",
                f"coxphfit({X},{T},'Strata',[1;2])",
                "coxphfit([0;1],[2 1;3 4])",
                f"coxphfit({X},{T},'Bogus',1)"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
