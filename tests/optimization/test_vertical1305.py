#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1305 guard: Optimization Toolbox vertical pass (Lane 2).

Witness: fuzz/vertical1305.py (seed 13051305) -- 289 cases,
274 green, 15 mismatches in 3 pinned classes.
Oracle: scipy.optimize (HiGHS linprog, nnls, lsq_linear, SLSQP
fmincon, fsolve), brute force (intlinprog), KKT active-set
enumeration (quadprog/lsqlin), closed form (quadratics, coneprog
norm), documented MATLAB conventions (exitflags, linprog lb
default -inf, intlinprog lb default 0, fminbnd/fminsearch TolX
1e-4, fsolve TolX/TolFun 1e-6, lsqnonlin exitflag 1-4 success,
fminimax fval is the objective vector).  Octave absent this boot.
Green sections: O01 fminbnd 21/21, O03 fminsearch 17/17,
O04 fminunc 16/16, O05 fsolve 14/14, O07 quadprog 28/28,
O08 intlinprog 23/23, O09 lsqnonneg/lsqlin 33/33,
O10 lsqnonlin/lsqcurvefit 15/15, O11 fmincon 19/19,
O12 fgoalattain/fminimax 5/5, O13 options 6/6, O14 shapes 6/6.
Pinned defects (all owner mr.py core; no ext/optimization files
exist and registration would need mr.py, so nothing fixed here):
  D01 linprog default lb: with ub omitted (<=6 args, lb omitted
      or []) lb defaults to 0, so linprog(1,-1,2) returns x=0
      instead of MATLAB x=-2 (lb default -inf); the 7-arg form
      linprog(1,-1,2,[],[],[],[]) correctly returns -2, so the
      behaviour is also internally inconsistent.  13/289 cases.
      mr.py ie_linprog_full docstring records lb=0 as a deliberate
      Taraz convention, but the 7-arg path does not honour it.
  D02 fzero no sign change: x=NaN correct, exitflag -3 instead of
      documented -6.  1/289.
  D03 quadprog nonconvex H under default interior-point-convex:
      returns the box global minimum with exitflag 1 instead of
      documented -6 (nonconvex).  Algorithm-dependent; pinned as
      documented-semantics mismatch.  1/289.
"""
import unittest

import numpy as np

import mr


def num(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=complex)


class TestOptimizationGreen1305(unittest.TestCase):
    def test_scalar_solvers(self):
        self.assertAlmostEqual(float(num("y=fminbnd(@(x)cos(x),0,6);")[0, 0].real),
                               np.pi, delta=3e-4)
        np.testing.assert_allclose(
            num("[x,f,ef]=fzero(@(x)cos(x),[0 3]); y=[x ef];"),
            [[np.pi / 2, 1]], atol=1e-12)
        np.testing.assert_allclose(
            num("y=fminsearch(@(x)100*(x(2)-x(1)^2)^2+(1-x(1))^2,[-1.2 1]);"),
            [[1, 1]], atol=2e-3)
        np.testing.assert_allclose(
            num("[x,f,ef]=fminunc(@(x)100*(x(2)-x(1)^2)^2+(1-x(1))^2,[-1.2 1]);"
                "y=[x ef];"), [[1, 1, 1]], atol=1e-5)
        np.testing.assert_allclose(
            num("[x,f,ef,o,jac]=fsolve(@(x)[x(1)^2-2;x(2)-3],[1 0]);"
                "y=[x jac(1,1) ef];"),
            [[np.sqrt(2), 3, 2 * np.sqrt(2), 1]], atol=1e-6)

    def test_linear_and_quadratic(self):
        np.testing.assert_allclose(
            num("[x,fv,ef]=linprog([-1;-1],[1 1],[1],[],[],[0;0],[]);"
                "y=[x.' fv ef];"), [[1, 0, -1, 1]], atol=1e-9)
        # 7-arg form: lb=[] means -inf, as in MATLAB
        np.testing.assert_allclose(
            num("[x,fv,ef]=linprog(1,-1,2,[],[],[],[]); y=[x fv ef];"),
            [[-2, -2, 1]], atol=1e-9)
        np.testing.assert_allclose(
            num("[x,fv,ef]=quadprog(eye(2),[0;0],[],[],[1 1],[1],[],[]);"
                "y=[x.' fv ef];"), [[0.5, 0.5, 0.25, 1]], atol=1e-9)
        np.testing.assert_allclose(
            num("[x,fv,ef]=intlinprog([-1;-1],[1;2],[1 1],[1.5],[],[],"
                "[0;0],[2;2]); y=[x.' fv ef];"), [[1, 0, -1, 1]], atol=1e-9)
        # intlinprog default lb is 0 (documented, unlike linprog)
        np.testing.assert_allclose(
            num("[x,fv,ef]=intlinprog(1,1,-1,-0.5); y=[x fv ef];"),
            [[1, 1, 1]], atol=1e-9)

    def test_least_squares_and_fmincon(self):
        np.testing.assert_allclose(
            num("[x,rn,res,ef,o,lam]=lsqnonneg([1 0;0 1],[1;-2]);"
                "y=[x.' rn res.' ef lam.'];"),
            [[1, 0, 4, 0, -2, 1, 0, 2]], atol=1e-9)
        np.testing.assert_allclose(
            num("[x,rn,res,ef]=lsqlin([1 0;0 1;1 1],[1;2;3],[1 1],[1],"
                "[],[],[0;0],[]); y=[x.' rn ef];"), [[0, 1, 6, 1]], atol=1e-9)
        np.testing.assert_allclose(
            num("[x,fv,ef]=fmincon(@(x)(x(1)-2)^2+(x(2)-2)^2,[0 0],"
                "[1 1],[1],[],[],[0;0],[]); y=[x fv ef];"),
            [[0.5, 0.5, 4.5, 1]], atol=1e-8)
        np.testing.assert_allclose(
            num("[x,fv,ef]=fminimax(@(x)[x^2;(x-2)^2],0); y=[x fv(:).' ef];"),
            [[1, 1, 1, 1]], atol=1e-7)
        np.testing.assert_allclose(
            num("soc=secondordercone([1 0 0;0 1 0],[0;0],[0;0;1],0);"
                "[x,fv,ef]=coneprog([0;0;1],soc,[],[],[1 0 0;0 1 0],[3;4],"
                "[],[],[]); y=[x.' fv ef];"), [[3, 4, 5, 5, 1]], atol=1e-7)


class TestOptimizationDefects1305(unittest.TestCase):
    @unittest.expectedFailure
    def test_d01_linprog_default_lb(self):
        np.testing.assert_allclose(
            num("[x,fv,ef]=linprog(1,-1,2); y=[x fv ef];"),
            [[-2, -2, 1]], atol=1e-9)

    @unittest.expectedFailure
    def test_d02_fzero_no_sign_change_exitflag(self):
        np.testing.assert_allclose(
            num("[x,f,ef]=fzero(@(x)x^2+1,0); y=[isnan(x) ef];"),
            [[1, -6]], atol=0)

    @unittest.expectedFailure
    def test_d03_quadprog_nonconvex_exitflag(self):
        np.testing.assert_allclose(
            num("[x,fv,ef]=quadprog([-2 0;0 2],[0;0],[],[],[],[],"
                "[-1;-1],[1;1]); y=ef;"), [[-6]], atol=0)


if __name__ == "__main__":
    unittest.main()
