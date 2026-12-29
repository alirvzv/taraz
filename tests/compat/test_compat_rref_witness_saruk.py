#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Exact-rational witness for rref, adopted from PR #21.

Credit: saruk-vedant (PR #21, issue #10). His rref implementation
was superseded by the step-996 batch on main and his files
collided add/add with the step-986 module of the same name, so
the PR closed unmerged; this witness test -- agreement with an
independent exact rational reference (Gauss-Jordan over
fractions.Fraction, sharing no code with the builtin) on 120
seeded random small integer matrices, rectangular and
rank-deficient included -- is adopted under this non-colliding
name with credit to him. The exact RREF is unique, so the
reference needs no pivoting rule in common with the
implementation. Three edges his full suite exposed in the
landed rref (sparse input returning dense, tol=-1 accepted,
rref(2, 1.5) returning 0) are recorded in BACKLOG-fa.md.
"""
import random
import unittest
from fractions import Fraction

import numpy as np

import mr
from mr import run_source


def env(src):
    return run_source(src).env


def literal(mat):
    rows = [" ".join(str(int(x)) for x in row) for row in mat]
    return "[" + "; ".join(rows) + "]"


def rational_rref(mat):
    """Exact RREF over the rationals; returns (rows, pivots)
    with rows as floats and pivots 1-based."""
    a = [[Fraction(x) for x in row] for row in mat]
    m = len(a)
    n = len(a[0]) if m else 0
    pivots = []
    i = 0
    for j in range(n):
        if i >= m:
            break
        k = next((r for r in range(i, m) if a[r][j] != 0), None)
        if k is None:
            continue
        a[i], a[k] = a[k], a[i]
        piv = a[i][j]
        a[i] = [x / piv for x in a[i]]
        for r in range(m):
            if r != i and a[r][j] != 0:
                factor = a[r][j]
                a[r] = [x - factor * y for x, y in zip(a[r], a[i])]
        pivots.append(j + 1)
        i += 1
    return [[float(x) for x in row] for row in a], pivots



class TestRrefRationalWitness(unittest.TestCase):
    def test_random_integer_matrices_match_rational(self):
        rng = random.Random(986)
        shapes = [(1, 1), (1, 4), (4, 1), (2, 3), (3, 2),
                  (4, 4), (5, 3), (3, 5), (4, 6), (6, 4)]
        cases = 0
        for m, n in shapes:
            for trial in range(12):
                mat = [[rng.randint(-3, 3) for _ in range(n)]
                       for _ in range(m)]
                if trial % 3 == 2 and m >= 3:
                    # rank-deficient by construction
                    mat[-1] = [x + 2 * y for x, y
                               in zip(mat[0], mat[1])]
                if trial % 4 == 3 and n >= 2:
                    mat = [row[:1] + [0] + row[2:] for row in mat]
                want_r, want_p = rational_rref(mat)
                e = env(f"[R, p] = rref({literal(mat)});")
                np.testing.assert_allclose(
                    e["R"], want_r, rtol=0, atol=1e-9,
                    err_msg=f"mat={mat}")
                self.assertEqual(
                    [int(x) for x in np.asarray(e["p"]).ravel()],
                    want_p, f"mat={mat}")
                cases += 1
        self.assertEqual(cases, 120)


if __name__ == "__main__":
    unittest.main()
