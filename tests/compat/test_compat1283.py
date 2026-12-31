#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1283 guard: polystab, closing pinned defect D02 of the
signal filter-design vertical (step 1282, Lane 1 compat).

Witness: fuzz/vertical1282.py (seed 12821282) before/after:
353/354 green with the single mismatch polystab undefined ->
354/354.  Documented MATLAB semantics: roots with magnitude
greater than 1 reflect inside the unit circle to 1/conj(root);
roots on or inside the circle are unchanged; the result is the
row vector a(1)*poly(reflected roots), so the leading
coefficient is preserved.  See notes/compat/compat1283-fa.md.
"""
import unittest

import numpy as np

import mr


def num(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=complex)


class TestPolystab1283(unittest.TestCase):
    def test_witness_case(self):
        # roots 2 and 0.5 -> 0.5 and 0.5
        np.testing.assert_allclose(
            num("y=polystab([1 -2.5 1]);"), [[1, -1, 0.25]],
            atol=1e-12)

    def test_leading_coefficient_preserved(self):
        np.testing.assert_allclose(
            num("y=polystab([2 -5 2]);"), [[2, -2, 0.5]], atol=1e-12)
        np.testing.assert_allclose(
            num("y=polystab([-3 7.5 -3]);"), [[-3, 3, -0.75]],
            atol=1e-12)

    def test_already_stable_unchanged(self):
        np.testing.assert_allclose(
            num("y=polystab([1 0.5]);"), [[1, 0.5]], atol=1e-12)
        # roots on the unit circle stay put
        np.testing.assert_allclose(
            num("y=polystab([1 0 1]);"), [[1, 0, 1]], atol=1e-12)
        # a root at 0 (trailing zero coefficient) stays
        np.testing.assert_allclose(
            num("y=polystab([1 -0.5 0]);"), [[1, -0.5, 0]],
            atol=1e-12)
        # constant polynomial returns itself
        np.testing.assert_allclose(
            num("y=polystab(3);"), [[3]], atol=1e-12)

    def test_conjugate_pair_reflects_real(self):
        # roots 2i and -2i -> i/2 and -i/2; real in, real out
        y = num("y=polystab([1 0 4]);")
        np.testing.assert_allclose(y, [[1, 0, 0.25]], atol=1e-12)

    def test_complex_roots(self):
        # roots 1+i (|.|>1 -> (1+i)/2) and 0.5
        np.testing.assert_allclose(
            num("y=polystab([1 -(1.5+1i) (0.5+0.5i)]);"),
            [[1, -(1 + 0.5j), 0.25 + 0.25j]], atol=1e-12)
        # roots 2 and i -> 0.5 and i (unit root unchanged)
        np.testing.assert_allclose(
            num("y=polystab([1 -(2+1i) 2i]);"),
            [[1, -0.5 - 1j, 0.5j]], atol=1e-12)

    def test_column_input_row_output(self):
        y = num("y=polystab([1;-2.5;1]);")
        self.assertEqual(y.shape, (1, 3))
        np.testing.assert_allclose(y, [[1, -1, 0.25]], atol=1e-12)

    def test_all_roots_inside_after(self):
        # documented use: linear-phase FIR -> minimum phase
        y = num("h=fir1(25,0.4); y=max(abs(roots(polystab(h))));")
        self.assertLessEqual(float(y.ravel()[0].real), 1.0 + 1e-9)

    def test_errors(self):
        for src in ("y=polystab([1 2;3 4]);", "y=polystab();",
                    "y=polystab([1 2],[3]);", "y=polystab([1 NaN]);",
                    "y=polystab([]);"):
            with self.assertRaises(mr.EvalError, msg=src):
                num(src)


if __name__ == "__main__":
    unittest.main()
