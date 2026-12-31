#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 270 guard: optimization family.

Witness: fuzz270_scratch.py -- seeded differential fuzz
(seeds 270270/2718/42) vs scipy.optimize, exact enumeration and
MathWorks contracts.  TestOptimizationGreen pins exact behaviour
(including the 9 names D8 added); TestCoreDefects270 encodes
D1-D5 as expectedFailure.  D6/D7 are catalogued in ext_fuzz270.py
only (probable / not-a-defect).
"""
import math
import unittest

import numpy as np
from scipy import optimize as so

import mr


def val(src, var="x"):
    return np.asarray(mr.run_source(src).env[var], dtype=float)


def env_of(src):
    return mr.run_source(src).env


class TestOptimizationGreen(unittest.TestCase):
    def test_linprog_quadprog_exact(self):
        # documented default lb = 0 for linprog, -Inf for quadprog
        np.testing.assert_allclose(
            val("[x,f,ef]=linprog([-1;-1],[1 1],1);x=[x' f ef];"),
            [[1, 0, -1, 1]])
        np.testing.assert_allclose(
            val("[x,f,ef]=quadprog(2,2);x=[x f ef];"), [[-1, -1, 1]])
        np.testing.assert_allclose(
            val("[x,f,ef]=quadprog(0,-1);x=ef;"), [[-3]])
        np.testing.assert_allclose(
            val("[x,f,ef]=linprog([-1],[],[],[],[],[],[]);x=ef;"),
            [[-3]])
        # random LP vs scipy highs
        rng = np.random.default_rng(270)
        f = rng.normal(size=4)
        A = rng.normal(size=(5, 4))
        b = A @ rng.uniform(0, 2, 4) + rng.uniform(0, 2, 5)
        ref = so.linprog(f, A_ub=A, b_ub=b, bounds=[(0, None)] * 4,
                         method="highs")
        lit = lambda a: "[" + ";".join(
            " ".join(repr(float(v)) for v in row)
            for row in np.atleast_2d(a)) + "]"
        got = val(f"[x,fv,ef]=linprog({lit(f.reshape(-1,1))},"
                  f"{lit(A)},{lit(b.reshape(-1,1))});x=fv;")
        self.assertAlmostEqual(float(got[0, 0]), ref.fun, places=8)

    def test_integer_and_lsq_exact(self):
        np.testing.assert_allclose(
            val("[x,f,ef]=intlinprog([-3;-5],[1 2],"
                "[1 0;0 2;3 2],[4;12;18]);x=[x' f ef];"),
            [[2, 6, -36, 1]])
        np.testing.assert_allclose(
            val("[x,f,ef]=bintprog([-3;-2],[2 1],3);x=[x' f ef];"),
            [[1, 1, -5, 1]])
        # resnorm is the SQUARED norm, residual C*x-d, lambda KKT
        env = env_of("[x,rn,r,ef,o,lam]=lsqnonneg(eye(2),[3;-1]);")
        np.testing.assert_allclose(np.asarray(env["x"], dtype=float),
                                   [[3], [0]])
        np.testing.assert_allclose(np.asarray(env["rn"], dtype=float),
                                   [[1]])
        np.testing.assert_allclose(np.asarray(env["lam"], dtype=float),
                                   [[0], [1]])

    def test_unconstrained_and_root_exact(self):
        np.testing.assert_allclose(
            val("[x,f,ef]=fminunc(@(x)(x(1)-1)^2+(x(2)-2)^2,[0;0]);"
                "x=x';"), [[1, 2]], atol=1e-8)
        # row x0 shape preserved
        self.assertEqual(
            val("[x,f]=fminsearch(@(x)(x(1)-1)^2+(x(2)-2)^2,[0 0]);"
                ).shape, (1, 2))
        np.testing.assert_allclose(
            val("[x,f,ef]=fzero(@(x) x^2-2,[0 2]);x=x;"),
            [[math.sqrt(2)]], atol=1e-12)
        with self.assertRaises(Exception):
            env_of("[x,f,ef]=fzero(@(x) x^2+1,[0 2]);")
        np.testing.assert_allclose(
            val("[x,rn]=lsqcurvefit(@(x,xd) x*xd,0,[1 2 3],[2 4 6],"
                "0,1);x=x;"), [[1]], atol=1e-8)
        np.testing.assert_allclose(
            val("[x,f,mx,ef]=fminimax(@(x)[(x(1)-1)^2;(x(1)+1)^2],0);"
                "x=[x mx];"), [[0, 1]], atol=1e-8)

    def test_optimget(self):
        np.testing.assert_allclose(
            val("x=optimget(optimset('TolX',1e-9),'TolX',1e-4);"),
            [[1e-9]])
        np.testing.assert_allclose(
            val("x=optimget(optimset('TolX',1e-9),'tolx',1e-4);"),
            [[1e-9]])
        np.testing.assert_allclose(
            val("x=optimget(optimset(),'TolX',1e-4);"), [[1e-4]])
        env = env_of("x=optimget([],'Display','off');")
        self.assertEqual(env["x"], "off")

    def test_coneprog(self):
        # min x1 s.t. ||x|| <= 1  ->  (-1,0), fval -1
        np.testing.assert_allclose(
            val("[x,f,ef]=coneprog([1;0],"
                "secondordercone(eye(2),[0;0],[0;0],-1));"
                "x=[x' f ef];"), [[-1, 0, -1, 1]], atol=1e-8)
        # min x1+x2 s.t. ||x||<=1, x>=0 -> 0
        np.testing.assert_allclose(
            val("[x,f,ef]=coneprog([1;1],"
                "secondordercone(eye(2),[0;0],[0;0],-1),"
                "[],[],[],[],[0;0],[]);x=[x' f ef];"),
            [[0, 0, 0, 1]], atol=1e-8)
        # infeasible cone: ||x|| <= -1
        np.testing.assert_allclose(
            val("[x,f,ef]=coneprog([1;0],"
                "secondordercone(eye(2),[0;0],[0;0],1));x=ef;"),
            [[-2]])

    def test_fgoalattain(self):
        # min gamma: (x-1)^2<=gamma, (x+1)^2<=gamma -> x=0, gamma=1
        np.testing.assert_allclose(
            val("[x,f,g,ef]=fgoalattain(@(x)[(x(1)-1)^2;(x(1)+1)^2],"
                "0,[0;0],[1;1]);x=[x g ef];"), [[0, 1, 1]], atol=1e-8)
        # goals attainable with slack: x<=[1], -x<=1 -> gamma=-1
        np.testing.assert_allclose(
            val("[x,f,g,ef]=fgoalattain(@(x)[x(1);-x(1)],0,[1;1],[]);"
                "x=[x g ef];"), [[0, -1, 1]], atol=1e-8)

    def test_create_optim_problem(self):
        np.testing.assert_allclose(
            val("p=createOptimProblem('linprog','f',[-1;-1],"
                "'Aineq',[1 1],'bineq',1,'lb',[0;0]);"
                "[x,f,ef]=linprog(p);x=[x' f ef];"), [[1, 0, -1, 1]])
        np.testing.assert_allclose(
            val("p=createOptimProblem('quadprog','H',2,'f',2);"
                "[x,f,ef]=quadprog(p);x=[x f ef];"), [[-1, -1, 1]])
        with self.assertRaises(Exception):
            env_of("p=createOptimProblem('linprog','NoField',1);")
        with self.assertRaises(Exception):
            env_of("p=createOptimProblem('nosuchsolver');")

    def test_paretosearch_surrogateopt(self):
        env = env_of("[x,f,ef]=paretosearch(@(x)[x(1)^2,(x(1)-2)^2],"
                     "1,[],[],[],[],-5,5);")
        x = np.asarray(env["x"], dtype=float)
        f = np.asarray(env["f"], dtype=float)
        self.assertEqual(f.shape, (x.shape[0], 2))
        self.assertGreaterEqual(x.shape[0], 2)
        # Pareto set of (t^2,(t-2)^2) is t in [0,2]
        self.assertTrue(np.all(x >= -0.05) and np.all(x <= 2.05))
        np.testing.assert_allclose(
            val("[x,f,ef]=surrogateopt(@(x)(x(1)-1)^2+(x(2)+2)^2,"
                "[-5 -5],[5 5]);x=[x f ef];"),
            # step 1342: documented exitflag at the default
            # MaxFunctionEvaluations limit is 0, not 1
            [[1, -2, 0, 0]], atol=1e-6)

    def test_solver_objects(self):
        np.testing.assert_allclose(
            val("ms=MultiStart('Display','iter');x=ms.TolFun;"),
            [[1e-6]])
        np.testing.assert_allclose(
            val("gs=GlobalSearch('NumTrialPoints',2000);"
                "x=gs.NumTrialPoints;"), [[2000]])
        with self.assertRaises(Exception):
            env_of("ms=MultiStart('NoProperty',1);")


class TestCoreDefects270(unittest.TestCase):
    """D1-D5: documented behaviour an ext_fuzz module cannot fix."""

    def test_d1_fminbnd_reversed(self):
        with self.assertRaises(Exception):
            env_of("[x,f,ef]=fminbnd(@(x) x^2,2,-2);")

    def test_d2_specify_objective_gradient(self):
        env = env_of("o=optimoptions('fminunc',"
                     "'SpecifyObjectiveGradient',true);"
                     "x=o.SpecifyObjectiveGradient;")
        self.assertTrue(bool(np.asarray(env["x"]).ravel()[0]))

    def test_d3_fmincon_nonlcon_two_output(self):
        np.testing.assert_allclose(
            val("[x,f,ef]=fmincon(@(x)(x(1)-2)^2+(x(2)-2)^2,[0;0],"
                "[],[],[],[],[],[],"
                "@(x) deal(x(1)^2+x(2)^2-1,[]));x=f;"),
            [[2 * (2 - 1 / math.sqrt(2)) ** 2]], atol=1e-6)

    def test_d4_optimset_fminunc(self):
        np.testing.assert_allclose(
            val("o=optimset('fminunc');x=o.TolFun;"), [[1e-6]])

    def test_d5_optimoptions_modern_fields(self):
        np.testing.assert_allclose(
            val("o=optimoptions('fminunc');x=o.StepTolerance;"),
            [[1e-6]])


if __name__ == "__main__":
    unittest.main()
