#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for the fuzz1147 remainder (28 mismatches after
step 1152: D07 coneprog x26, D11 exist x2).  All 28 are
documented oracle rejections, not defects:

- secondordercone(A,b,d,gamma) means
  norm(A*x-b) <= d'*x-gamma (MathWorks coneprog /
  cone-programming-algorithm pages), so the pure-norm fuzz
  form with d=0 and gamma>0 is infeasible and the
  documented answer is x=[], fval=[], exitflag=-2
  ("No feasible point was found"), with lambda=[] and the
  output feasibility fields empty.  The feasible pure-norm
  form is gamma=-r for norm(x)<=r.
- exist returns 1 only for a workspace variable; a
  built-in function is 5 (MathWorks exist page), so
  exist('prob2struct')=5 and exist(...,'var')=0.

Implementation: ext/compat/ext_compat_opt1147r.py adds the
documented coneprog output fields (primalfeasibility,
dualfeasibility, dualitygap, linearsolver) and the
documented empty lambda on exitflag -2/-3/-10.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def flat(src, var="y"):
    return np.asarray(val(src, var), dtype=float).ravel()


class TestConeprogRemainder1147(unittest.TestCase):
    def test_feasible_pure_norm_gamma_negative(self):
        # ||x|| <= 1 is gamma = -1 under the documented form
        self.assertTrue(np.allclose(
            flat("soc=secondordercone(eye(2),[0;0],[0;0],-1);"
                 " [x,f,e]=coneprog([-1;0],soc,[],[],[],[],"
                 "[-2;-2],[2;2]); y=[x;f;e];"),
            [1, 0, -1, 1], atol=1e-6))

    def test_infeasible_pure_norm_gamma_positive(self):
        # d=0, gamma=+1: ||x|| <= -1, empty feasible set;
        # documented x=[], fval=[], exitflag=-2, lambda=[]
        self.assertTrue(np.allclose(
            flat("soc=secondordercone(eye(2),[0;0],[0;0],1);"
                 " [x,f,e,o,l]=coneprog([-1;0],soc,[],[],[],[],"
                 "[-2;-2],[2;2]);"
                 " y=[e isempty(x) isempty(f) isempty(l)];"),
            [-2, 1, 1, 1]))

    def test_output_fields_documented(self):
        fields = ("'algorithm','dualfeasibility','dualitygap',"
                  "'iterations','message','primalfeasibility',"
                  "'linearsolver'")
        self.assertTrue(np.allclose(
            flat("soc=secondordercone(eye(2),[0;0],[0;0],-1);"
                 " [x,f,e,o]=coneprog([-1;0],soc,[],[],[],[],"
                 "[-2;-2],[2;2]);"
                 f" y=isfield(o,{{{fields}}});"),
            [1] * 7))
        # feasibility fields are empty when exitflag is -2
        self.assertTrue(np.allclose(
            flat("soc=secondordercone(eye(2),[0;0],[0;0],1);"
                 " [x,f,e,o]=coneprog([-1;0],soc,[],[],[],[],"
                 "[-2;-2],[2;2]);"
                 " y=[isempty(o.primalfeasibility)"
                 " isempty(o.dualfeasibility)"
                 " isempty(o.dualitygap)];"),
            [1, 1, 1]))

    def test_feasibility_values_at_optimum(self):
        # at x=[1;0] on ||x||<=1: no constraint violation,
        # KKT stationarity holds, complementarity gap is 0
        got = flat(
            "soc=secondordercone(eye(2),[0;0],[0;0],-1);"
            " [x,f,e,o,l]=coneprog([-1;0],soc,[],[],[],[],"
            "[-2;-2],[2;2]);"
            " y=[o.primalfeasibility o.dualfeasibility"
            " o.dualitygap l.soc];")
        self.assertTrue(np.allclose(got, [0, 0, 0, 1],
                                    atol=1e-6), got)

    def test_lambda_fields_feasible(self):
        self.assertTrue(np.allclose(
            flat("soc=secondordercone(eye(2),[0;0],[0;0],-1);"
                 " [x,f,e,o,l]=coneprog([-1;0],soc,[1 1],1.5,"
                 "[],[],[-2;-2],[2;2]);"
                 " y=isfield(l,{'lower','upper','ineqlin',"
                 "'eqlin','soc'});"),
            [1] * 5))


class TestExistRemainder1147(unittest.TestCase):
    def test_exist_codes_documented(self):
        # 5 = built-in function, 1 = workspace variable only
        self.assertTrue(np.allclose(
            flat("y=[exist('prob2struct')"
                 " exist('optimconstr')"
                 " exist('prob2struct','builtin')"
                 " exist('prob2struct','var')];"),
            [5, 5, 5, 0]))

    def test_named_functions_actually_callable(self):
        self.assertTrue(np.allclose(
            flat("x=optimvar('x','LowerBound',0);"
                 " p=optimproblem; p.Objective=(x-2)^2;"
                 " ps=prob2struct(p);"
                 " c=optimconstr(1,1);"
                 " y=[isfield(ps,'solver')"
                 " strcmp(class(c),'OptimizationConstraint')];"),
            [1, 1]))


if __name__ == "__main__":
    unittest.main()
