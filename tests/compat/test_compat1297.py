#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1297 guard (Lane 1, compatibility): polynomial defect
classes D01-D06 of fuzz1293 (notes/fuzz/fuzz1293-fa.md), 772
pinned mismatches.

Witness: fuzz/fuzz1293.py (seed 12931293), exact rerun
before/after: 5,469 cases, mismatches 836 -> 64, every D class
to zero (D01 240, D02 80, D03 120, D04 240, D05 70, D06 22 of
30); the remaining 64 are the oracle-uncertain O01 cases, never
counted as defects.  Green S01-S06 sections (3,625 cases)
stayed at zero mismatches.

Documented MATLAB semantics (MathWorks pages read by the fuzz
lane): polydiv since R2024a ([q,r]=polydiv(b,a), b=conv(a,q)+r,
length(a)>length(b) gives q=0 and r=b, r padded to length(b));
polyfit S.rsquared since R2024a (coefficient of determination)
and Normalize=tf since R2026b (true centres/scales by mean/std,
false returns mu=[0;1] in the raw basis), x/y single|double;
conv single in either operand gives single, otherwise inputs
convert to double, integer and logical included; polyder
coefficients single|double.

Oracles here are independent of mr.py: exact-rational long
division and normal equations with Fraction, exact integer
convolution products, and class/shape pins.  No MATLAB code was
copied; semantics are reconstructed from the documentation and
the differential fuzz oracle.
"""
import unittest
from fractions import Fraction

import numpy as np

import mr
from mr import EvalError


def val(src, var="y"):
    return mr.run_source(src).env[var]


def num(src):
    v = val(src)
    data = getattr(v, "data", v)
    if isinstance(data, memoryview):
        data = np.asarray(data)
    return np.asarray(data, dtype=float)


def cls(src):
    return str(val(src)).strip()


def vec(v):
    return "[" + " ".join(repr(x) for x in v) + "]"


def long_div(b, a):
    """Exact-rational documented polydiv/deconv oracle."""
    b = [Fraction(x) for x in b]
    a = [Fraction(x) for x in a]
    if len(a) > len(b):
        return [Fraction(0)], b
    r = b[:]
    q = []
    for i in range(len(b) - len(a) + 1):
        coef = r[i] / a[0]
        q.append(coef)
        for j in range(len(a)):
            r[i + j] -= coef * a[j]
    return q, r


def fit_exact(xs, ys, deg):
    """Exact-rational normal equations; returns (coef, rsquared)."""
    V = [[Fraction(x) ** (deg - j) for j in range(deg + 1)]
         for x in xs]
    A = [[sum(V[r][i] * V[r][j] for r in range(len(xs)))
          for j in range(deg + 1)] for i in range(deg + 1)]
    rhs = [sum(V[r][i] * Fraction(ys[r]) for r in range(len(xs)))
           for i in range(deg + 1)]
    n = deg + 1
    M = [row[:] + [rhs[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    coef = [M[i][n] / M[i][i] for i in range(n)]
    resid = [Fraction(ys[r]) - sum(coef[j] * V[r][j]
                                   for j in range(n))
             for r in range(len(xs))]
    mean = Fraction(sum(ys), len(ys))
    ss_tot = sum((Fraction(y) - mean) ** 2 for y in ys)
    r2 = 1 - sum(r * r for r in resid) / ss_tot
    return coef, r2


class TestPolydiv1297(unittest.TestCase):
    def test_documented_example(self):
        env = mr.run_source(
            "[q,r]=polydiv([2 7 4 9],[1 0 1]);").env
        np.testing.assert_array_equal(env["q"], [[2, 7]])
        np.testing.assert_array_equal(env["r"], [[0, 0, 2, 2]])

    def test_against_exact_oracle(self):
        cases = [([2, 7, 4, 9], [1, 0, 1]),
                 ([1, 0, -1], [1, -1]),
                 ([3, -2, 5, 1, -4], [2, 1]),
                 ([1, 2], [1, 0, 1]),          # divisor longer
                 ([5], [2]),                    # scalars
                 ([-4, -4, 1, 1], [2, -1, 1, -3]),
                 ([6, 0, 0, -6], [3, 3])]
        for b, a in cases:
            q, r = long_div(b, a)
            env = mr.run_source(
                f"[q,r]=polydiv({vec(b)},{vec(a)});").env
            np.testing.assert_allclose(
                env["q"], [[float(x) for x in q]], rtol=0, atol=1e-12)
            np.testing.assert_allclose(
                env["r"], [[float(x) for x in r]], rtol=0, atol=1e-12)
            if len(a) <= len(b):
                # identity b = conv(a, q) + r, checked in Taraz
                got = num(f"[q,r]=polydiv({vec(b)},{vec(a)});"
                          f" y=conv({vec(a)},q)+r;")
                np.testing.assert_allclose(got, [b], atol=1e-12)

    def test_registered_and_single(self):
        self.assertIn("polydiv", mr.BUILTINS)
        self.assertIn("polydiv", mr.BUILTIN_HELP)
        self.assertEqual(
            cls("y=class(polydiv(single([1 2 3]),single([1 1])));"),
            "single")
        self.assertEqual(num("y=exist('polydiv');")[0, 0], 5)

    def test_bad_input_is_eval_error(self):
        for src in ("y=polydiv([1 2]);",
                    "[q,r]=polydiv([1 2],[0 0]);",
                    "[q,r]=polydiv([1 2;3 4],[1 1]);"):
            with self.assertRaises(EvalError, msg=src):
                mr.run_source(src)


class TestPolyfitRsquaredNormalize1297(unittest.TestCase):
    def test_rsquared_against_exact_oracle(self):
        for xs, ys, deg in (([0, 1, 2, 3], [1, 2, 3, 5], 1),
                            ([3, 4, 5, 6, 7], [0, 0, 9, 8, 1], 0),
                            ([0, 1, 2, 3, 4], [2, -1, 4, 4, 9], 2),
                            ([1, 2, 3, 4, 5, 6], [5, 3, 8, 2, 7, 1], 3)):
            _, r2 = fit_exact(xs, ys, deg)
            got = num(f"[p,S]=polyfit({vec(xs)},{vec(ys)},{deg});"
                      " y=S.rsquared;")
            self.assertAlmostEqual(got[0, 0], float(r2), places=12)
        # documented spot value: 1 - 0.3/8.75
        got = num("[p,S]=polyfit([0 1 2 3],[1 2 3 5],1);"
                  " y=S.rsquared;")
        self.assertAlmostEqual(got[0, 0], 1 - 0.3 / 8.75, places=12)

    def test_rsquared_perfect_and_constant(self):
        got = num("[p,S]=polyfit([0 1 2 3],[1 3 7 13],2);"
                  " y=S.rsquared;")
        self.assertAlmostEqual(got[0, 0], 1.0, places=12)
        got = num("[p,S]=polyfit([0 1 2],[4 4 4],1); y=S.rsquared;")
        self.assertTrue(np.isnan(got[0, 0]))

    def test_normalize_false_raw_basis(self):
        xs, ys, deg = [4, 5, 6, 7], [3, 0, -6, 1], 1
        coef, _ = fit_exact(xs, ys, deg)
        env = mr.run_source(
            f"[p,S,mu]=polyfit({vec(xs)},{vec(ys)},{deg},"
            "Normalize=false);").env
        np.testing.assert_allclose(
            env["p"], [[float(x) for x in coef]], atol=1e-12)
        np.testing.assert_array_equal(env["mu"], [[0], [1]])
        # pair form and case-insensitive name agree
        env2 = mr.run_source(
            f"[p,S,mu]=polyfit({vec(xs)},{vec(ys)},{deg},"
            "'normalize',false);").env
        np.testing.assert_allclose(env2["p"], env["p"], atol=1e-12)

    def test_normalize_true_centred_basis(self):
        xs, ys = [0, 1, 2, 3], [1, 2, 3, 5]
        mean = sum(xs) / len(xs)
        std = (sum((x - mean) ** 2 for x in xs)
               / (len(xs) - 1)) ** 0.5
        env = mr.run_source(
            f"[p,S,mu]=polyfit({vec(xs)},{vec(ys)},1,"
            "Normalize=true);").env
        np.testing.assert_allclose(env["mu"], [[mean], [std]],
                                   atol=1e-12)
        # slope scales by std, intercept is mean(y) at the centre
        np.testing.assert_allclose(
            env["p"], [[1.3 * std, sum(ys) / len(ys)]], atol=1e-12)
        # true normalises even when only p is requested, and the
        # legacy three-output form is the same fit
        p_only = num(f"y=polyfit({vec(xs)},{vec(ys)},1,"
                     "Normalize=true);")
        np.testing.assert_allclose(p_only, env["p"], atol=1e-12)
        legacy = mr.run_source(
            f"[p,S,mu]=polyfit({vec(xs)},{vec(ys)},1);").env
        np.testing.assert_allclose(legacy["p"], env["p"], atol=1e-12)
        np.testing.assert_allclose(legacy["mu"], env["mu"],
                                   atol=1e-12)

    def test_normalize_bad_value_and_unknown_option(self):
        for src in ("y=polyfit([0 1 2],[1 3 7],1,Normalize=2);",
                    "y=polyfit([0 1 2],[1 3 7],1,Normalize='yes');",
                    "y=polyfit([0 1 2],[1 3 7],1,Foo=true);",
                    "y=polyfit([0 1 2],[1 3 7],1,Normalize);"):
            with self.assertRaises(EvalError, msg=src):
                mr.run_source(src)

    def test_weights_still_work_with_normalize(self):
        env = mr.run_source(
            "[p,S,mu]=polyfit([0 1 2 3],[1 2 3 5],1,"
            "[1 1 1 1],Normalize=false);").env
        np.testing.assert_allclose(env["p"], [[1.3, 0.8]],
                                   atol=1e-12)
        np.testing.assert_array_equal(env["mu"], [[0], [1]])


class TestConvInteger1297(unittest.TestCase):
    def test_integer_converts_to_double(self):
        cases = [("uint8", [200], [200]),
                 ("int8", [100, -100], [100]),
                 ("uint16", [60000, 1], [60000]),
                 ("int16", [30000], [-30000, 2]),
                 ("int32", [2000000000], [3]),
                 ("uint8", [125, 103], [79])]
        for name, u, v in cases:
            want = [0] * (len(u) + len(v) - 1)
            for i, x in enumerate(u):
                for j, y in enumerate(v):
                    want[i + j] += x * y
            got = num(f"y=conv({name}({vec(u)}),{name}({vec(v)}));")
            np.testing.assert_array_equal(
                got, [[float(x) for x in want]])
            self.assertEqual(
                cls(f"y=class(conv({name}({vec(u)}),"
                    f"{name}({vec(v)})));"), "double")
        self.assertEqual(num("y=conv(uint8(200),uint8(200));")[0, 0],
                         40000)

    def test_shapes_and_mixed_classes(self):
        np.testing.assert_array_equal(
            num("y=conv(uint8([1 2 3]),uint8([1 1]),'same');"),
            [[3, 5, 3]])
        np.testing.assert_array_equal(
            num("y=conv(uint8([1 2 3]),uint8([1 1]),'valid');"),
            [[3, 5]])
        self.assertEqual(
            cls("y=class(conv(int8([2]),[3.5]));"), "double")
        self.assertEqual(
            cls("y=class(conv(single([1 2]),uint8([3])));"),
            "single")
        np.testing.assert_array_equal(
            num("y=conv([true true],[1 1]);"), [[1, 2, 1]])


class TestSinglePreserved1297(unittest.TestCase):
    def test_family_keeps_single(self):
        for expr in ("polyder(single([1 2 3]))",
                     "polyder(single([1 2]),[1 1])",
                     "polyint(single([1 2]))",
                     "polyfit(single([0 1 2]),single([1 3 7]),2)",
                     "polyfit([0 1 2],single([1 3 7]),2)",
                     "polyfit(single([0 1 2]),[1 3 7],2)",
                     "deconv(single([1 2 3]),single([1 1]))",
                     "deconv([1 2 3],single([1 1]))",
                     "convn(single([1 2]),[1 1])",
                     "convn([1 2],single([1 1]))"):
            self.assertEqual(cls(f"y=class({expr});"), "single",
                             expr)

    def test_values_unchanged(self):
        np.testing.assert_array_equal(
            num("y=polyder(single([1 2 3]));"), [[2, 2]])
        np.testing.assert_array_equal(
            num("y=polyint(single([2 0]));"), [[1, 0, 0]])
        env = mr.run_source(
            "[q,r]=deconv(single([1 2 3]),single([1 1]));").env
        np.testing.assert_array_equal(env["q"], [[1, 1]])
        np.testing.assert_array_equal(env["r"], [[0, 0, 2]])
        np.testing.assert_array_equal(
            num("y=convn(single([1 2]),[1 1],'same');"), [[3, 2]])

    def test_mu_single_only_with_single_x(self):
        self.assertEqual(
            cls("[p,S,mu]=polyfit(single([0 1 2]),[1 3 7],2);"
                " y=class(mu);"), "single")
        self.assertEqual(
            cls("[p,S,mu]=polyfit([0 1 2],single([1 3 7]),2);"
                " y=class(mu);"), "double")


class TestCplxpairEmpty1297(unittest.TestCase):
    def test_empty_shapes_kept(self):
        for src, shape in (("y=size(cplxpair([]));", [[0, 0]]),
                           ("y=size(cplxpair(zeros(0,1)));",
                            [[0, 1]]),
                           ("y=size(cplxpair(zeros(1,0)));",
                            [[1, 0]]),
                           ("y=size(cplxpair(zeros(0,3)));",
                            [[0, 3]]),
                           ("y=size(cplxpair(zeros(3,0)));",
                            [[3, 0]])):
            np.testing.assert_array_equal(num(src), shape)
        self.assertEqual(num("y=isempty(cplxpair([]));")[0, 0], 1)

    def test_nonempty_unchanged(self):
        np.testing.assert_array_equal(
            np.asarray(val("y=cplxpair([3;2;1]);"), dtype=float),
            [[1], [2], [3]])
        got = val("y=cplxpair([1+1i;1-1i]);")
        np.testing.assert_array_equal(
            np.asarray(got, dtype=complex),
            [[1 - 1j], [1 + 1j]])


if __name__ == "__main__":
    unittest.main()
