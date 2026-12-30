#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1120 guard: optimization solvers, first fuzz pass.

Witness: fuzz/fuzz1120.py (seed 11201120) -- 5,661 cases, 17,209
compared elements, 463 mismatches in 17 defect classes D01-D17;
everything else 0 mismatches, including random diagonal/rotated
quadratics in fminunc/fminsearch, fminbnd vs SciPy minimize_scalar,
fmincon box/A/equality/nonlcon and lambda, linprog/quadprog vs
HiGHS/active-set enumeration/SLSQP, intlinprog vs brute force,
lsqnonlin/lsqlin/lsqnonneg/lsqcurvefit vs SciPy least-squares,
fzero known roots, ga/particleswarm/simulannealbnd/patternsearch/
surrogateopt near-optimality, paretosearch front, bayesopt result
object, fminimax/fgoalattain analytic optima, problem-struct form.
Oracle: SciPy.optimize, brute-force/active-set enumeration, analytic
optima, and documented MATLAB semantics (MathWorks linprog/
intlinprog/lsqnonlin/fminimax/fgoalattain/coneprog/ga/optimset/
optimoptions pages, read live this run).
Not asserted: iteration/funcCount counts, algorithm/message strings,
Display text, stochastic trajectories, gradient-supplying objective
forms, OutputFcn/PlotFcn, UseParallel, single precision.

TestOptimGreen1120 pins correct behaviour.
TestOptimDefects1120 pins D01-D17 as expectedFailure:
  D01 fminunc rejects matrix x0 (fminsearch/fsolve/lsqnonlin accept).
  D02 fmincon unbounded returns exitflag 2 and huge x, not -3.
  D03 linprog/intlinprog empty lb treated as lb=0, not no bound.
      Heaviest class.
  D04 linprog sparse f rejected.
  D05 linprog 9-argument (x0, options) form rejected.
  D06 ga options as 10th argument errors.
  D07 simulannealbnd rejects its own optimoptions object.
  D08 patternsearch rejects its own optimoptions object.
  D09 gamultiobj options as 9th argument read as nonlcon.
  D10 fseminf calls seminfcon expecting 4 outputs for ntheta=1.
  D11 coneprog 9-argument form ignores bounds (fval ~ -1e30).
  D12 inconsistent bounds (lb>ub) error instead of exitflag -2.
  D13 optimset with no arguments undefined.
  D14 optimoptions('fminbnd','Algorithm','sqp') accepted.
  D15 documented optimoptions names missing (21 of 38 probed).
  D16 missing functions: multistart/globalsearch/optimvar/optimproblem.
  D17 fsolve fails/inaccurate on 2 of 200 random linear systems.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def flat(src, var="y"):
    return np.asarray(val(src, var), dtype=float).ravel()


class TestOptimGreen1120(unittest.TestCase):
    def test_unconstrained_and_bounded(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=fminunc(@(x)sum((x-[1;2]).^2),[0;0]); y=[x;f;e];"),
            [1, 2, 0, 1], atol=1e-8))
        self.assertTrue(np.allclose(
            flat("[x,f,e]=fminsearch(@(x)(x-2)^2,0); y=[x;e];"),
            [2, 1], atol=1e-3))
        self.assertTrue(np.allclose(
            flat("[x,f,e]=fminbnd(@(x)(x-2)^2,0,5); y=[x;e];"),
            [2, 1], atol=1e-3))
        self.assertTrue(np.allclose(
            flat("[x,f,e,o,g,h]=fminunc(@(x)3*(x-2)^2,0); y=[g;h];"),
            [0, 6], atol=1e-5))

    def test_constrained_and_programming(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=fmincon(@(x)(x-2)^2,0,[],[],[],[],0,1); y=[x;f;e];"),
            [1, 1, 1], atol=1e-7))
        self.assertTrue(np.allclose(
            flat("[x,f,e,o,l]=fmincon(@(x)(x-2)^2,0,[],[],[],[],0,1);"
                 " y=l.upper;"), [2], atol=1e-6))
        self.assertTrue(np.allclose(
            flat("[x,f,e]=linprog([-1;-2],[],[],[],[],[0;0],[1;1]);"
                 " y=[x;f;e];"), [1, 1, -3, 1], atol=1e-8))
        self.assertTrue(np.allclose(
            flat("[x,f,e]=quadprog([2 0;0 2],[-4;-4],[],[],[],[],"
                 "[0;0],[1;1]); y=[x;f;e];"), [1, 1, -6, 1], atol=1e-7))
        self.assertTrue(np.allclose(
            flat("[x,f,e]=intlinprog([-1;-1],1,[],[],[],[],[0;0],[1.5;1.5]);"
                 " y=[x;f;e];"), [1, 1.5, -2.5, 1], atol=1e-8))
        self.assertTrue(np.allclose(
            flat("[x,f,e]=linprog([-1],[],[],[],[],0,inf); y=e;"), [-3]))

    def test_least_squares_and_roots(self):
        self.assertTrue(np.allclose(
            flat("[x,r,res,e]=lsqnonlin(@(x)[x-2;x-4],0); y=[x;r];"),
            [3, 2], atol=1e-7))
        self.assertTrue(np.allclose(
            flat("[x,r,res,e]=lsqlin([1;1],[2;4],[],[],[],[],0,1); y=[x;r;e];"),
            [1, 10, 1], atol=1e-7))
        self.assertTrue(np.allclose(
            flat("[x,r]=lsqnonneg([1;1],[2;4]); y=[x;r];"), [3, 2], atol=1e-7))
        self.assertTrue(np.allclose(
            flat("[x,r]=lsqcurvefit(@(p,t)p*t,1,[1;2],[2;4]); y=[x;r];"),
            [2, 0], atol=1e-7))
        self.assertTrue(np.allclose(
            flat("[x,f,e]=fsolve(@(x)x-2,0); y=[x;e];"), [2, 1], atol=1e-7))
        self.assertTrue(np.allclose(
            flat("[x,f,e]=fzero(@(x)cos(x),[0 2]); y=[x;e];"),
            [np.pi / 2, 1], atol=1e-9))

    def test_global_and_options(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=particleswarm(@(x)(x-2)^2,1,0,5); y=[x;e];"),
            [2, 1], atol=0.02))
        self.assertTrue(np.allclose(
            flat("[x,f,m,e]=fminimax(@(x)[x-2;2-x],0,[],[],[],[],0,5);"
                 " y=[x;m;e];"), [2, 0, 1], atol=1e-5))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminbnd'); y=o.TolX;"), [1e-4]))
        self.assertTrue(np.allclose(
            flat("o=optimset('TolX',1e-8); o2=optimset(o,'TolFun',1e-9);"
                 " y=[o2.TolX o2.TolFun];"), [1e-8, 1e-9]))


class TestOptimDefects1120(unittest.TestCase):
    def test_d01_fminunc_matrix_x0(self):
        self.assertTrue(np.allclose(
            flat("[x,f]=fminunc(@(x)sum(sum((x-[1 2;3 4]).^2)),zeros(2));"
                 " y=[size(x) x(2,2)];"), [2, 2, 4], atol=1e-3))

    def test_d02_fmincon_unbounded(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=fmincon(@(x)-x,0,[],[],[],[],0,[]); y=e;"), [-3]))

    def test_d03_empty_lb(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=linprog([-1],[1],[-2],[],[],[],[]); y=[x;f;e];"),
            [-2, 2, 1], atol=1e-8))
        self.assertTrue(np.allclose(
            flat("[x,f,e]=intlinprog([-1],1,[1],[-2],[],[],[],[]); y=[x;f;e];"),
            [-2, 2, 1], atol=1e-8))

    def test_d04_linprog_sparse_f(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=linprog(sparse(-1),[],[],[],[],0,1); y=[x;f;e];"),
            [1, -1, 1], atol=1e-8))

    def test_d05_linprog_x0_options(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=linprog(-1,[],[],[],[],0,1,[],"
                 "optimoptions('linprog')); y=[x;f;e];"),
            [1, -1, 1], atol=1e-8))

    @unittest.expectedFailure
    def test_d06_ga_options(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=ga(@(x)(x-2)^2,1,[],[],[],[],0,5,[],"
                 "optimoptions('ga','MaxGenerations',30)); y=[x;e];"),
            [2, 1], atol=0.05))

    def test_d07_simulanneal_options(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=simulannealbnd(@(x)(x-2)^2,0,0,5,"
                 "optimoptions('simulannealbnd','MaxIterations',200));"
                 " y=[x;e];"), [2, 1], atol=0.05))

    def test_d08_patternsearch_options(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=patternsearch(@(x)(x-2)^2,0,[],[],[],[],0,5,[],"
                 "optimoptions('patternsearch','MaxIterations',100));"
                 " y=[x;e];"), [2, 1], atol=0.05))

    def test_d09_gamultiobj_options(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e,o]=gamultiobj(@(x)[(x-1)^2;(x+1)^2],1,[],[],[],[],"
                 "-2,2,optimoptions('gamultiobj','MaxGenerations',20));"
                 " y=[(size(f,1)>0) o.generations];"), [1, 20]))

    @unittest.expectedFailure
    def test_d10_fseminf(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=fseminf(@(x)(x-2)^2,0,1,@(x,K)deal(x-1,[],[]));"
                 " y=[x;e];"), [1, 1], atol=1e-4))

    @unittest.expectedFailure
    def test_d11_coneprog_form(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=coneprog([-1],[],[],[],[],[],[],0,1); y=[x;f;e];"),
            [1, -1, 1], atol=1e-8))

    def test_d12_inconsistent_bounds(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e]=linprog([1],[],[],[],[],1,0); y=e;"), [-2]))
        self.assertTrue(np.allclose(
            flat("[x,r,res,e]=lsqnonlin(@(x)x-2,0.5,1,0); y=e;"), [-2]))

    def test_d13_optimset_empty(self):
        self.assertTrue(np.allclose(
            flat("o=optimset; y=isempty(o.TolX);"), [1]))

    def test_d14_options_validation(self):
        with self.assertRaises(Exception):
            mr.run_source("o=optimoptions('fminbnd','Algorithm','sqp'); y=1;")

    def test_d15_documented_options(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('intlinprog','IntegerTolerance',1e-6); y=1;"),
            [1]))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('ga','UseVectorized',true); y=1;"), [1]))

    def test_d16_missing_functions(self):
        for name in ("multistart", "globalsearch", "optimvar",
                     "optimproblem"):
            self.assertNotEqual(
                flat(f"y=exist('{name}');")[0], 0, name)

    def test_d17_fsolve_ill_conditioned(self):
        # one of the two failing random systems from the witness run
        # (cond(A) ~ 1195, exact root [-1.2535312; 0.24494572])
        src = ("[x,f,e]=fsolve(@(x)[3.454427126263372 0.13137550560066596;"
               "-0.20835495620708777 -0.0050188095848486824]*x-"
               "[-4.298052313087757;0.25995010235291455],[0;0]); y=[x;e];")
        self.assertTrue(np.allclose(
            flat(src), [-1.2535312, 0.24494572, 1], atol=1e-5))


if __name__ == "__main__":
    unittest.main()
