#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1520 guard: lhsdesign documented 'criterion' and
'iterations' name-values (mr.py _lhsdesign_builtin).

Witness before: lhsdesign(10,2,'criterion','maximin') and
lhsdesign(10,2,'iterations',20) both errored "unknown option"
although MathWorks documents 'Criterion' maximin (default) /
correlation / none and 'Iterations' (default 5), with
'correlation' always discrete as if 'Smooth' were 'off'.
After: rng(1) lhsdesign(10,4,'criterion','correlation') sum of
squared between-column correlations 0.00669 (documented example
shape, their RNG gives 0.0102); rng(7) maximin minimum distance
0.10145 ('none') -> 0.44644 at 20 iterations. More iterations
with the same seed never worsen the criterion (within-column
swaps accepted only on improvement)."""
import unittest

import numpy as np

import mr


def run(code):
    return mr.run_source(code).env["X"]


def mindist(X):
    d = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(2))
    np.fill_diagonal(d, np.inf)
    return float(d.min())


def corsq(X):
    C = np.corrcoef(X, rowvar=False)
    return float(((C ** 2).sum() - X.shape[1]) / 2)


def assert_strata(case, X):
    n, p = X.shape
    case.assertTrue(np.all((X > 0) & (X < 1)))
    for j in range(p):
        case.assertEqual(
            sorted(np.floor(X[:, j] * n).astype(int)),
            list(range(n)))


class Test1520Lhsdesign(unittest.TestCase):
    def test_documented_forms_run(self):
        for crit in ("maximin", "correlation", "none"):
            X = run("rng(1); X=lhsdesign(10,4,'criterion','%s',"
                    "'iterations',20)" % crit)
            self.assertEqual(X.shape, (10, 4))
            assert_strata(self, X)

    def test_correlation_is_discrete_and_low(self):
        X = run("rng(1); X=lhsdesign(10,4,'Criterion',"
                "'correlation')")
        # Discrete: stratum midpoints even though smooth is on.
        self.assertTrue(np.allclose(X * 10 % 1, 0.5))
        self.assertLess(corsq(X), 0.02)
        # Explicit smooth 'on' cannot undo the documented rule.
        Y = run("rng(1); X=lhsdesign(10,4,'smooth','on',"
                "'criterion','correlation')")
        self.assertTrue(np.allclose(Y * 10 % 1, 0.5))

    def test_maximin_beats_none(self):
        none = run("rng(7); X=lhsdesign(12,3,'criterion','none')")
        best = run("rng(7); X=lhsdesign(12,3,'criterion',"
                   "'maximin','iterations',20)")
        self.assertGreater(mindist(best), 3 * mindist(none))

    def test_more_iterations_never_worse(self):
        vals = [mindist(run(
            "rng(7); X=lhsdesign(12,3,'criterion','maximin',"
            "'iterations',%d)" % k)) for k in (1, 5, 20)]
        self.assertEqual(vals, sorted(vals))
        vals = [corsq(run(
            "rng(7); X=lhsdesign(12,3,'criterion','correlation',"
            "'iterations',%d)" % k)) for k in (1, 5, 20)]
        self.assertEqual(vals, sorted(vals, reverse=True))

    def test_defaults_are_maximin_five(self):
        a = run("rng(3); X=lhsdesign(10,3)")
        b = run("rng(3); X=lhsdesign(10,3,'criterion','maximin',"
                "'iterations',5)")
        self.assertTrue(np.array_equal(a, b))

    def test_none_ignores_iterations(self):
        a = run("rng(3); X=lhsdesign(10,3,'criterion','none',"
                "'iterations',100)")
        b = run("rng(3); X=lhsdesign(10,3,'criterion','none')")
        self.assertTrue(np.array_equal(a, b))

    def test_smooth_off_midpoints(self):
        X = run("rng(2); X=lhsdesign(8,2,'smooth','off',"
                "'criterion','none')")
        self.assertTrue(np.allclose(X * 8 % 1, 0.5))
        assert_strata(self, X)

    def test_reproducible_under_rng(self):
        a = run("rng(42); X=lhsdesign(10,3,'criterion',"
                "'correlation','iterations',10)")
        b = run("rng(42); X=lhsdesign(10,3,'criterion',"
                "'correlation','iterations',10)")
        self.assertTrue(np.array_equal(a, b))

    def test_edges(self):
        self.assertEqual(run("rng(1); X=lhsdesign(1,3)").shape,
                         (1, 3))
        X = run("rng(1); X=lhsdesign(5,1,'criterion',"
                "'correlation')")
        self.assertEqual(sorted(X.ravel().round(6)),
                         [0.1, 0.3, 0.5, 0.7, 0.9])

    def test_invalid_options_error(self):
        for bad in ("lhsdesign(10,2,'criterion','bogus')",
                    "lhsdesign(10,2,'iterations',0)",
                    "lhsdesign(10,2,'iterations',2.5)",
                    "lhsdesign(10,2,'iterations',-3)",
                    "lhsdesign(10,2,'smooth','maybe')",
                    "lhsdesign(0,2)",
                    "lhsdesign(10,2,'bogus',1)"):
            with self.assertRaises(Exception, msg=bad):
                run("rng(1); X=" + bad)


if __name__ == "__main__":
    unittest.main()
