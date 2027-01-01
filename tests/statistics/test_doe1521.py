#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1521 lane 3 guard: daugment (D-optimal augmentation).

Before: daugment was undefined although cordexch/rowexch/
candexch/dcovary existed. Oracles are independent of the
implementation: exhaustive search over the level grid for
the documented 6+3 linear example and a 6+3 quadratic case,
the documented 8+8 four-factor interactions example whose
augmented design is orthogonal (X'*X = 16*I, det = 16^11),
and a random-augmentation comparison.
"""
import itertools
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def arr(e, n):
    return np.asarray(e[n], dtype=float)


def model_matrix(design, kind):
    n = design.shape[1]
    terms = [tuple([0] * n)]
    terms += [tuple(1 if j == i else 0 for j in range(n))
              for i in range(n)]
    if kind in ("i", "q"):
        terms += [tuple(1 if j in (a, b) else 0
                        for j in range(n))
                  for a, b in itertools.combinations(range(n), 2)]
    if kind in ("q", "p"):
        terms += [tuple(2 if j == i else 0 for j in range(n))
                  for i in range(n)]
    cols = []
    for t in terms:
        c = np.ones(len(design))
        for i, ex in enumerate(t):
            if ex:
                c = c * design[:, i] ** ex
        cols.append(c)
    return np.column_stack(cols)


def logdet(design, kind):
    x = model_matrix(design, kind)
    sign, ld = np.linalg.slogdet(x.T @ x)
    return ld if sign > 0 else -np.inf


class Test1521Daugment(unittest.TestCase):
    def test_documented_linear_example_exhaustive(self):
        # MathWorks example: 6-run 2-factor design + 3 runs.
        start = np.array([[-1, -1], [1, -1], [-1, 1],
                          [1, 1], [1, -1], [-1, -1]], float)
        e = run("d=[-1 -1;1 -1;-1 1;1 1;1 -1;-1 -1];"
                "[d2,X]=daugment(d,3);")
        d2, x = arr(e, "d2"), arr(e, "X")
        self.assertEqual(d2.shape, (9, 2))
        np.testing.assert_allclose(d2[:6], start)  # preserved
        self.assertEqual(x.shape, (9, 3))
        np.testing.assert_allclose(
            x, model_matrix(d2, "l"))
        corners = list(itertools.product([-1.0, 1.0], repeat=2))
        best = max(logdet(np.vstack([start, np.array(c)]), "l")
                   for c in itertools.product(corners, repeat=3))
        self.assertAlmostEqual(logdet(d2, "l"), best, places=9)
        self.assertAlmostEqual(np.exp(best), 704.0, places=6)

    def test_documented_interactions_orthogonal(self):
        # MathWorks example: 8-run 4-factor main-effects design
        # + 8 runs for interactions -> X'*X = 16*I (11 terms).
        start = np.array(
            [[1, -1, -1, 1], [1, -1, -1, -1], [-1, -1, 1, 1],
             [1, 1, 1, -1], [-1, 1, -1, 1], [-1, 1, -1, -1],
             [1, 1, 1, 1], [-1, -1, 1, -1]], float)
        src = ("d=[" + ";".join(
            " ".join(str(int(v)) for v in row) for row in start)
            + "]; [d2,X]=daugment(d,8,'interactions');")
        e = run(src)
        d2, x = arr(e, "d2"), arr(e, "X")
        self.assertEqual(d2.shape, (16, 4))
        np.testing.assert_allclose(d2[:8], start)
        self.assertEqual(x.shape, (16, 11))
        np.testing.assert_allclose(x.T @ x, 16.0 * np.eye(11),
                                   atol=1e-9)
        # beats every one of 200 random augmentations
        rng = np.random.RandomState(0)
        rand_best = max(
            logdet(np.vstack(
                [start, rng.choice([-1.0, 1.0], (8, 4))]), "i")
            for _ in range(200))
        self.assertGreater(logdet(d2, "i"), rand_best)

    def test_quadratic_exhaustive(self):
        start = np.array([[-1, -1], [1, -1], [-1, 1], [1, 1],
                          [-1, 0], [0, -1]], float)
        e = run("d=[-1 -1;1 -1;-1 1;1 1;-1 0;0 -1];"
                "[d2,X]=daugment(d,3,'quadratic');")
        d2, x = arr(e, "d2"), arr(e, "X")
        self.assertEqual(d2.shape, (9, 2))
        np.testing.assert_allclose(d2[:6], start)
        self.assertEqual(x.shape, (9, 6))
        # default NumLevels=3 for quadratic: levels in {-1,0,1}
        self.assertTrue(np.all(np.isin(d2[6:], [-1.0, 0.0, 1.0])))
        cand = list(itertools.product([-1.0, 0.0, 1.0], repeat=2))
        best = max(logdet(np.vstack([start, np.array(c)]), "q")
                   for c in itertools.product(cand, repeat=3))
        self.assertAlmostEqual(logdet(d2, "q"), best, places=9)

    def test_term_matrix_and_zero_runs(self):
        e = run("d=[-1 -1;1 -1;-1 1;1 1];"
                "[d2,X]=daugment(d,2,[0 0;1 0;0 1;1 1]);"
                "[d0,X0]=daugment(d,0);")
        self.assertEqual(arr(e, "d2").shape, (6, 2))
        self.assertEqual(arr(e, "X").shape, (6, 4))
        np.testing.assert_allclose(arr(e, "d0"),
                                   [[-1, -1], [1, -1],
                                    [-1, 1], [1, 1]])
        self.assertEqual(arr(e, "X0").shape, (4, 3))

    def test_options_bounds_levels_categorical(self):
        e = run("d=[0 0;2 0;0 1;2 1];"
                "d2=daugment(d,2,'bounds',[0 0;2 1],"
                "'numlevels',3);")
        d2 = arr(e, "d2")
        self.assertEqual(d2.shape, (6, 2))
        self.assertTrue(np.all(np.isin(d2[4:, 0], [0.0, 1.0, 2.0])))
        self.assertTrue(np.all(np.isin(d2[4:, 1],
                                       [0.0, 0.5, 1.0])))
        # cell bounds fix allowable values, NumLevels ignored
        e = run("d=[0 0;2 0;0 1;2 1];"
                "d2=daugment(d,2,'Bounds',{[0 2],[0 1]});")
        d2 = arr(e, "d2")
        self.assertTrue(np.all(np.isin(d2[4:, 0], [0.0, 2.0])))
        # categorical factor gets levels 1 and 2 by default
        e = run("d=[-1 1;1 1;-1 2;1 2];"
                "d2=daugment(d,2,'CategoricalVariables',2);")
        d2 = arr(e, "d2")
        self.assertTrue(np.all(np.isin(d2[4:, 1], [1.0, 2.0])))

    def test_avoid_duplicates_and_exclude(self):
        # only 4 corners exist; 6 added rows must gain levels
        e = run("d=[-1 -1;1 -1;-1 1;1 1];"
                "d2=daugment(d,6,'AvoidDuplicates',true);")
        d2 = arr(e, "d2")
        self.assertEqual(d2.shape, (10, 2))
        self.assertEqual(len({tuple(r) for r in d2[4:]}), 6)
        e = run("d=[-1 -1;1 -1;-1 1;1 1];"
                "d2=daugment(d,3,'ExcludeFcn',"
                "@(S) S(:,1)>0 & S(:,2)>0);")
        d2 = arr(e, "d2")
        self.assertFalse(np.any((d2[4:, 0] > 0)
                                & (d2[4:, 1] > 0)))

    def test_initial_design_and_legacy_names(self):
        e = run("d=[-1 -1;-1 0;0 1;1 1;1 -1;-1 1];"
                "[d2,X]=daugment(d,3,'init',[-1 0;0 1;-1 1],"
                "'tries',2,'maxiter',50,'display','off');")
        self.assertEqual(arr(e, "d2").shape, (9, 2))
        self.assertEqual(arr(e, "X").shape, (9, 3))

    def test_errors(self):
        for src in ("daugment([-1 -1;1 1],-1);",
                    "daugment([-1 -1;1 1],1.5);",
                    "daugment([-1 -1;1 1],2,'cubic');",
                    "daugment([-1 -1;1 1],2,'bogus',1);",
                    "daugment([-1 -1;1 1],2,'bounds',[1 1;-1 -1]);",
                    "daugment([-1 -1;1 1],2,'numlevels',1);",
                    # 2+1 runs < 6 quadratic terms
                    "daugment([-1 -1;1 1],1,'quadratic');"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
