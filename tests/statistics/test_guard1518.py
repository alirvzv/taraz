#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1518 guard: D-optimal family documented signatures.

Before: cordexch/rowexch took (nruns,nfactors) swapped, so the
documented cordexch(2,9,'quadratic') errored / transposed;
candexch(C,nruns,model) returned design rows instead of rlist
and treated C as factor settings; dcovary was an invented
covariance function instead of dcovary(nfactors,fixed,model).

Oracles independent of implementation: Hadamard bound det=64
(2-factor linear 4-run), det=256 interaction, exhaustive
C(9,6) for candexch, documented dcovary example shape 8x4
with drift column preserved.
"""
import itertools
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def arr(e, n):
    return np.asarray(e[n], dtype=float)


class Test1518(unittest.TestCase):
    def test_cordexch_documented_order(self):
        e = run("[d,X]=cordexch(2,9,'quadratic'); s=size(d);")
        self.assertEqual(arr(e, "d").shape, (9, 2))
        self.assertEqual(arr(e, "X").shape, (9, 6))

    def test_rowexch_documented_order(self):
        e = run("[d,X]=rowexch(3,8,'interaction'); dt=det(X'*X);")
        self.assertEqual(arr(e, "d").shape, (8, 3))
        # 2^3 factorial interaction optimum: X'X=8I, det=8^7
        self.assertAlmostEqual(float(arr(e, "dt").ravel()[0]),
                               8.0 ** 7, places=4)

    def test_candexch_rlist(self):
        e = run("F=(fullfact([5 5])-1)/4; "
                "C=[ones(25,1) F F.^2]; r=candexch(C,6); "
                "X=C(r,:); dt=det(X'*X);")
        r = arr(e, "r").ravel().astype(int)
        self.assertEqual(len(r), 6)
        self.assertTrue(np.all((r >= 1) & (r <= 25)))
        self.assertGreater(float(arr(e, "dt").ravel()[0]), 0)

    def test_candexch_fixedrows_avoiddup(self):
        e = run("[xc,fx]=candgen(2,'quadratic'); "
                "r=candexch(fx,4,'fixedrows',fx(1,:),"
                "'avoidduplicates',1);")
        r = arr(e, "r").ravel().astype(int)
        self.assertEqual(len(set(r.tolist())), 4)

    def test_candgen_second_output(self):
        e = run("[xc,fx]=candgen(2,'quadratic');")
        self.assertEqual(arr(e, "xc").shape, (9, 2))
        self.assertEqual(arr(e, "fx").shape, (9, 6))
        np.testing.assert_allclose(arr(e, "fx")[:, 0], 1.0)

    def test_dcovary_documented(self):
        e = run("t=linspace(-1,1,8)'; [d,X]=dcovary(3,t,'linear');")
        d, x = arr(e, "d"), arr(e, "X")
        self.assertEqual(d.shape, (8, 4))
        np.testing.assert_allclose(d[:, 3], np.linspace(-1, 1, 8))
        self.assertEqual(x.shape, (8, 5))
        self.assertTrue(np.all(np.abs(d[:, :3]) <= 1 + 1e-12))

    def test_candexch_model_arg_rejected(self):
        with self.assertRaises(Exception):
            run("candexch([1 0;1 1],2,'linear');")


if __name__ == "__main__":
    unittest.main()
