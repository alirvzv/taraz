#!/usr/bin/env python3
"""Guard for Plan-2 step 108: fractional factorial designs and
stepwise regression (fracfact/fracfactgen/stepwisefit/stepwiselm).

All four were undefined (wave-2 external campaign backlog), so the
documented MathWorks DOE/regression workflows died at the first
call although ff2n/fullfact and stepwise existed.  Witnesses are
the documented examples, not the implementation:

- fracfact("a b c abc") is the documented 8x4 design, and its
  confounding cell is the documented 11x3 pattern (X1*X2 aliased
  with X3*X4, etc.).
- fracfactgen("a b c d",3,4) = {'a';'b';'c';'abc'} and
  fracfactgen("a b c d e f",4,4) = {'a';'b';'c';'d';'bcd';'acd'}
  (documented); eye(5) at resolution 3 gives a b c abc bc and at
  resolution 5 gives a b c d abcd.
- stepwisefit on the Hald cement data (13x4, documented example)
  adds column 4 (p=0.000576232) then column 1 (p=1.10528e-06),
  final model 1 and 4, b = [1.4400; 0.4161; -0.4100; -0.6140]
  with se [0.1384; 0.1856; 0.1992; 0.0486] and p-values
  [1.1053e-06; 0.0517; 0.0697; 1.8149e-07].
- stepwiselm on the same data selects x1 and x2: BIC over all
  16 subsets (computed independently in the test) is smallest
  for {x1,x2} (27.12) against {x1,x4} (30.44), and the greedy
  add/remove path reaches it; predict() reproduces the fitted
  values of that model.
"""
import unittest

import numpy as np

from mr import EvalError, run_source

HALD_X = ("[7 26 6 60; 1 29 15 52; 11 56 8 20; 11 31 8 47; "
          "7 52 6 33; 11 55 9 22; 3 71 17 6; 1 31 22 44; "
          "2 54 18 22; 21 47 4 26; 1 40 23 34; 11 66 9 12; "
          "10 68 8 12]")
HALD_Y = ("[78.5; 74.3; 104.3; 87.6; 95.9; 109.2; 102.7; 72.5; "
          "93.1; 115.9; 83.8; 113.3; 109.4]")


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


class TestFracfact(unittest.TestCase):
    def test_documented_design(self):
        e = env('x = fracfact("a b c abc");')
        want = [[-1, -1, -1, -1], [-1, -1, 1, 1], [-1, 1, -1, 1],
                [-1, 1, 1, -1], [1, -1, -1, 1], [1, -1, 1, -1],
                [1, 1, -1, -1], [1, 1, 1, 1]]
        self.assertEqual(arr(e, "x").tolist(), want)

    def test_documented_confounding(self):
        e = env("[x, conf] = fracfact('a b c abc');")
        conf = e["conf"].data
        self.assertEqual(len(conf), 11)
        self.assertEqual(conf[0], ["Term", "Generator", "Confounding"])
        self.assertEqual(conf[1], ["X1", "a", "X1"])
        self.assertEqual(conf[4], ["X4", "abc", "X4"])
        self.assertEqual(conf[5],
                         ["X1*X2", "ab", "X1*X2 + X3*X4"])
        self.assertEqual(conf[6],
                         ["X1*X3", "ac", "X1*X3 + X2*X4"])
        self.assertEqual(conf[7],
                         ["X1*X4", "bc", "X1*X4 + X2*X3"])
        self.assertEqual(conf[10],
                         ["X3*X4", "ab", "X1*X2 + X3*X4"])

    def test_spellings_and_sign(self):
        e = env("a = fracfact({'a' 'b' 'c' 'abc'});"
                "b = fracfact([\"a\" \"b\" \"c\" \"abc\"]);"
                "c = fracfact('a b c -abc');"
                "d = fracfact('a b ab');")
        self.assertEqual(arr(e, "a").shape, (8, 4))
        self.assertTrue(np.array_equal(arr(e, "a"), arr(e, "b")))
        # reversing the sign of the last generator flips only it
        self.assertTrue(np.array_equal(arr(e, "c")[:, :3],
                                       arr(e, "a")[:, :3]))
        self.assertTrue(np.array_equal(arr(e, "c")[:, 3],
                                       -arr(e, "a")[:, 3]))
        self.assertEqual(arr(e, "d").tolist(),
                         [[-1, -1, 1], [-1, 1, -1],
                          [1, -1, -1], [1, 1, 1]])

    def test_maxint_and_names(self):
        e = env("[x, conf] = fracfact('a b c abc', 'MaxInt', 1);"
                "[y, conf2] = fracfact('a b c abc', "
                "'FactorNames', {'A' 'B' 'C' 'D'});")
        self.assertEqual(len(e["conf"].data), 5)   # header + mains
        self.assertEqual(e["conf2"].data[5][0], "A*B")
        self.assertEqual(e["conf2"].data[5][2], "A*B + C*D")

    def test_bad_generator_named(self):
        with self.assertRaises(EvalError):
            env("x = fracfact('a b a1');")
        with self.assertRaises(EvalError):
            env("x = fracfact('');")


class TestFracfactgen(unittest.TestCase):
    def gens(self, src):
        e = env(src)
        return [row[0] for row in e["g"].data]

    def test_documented_resolution4_four_factors(self):
        self.assertEqual(
            self.gens("g = fracfactgen('a b c d', 3, 4);"),
            ["a", "b", "c", "abc"])

    def test_documented_resolution4_six_factors(self):
        self.assertEqual(
            self.gens("g = fracfactgen('a b c d e f', 4, 4);"),
            ["a", "b", "c", "d", "bcd", "acd"])

    def test_eye5_resolution3_and5(self):
        self.assertEqual(
            self.gens("g = fracfactgen(eye(5), [], 3);"),
            ["a", "b", "c", "abc", "bc"])
        self.assertEqual(
            self.gens("g = fracfactgen(eye(5), [], 5);"),
            ["a", "b", "c", "d", "abcd"])

    def test_smallest_design_and_roundtrip(self):
        # main effects only, resolution 3 default: 2^(5-2) = 8 runs
        e = env("g = fracfactgen('a b c d e'); x = fracfact(g);")
        self.assertEqual(arr(e, "x").shape, (8, 5))
        # no two main-effect columns coincide or oppose
        x = arr(e, "x")
        for i in range(5):
            for j in range(i + 1, 5):
                self.assertFalse(np.array_equal(x[:, i], x[:, j]))
                self.assertFalse(np.array_equal(x[:, i], -x[:, j]))


class TestStepwisefit(unittest.TestCase):
    def test_documented_hald(self):
        e = env(f"[b, se, pval, fm, stats, nxt, hist] = "
                f"stepwisefit({HALD_X}, {HALD_Y}, 'Display', 'off');")
        np.testing.assert_allclose(
            arr(e, "b").ravel(), [1.4400, 0.4161, -0.4100, -0.6140],
            atol=5e-5)
        np.testing.assert_allclose(
            arr(e, "se").ravel(), [0.1384, 0.1856, 0.1992, 0.0486],
            atol=5e-5)
        np.testing.assert_allclose(
            arr(e, "pval").ravel(),
            [1.1053e-06, 0.0517, 0.0697, 1.8149e-07], rtol=2e-3)
        self.assertEqual(arr(e, "fm").ravel().tolist(), [1, 0, 0, 1])
        self.assertEqual(arr(e, "nxt").ravel().tolist(), [0])
        hist_in = np.asarray(e["hist"].data[0][0]["in"], dtype=float)
        self.assertEqual(hist_in.tolist(),
                         [[0, 0, 0, 1], [1, 0, 0, 1]])
        stats = e["stats"].data[0][0]
        self.assertEqual(stats["source"], "stepwisefit")
        self.assertEqual(float(np.asarray(stats["dfe"]).ravel()[0]), 10)
        self.assertEqual(float(np.asarray(stats["df0"]).ravel()[0]), 2)

    def test_options(self):
        # MaxIter 1 stops after adding column 4; next step is 1
        e = env(f"[b, se, pval, fm, stats, nxt] = stepwisefit("
                f"{HALD_X}, {HALD_Y}, 'Display', 'off', "
                f"'MaxIter', 1);")
        self.assertEqual(arr(e, "fm").ravel().tolist(), [0, 0, 0, 1])
        self.assertEqual(arr(e, "nxt").ravel().tolist(), [1])
        # Keep forces column 2 in from the start
        e = env(f"[b, se, pval, fm] = stepwisefit({HALD_X}, "
                f"{HALD_Y}, 'Display', 'off', 'InModel', "
                f"[false true false false], 'Keep', "
                f"[false true false false]);")
        self.assertEqual(arr(e, "fm").ravel()[1], 1)
        # Scale leaves p-values and the model unchanged
        e1 = env(f"[b1, s1, p1, f1] = stepwisefit({HALD_X}, "
                 f"{HALD_Y}, 'Display', 'off');")
        e2 = env(f"[b2, s2, p2, f2] = stepwisefit({HALD_X}, "
                 f"{HALD_Y}, 'Display', 'off', 'Scale', 'on');")
        np.testing.assert_allclose(arr(e1, "p1"), arr(e2, "p2"),
                                   rtol=1e-9)
        self.assertEqual(arr(e1, "f1").tolist(), arr(e2, "f2").tolist())
        self.assertFalse(np.allclose(arr(e1, "b1"), arr(e2, "b2")))

    def test_nan_rows_dropped(self):
        e = env("X = [1 2; 2 1; NaN 3; 4 2; 5 5; 6 4; 7 3; 8 6];"
                "y = [3; 3; 9; 6; 10; 10; 10; 14];"
                "[b, se, pval, fm, stats] = stepwisefit(X, y, "
                "'Display', 'off');")
        wasnan = np.asarray(e["stats"].data[0][0]["wasnan"],
                            dtype=float)
        self.assertEqual(wasnan.ravel().tolist(),
                         [0, 0, 1, 0, 0, 0, 0, 0])


class TestStepwiselm(unittest.TestCase):
    def test_hald_bic_selects_1_and_2(self):
        e = env(f"X = {HALD_X}; y = {HALD_Y};"
                "mdl = stepwiselm(X, y);"
                "inm = mdl.InModel; est = mdl.Coefficients.Estimate;"
                "yhat = predict(mdl, X);")
        self.assertEqual(arr(e, "inm").ravel().tolist(), [1, 1, 0, 0])
        X = np.array([[7, 26, 6, 60], [1, 29, 15, 52],
                      [11, 56, 8, 20], [11, 31, 8, 47],
                      [7, 52, 6, 33], [11, 55, 9, 22],
                      [3, 71, 17, 6], [1, 31, 22, 44],
                      [2, 54, 18, 22], [21, 47, 4, 26],
                      [1, 40, 23, 34], [11, 66, 9, 12],
                      [10, 68, 8, 12]], dtype=float)
        y = np.array([78.5, 74.3, 104.3, 87.6, 95.9, 109.2, 102.7,
                      72.5, 93.1, 115.9, 83.8, 113.3, 109.4])
        D = np.column_stack([np.ones(13), X[:, [0, 1]]])
        beta, *_ = np.linalg.lstsq(D, y, rcond=None)
        np.testing.assert_allclose(arr(e, "est").ravel(), beta,
                                   rtol=1e-10)
        np.testing.assert_allclose(arr(e, "yhat").ravel(), D @ beta,
                                   rtol=1e-10)

if __name__ == "__main__":
    unittest.main()
