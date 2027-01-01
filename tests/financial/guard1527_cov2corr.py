#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1527 guard: documented MATLAB Financial Toolbox cov2corr.

Oracle: the documented MathWorks example
ExpCovariance=[0.25 -0.5; -0.5 4.0] -> ExpSigma=[0.5 2.0],
ExpCorrC=[1 -0.5; -0.5 1], plus hand arithmetic from the two
documented formulas ExpSigma(i)=sqrt(C(i,i)) and
ExpCorrC(i,j)=C(i,j)/(ExpSigma(i)*ExpSigma(j)):
- C=[4 1;1 9]: sigma=[2 3], corr off-diagonal 1/(2*3)=1/6.
- C=diag([1 4 9]) (uncorrelated): sigma=[1 2 3], corr=I.
- Perfect correlation C=[4 6;6 9] (sigma 2,3; 6=2*3): corr all 1;
  perfect anti-correlation C=[4 -6;-6 9]: corr=[1 -1;-1 1].
- Round trip by hand: sigma=[2 3], corr=[1 0.5;0.5 1] rebuilds
  C(i,j)=sigma(i)*sigma(j)*corr(i,j)=[4 3;3 9], so cov2corr of
  [4 3;3 9] must return exactly that sigma and corr.
- Scalar C=[16]: sigma=[4], corr=[1].
Labelled assumptions (not documented examples): single output
returns ExpSigma; zero variance gives NaN by the formula (0/0);
negative diagonal / non-square / text input are named errors.
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


class Test1527(unittest.TestCase):
    def test_documented_example(self):
        env = run("[s,r]=cov2corr([0.25 -0.5; -0.5 4.0])")
        self.assertEqual(env["s"].shape, (1, 2))
        self.assertTrue(np.array_equal(env["s"], [[0.5, 2.0]]))
        self.assertEqual(env["r"].shape, (2, 2))
        self.assertTrue(np.array_equal(
            env["r"], [[1.0, -0.5], [-0.5, 1.0]]))

    def test_hand_oracle(self):
        env = run("[s,r]=cov2corr([4 1;1 9])")
        self.assertTrue(np.array_equal(env["s"], [[2.0, 3.0]]))
        self.assertTrue(np.allclose(
            env["r"], [[1.0, 1.0 / 6.0], [1.0 / 6.0, 1.0]],
            rtol=0, atol=1e-15))
        # Gholam: ناهمبسته یعنی ماتریس همبستگی همانی
        env = run("[s,r]=cov2corr(diag([1 4 9]))")
        self.assertTrue(np.array_equal(env["s"], [[1.0, 2.0, 3.0]]))
        self.assertTrue(np.array_equal(env["r"], np.eye(3)))
        # Gholam: همبستگی کامل و پادهمبستگی کامل، دو سر بازهٔ مستند
        env = run("[s,r]=cov2corr([4 6;6 9]);"
                  "[s2,r2]=cov2corr([4 -6;-6 9])")
        self.assertTrue(np.array_equal(env["r"], np.ones((2, 2))))
        self.assertTrue(np.array_equal(
            env["r2"], [[1.0, -1.0], [-1.0, 1.0]]))
        # Gholam: رفت‌وبرگشت دستی؛ C از sigma و corr ساخته شده
        env = run("[s,r]=cov2corr([4 3;3 9])")
        self.assertTrue(np.array_equal(env["s"], [[2.0, 3.0]]))
        self.assertTrue(np.array_equal(
            env["r"], [[1.0, 0.5], [0.5, 1.0]]))
        env = run("[s,r]=cov2corr(16)")
        self.assertTrue(np.array_equal(env["s"], [[4.0]]))
        self.assertTrue(np.array_equal(env["r"], [[1.0]]))

    def test_single_output_is_sigma_labelled_assumption(self):
        env = run("s=cov2corr([0.25 -0.5; -0.5 4.0])")
        self.assertTrue(np.array_equal(env["s"], [[0.5, 2.0]]))

    def test_zero_variance_nan_by_formula(self):
        # Gholam: فرض برچسب‌دار؛ واریانس صفر طبق فرمول مستند
        # 0/0 می‌سازد، پس سطر و ستونش NaN است و بقیه سالم می‌ماند
        env = run("[s,r]=cov2corr([0 0;0 9])")
        self.assertTrue(np.array_equal(env["s"], [[0.0, 3.0]]))
        self.assertTrue(np.isnan(env["r"][0, 0]))
        self.assertTrue(np.isnan(env["r"][0, 1]))
        self.assertTrue(np.isnan(env["r"][1, 0]))
        self.assertEqual(env["r"][1, 1], 1.0)

    def test_errors(self):
        for src in ("[s,r]=cov2corr([1 2 3;4 5 6])",
                    "[s,r]=cov2corr([-4 0;0 9])",
                    "[s,r]=cov2corr('abc')",
                    "[s,r]=cov2corr([4 1;1 9],[1 2])",
                    "[s,r]=cov2corr()"):
            with self.assertRaises(Exception, msg=src) as cm:
                run(src)
            self.assertIn("cov2corr", str(cm.exception), src)

    def test_help_registered(self):
        self.assertIn("cov2corr", mr.BUILTINS)
        self.assertIn("cov2corr", mr.BUILTIN_HELP["cov2corr"])


if __name__ == "__main__":
    unittest.main()
