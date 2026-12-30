#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1124 guard (Lane 1): optimization-solver defect classes
from fuzz1120 (seed 11201120, 5,661 cases, 463 mismatches in
17 classes before; 90 after, all in the three oracle-wrong
expectations D06-exitflag/D10/D11 documented in
notes/compat/compat1124-fa.md).

Oracles: analytic optima, SciPy-independent closed forms, and
documented MATLAB semantics (MathWorks coneprog/fseminf/ga
pages): coneprog(f,socConstraints,A,b,Aeq,beq,lb,ub,options),
[c,ceq,K1,...,Kntheta,S] = seminfcon(x,S), ga exitflag 1 only
after the MaxStallGenerations window.
"""
import unittest

import numpy as np

import mr


def flat(src, var="y"):
    v = mr.run_source(src).env[var]
    return np.asarray(v, dtype=float).ravel()


class TestCompat1124(unittest.TestCase):
    def test_d01_fminunc_matrix_x0(self):
        y = flat("[x,f]=fminunc(@(x)sum(sum((x-[1 2;3 4]).^2)),"
                 "zeros(2)); y=[size(x) x(1,1) x(2,2) f];")
        np.testing.assert_allclose(y, [2, 2, 1, 4, 0], atol=1e-6)

    def test_d01_fminunc_matrix_grad_hess(self):
        y = flat("[x,f,e,o,g,h]=fminunc("
                 "@(x)sum(sum((x-[1 2;3 4]).^2)),zeros(2));"
                 " y=[g(1,1) h(1,1) h(4,4)];")
        np.testing.assert_allclose(y, [0, 2, 2], atol=1e-4)

    def test_d02_fmincon_unbounded(self):
        self.assertEqual(flat(
            "[x,f,e]=fmincon(@(x)-x,0,[],[],[],[],0,[]); y=e;")[0],
            -3)
        self.assertEqual(flat(
            "[x,f,e]=fmincon(@(x)x,0,[],[],[],[],[],0); y=e;")[0],
            -3)

    def test_d03_empty_lb_linprog(self):
        y = flat("[x,f,e]=linprog([-1],[1],[-2],[],[],[],[]);"
                 " y=[x;f;e];")
        np.testing.assert_allclose(y, [-2, 2, 1], atol=1e-9)
        self.assertEqual(flat(
            "[x,f,e]=linprog([1],[1],[-2],[],[],[],[]); y=e;")[0],
            -3)

    def test_d03_empty_lb_intlinprog(self):
        y = flat("[x,f,e]=intlinprog([-1],1,[1],[-2.5],[],[],"
                 "[],[]); y=[x;f;e];")
        np.testing.assert_allclose(y, [-3, 3, 1], atol=1e-9)
        self.assertEqual(flat(
            "[x,f,e]=intlinprog([1],1,[1],[-2],[],[],[],[]);"
            " y=e;")[0], -3)

    def test_d04_sparse_inputs(self):
        y = flat("[x,f,e]=linprog(sparse(-1),[],[],[],[],0,1);"
                 " y=[x;f;e];")
        np.testing.assert_allclose(y, [1, -1, 1], atol=1e-9)
        y = flat("[x,f,e]=linprog([-1;-1],sparse([1 1]),1,[],[],"
                 "[0;0],[1;1]); y=[f;e];")
        np.testing.assert_allclose(y, [-1, 1], atol=1e-9)
        y = flat("[x,f,e]=quadprog(2,sparse([-4]),[],[],[],[],"
                 "0,1); y=[x;f;e];")
        np.testing.assert_allclose(y, [1, -3, 1], atol=1e-9)

    def test_d05_linprog_nine_args(self):
        y = flat("[x,f,e]=linprog(-1,[],[],[],[],0,1,[],"
                 "optimoptions('linprog')); y=[x;f;e];")
        np.testing.assert_allclose(y, [1, -1, 1], atol=1e-9)

    def test_d06_ga_options_tenth(self):
        # Options accepted in the documented 10th position and
        # the optimum is found; exitflag is 0 because
        # MaxGenerations=30 ends before the 50-generation stall
        # window can declare FunctionTolerance convergence
        # (MathWorks ga page), not 1 as fuzz1120 expected.
        y = flat("[x,f,e]=ga(@(x)(x-2)^2,1,[],[],[],[],0,5,[],"
                 "optimoptions('ga','MaxGenerations',30));"
                 " y=[x;e];")
        self.assertAlmostEqual(y[0], 2.0, delta=0.01)
        self.assertEqual(y[1], 0)

    def test_d07_simulannealbnd_options_object(self):
        y = flat("[x,f,e]=simulannealbnd(@(x)(x-2)^2,0,0,5,"
                 "optimoptions('simulannealbnd',"
                 "'MaxIterations',200)); y=[x;e];")
        self.assertAlmostEqual(y[0], 2.0, delta=0.01)
        self.assertEqual(y[1], 1)

    def test_d08_patternsearch_options_object(self):
        y = flat("[x,f,e]=patternsearch(@(x)(x-2)^2,0,[],[],"
                 "[],[],0,5,[],optimoptions('patternsearch',"
                 "'MaxIterations',100)); y=[x;e];")
        np.testing.assert_allclose(y, [2, 1], atol=1e-6)

    def test_d08_patternsearch_nonlcon(self):
        y = flat("[x,f,e]=patternsearch(@(x)(x-2)^2,0,[],[],"
                 "[],[],0,5,@(x)deal(x-1,[]),"
                 "optimoptions('patternsearch')); y=[x;e];")
        np.testing.assert_allclose(y, [1, 1], atol=1e-4)

    def test_d09_gamultiobj_options_ninth(self):
        y = flat("[x,f,e,o]=gamultiobj(@(x)[(x-1)^2;(x+1)^2],1,"
                 "[],[],[],[],-2,2,optimoptions('gamultiobj',"
                 "'MaxGenerations',20));"
                 " y=[(size(f,1)>0) o.generations];")
        np.testing.assert_allclose(y, [1, 20], atol=1e-9)

    def test_d10_fseminf_documented_contract(self):
        # [c,ceq,K1,S] = seminfcon(x,S): the documented form
        # works; the fuzz1120 three-output form is an error in
        # MATLAB too and stays an error here.
        y = flat("[x,f,e]=fseminf(@(x)(x-2)^2,0,1,"
                 "@(x,S)deal([],[],x-1,[0.01 0])); y=[x;e];")
        np.testing.assert_allclose(y, [1, 1], atol=1e-4)
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "[x,f,e]=fseminf(@(x)(x-2)^2,0,1,"
                "@(x,K)deal(x-1,[],[])); y=x;")

    def test_d11_coneprog_documented_form(self):
        # coneprog(f,socConstraints,A,b,Aeq,beq,lb,ub,options)
        y = flat("[x,f,e]=coneprog([-1],[],[],[],[],[],0,1);"
                 " y=[x;f;e];")
        np.testing.assert_allclose(y, [1, -1, 1], atol=1e-9)
        y = flat("soc=secondordercone([1 0;0 1],[0;0],[0;0],-2);"
                 " [x,f,e]=coneprog([-1;0],soc,[],[],[],[],"
                 "[-2;-2],[2;2]); y=[x;e];")
        np.testing.assert_allclose(y, [2, 0, 1], atol=1e-4)

    def test_d12_inconsistent_bounds(self):
        cases = [
            "[x,f,e]=linprog([1],[],[],[],[],1,0);"
            " y=[e isempty(x) isempty(f)];",
            "[x,f,e]=quadprog(2,0,[],[],[],[],1,0);"
            " y=[e isempty(x) isempty(f)];",
            "[x,f,e]=intlinprog([1],1,[],[],[],[],2,1);"
            " y=[e isempty(x) isempty(f)];",
            "[x,r,res,e]=lsqlin(1,2,[],[],[],[],1,0);"
            " y=[e isempty(x) isempty(r)];",
        ]
        for src in cases:
            np.testing.assert_allclose(flat(src), [-2, 1, 1])
        y = flat("[x,f,e]=fmincon(@(x)x^2,0.5,[],[],[],[],1,0);"
                 " y=[x e isempty(f)];")
        np.testing.assert_allclose(y, [0.5, -2, 1])
        y = flat("[x,r,res,e]=lsqnonlin(@(x)x-2,0.5,1,0);"
                 " y=[x e isempty(r) isempty(res)];")
        np.testing.assert_allclose(y, [0.5, -2, 1, 1])
        y = flat("[x,r,res,e]=lsqcurvefit(@(p,t)p*t,1,[1;2],"
                 "[2;4],1,0); y=[x e isempty(r)];")
        np.testing.assert_allclose(y, [1, -2, 1])

    def test_d13_optimset_bare(self):
        self.assertEqual(flat("o=optimset; y=isempty(o.TolX);")[0],
                         1)
        self.assertEqual(flat(
            "o=optimset(); y=isempty(o.TolX);")[0], 1)

    def test_d14_fminbnd_no_algorithm(self):
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "o=optimoptions('fminbnd','Algorithm','sqp');")

    def test_d15_documented_option_names(self):
        documented = [
            ("ga", "UseVectorized", "true"),
            ("ga", "EliteCount", "2"),
            ("ga", "CrossoverFraction", "0.8"),
            ("ga", "MutationFcn", "@mutationgaussian"),
            ("intlinprog", "IntegerTolerance", "1e-6"),
            ("intlinprog", "AbsoluteGapTolerance", "0"),
            ("intlinprog", "RelativeGapTolerance", "1e-4"),
            ("intlinprog", "CutGeneration", "'basic'"),
            ("intlinprog", "Heuristics", "'basic'"),
            ("intlinprog", "LPPreprocess", "'basic'"),
            ("intlinprog", "RootLPAlgorithm", "'primal-simplex'"),
            ("intlinprog", "BranchRule", "'maxpscost'"),
            ("intlinprog", "NodeSelection", "'simplebestproj'"),
            ("fmincon", "HessianApproximation", "'bfgs'"),
            ("fminunc", "HessianApproximation", "'bfgs'"),
            ("particleswarm", "UseVectorized", "true"),
            ("particleswarm", "InertiaRange", "[0.1 1.1]"),
            ("patternsearch", "UseVectorized", "true"),
            ("patternsearch", "PollMethod",
             "'GPSPositiveBasis2N'"),
            ("simulannealbnd", "InitialTemperature", "100"),
            ("simulannealbnd", "ReannealInterval", "100"),
        ]
        for solver, name, value in documented:
            y = flat(f"o=optimoptions('{solver}','{name}',"
                     f"{value}); y=isfield(o,'{name}');")
            self.assertEqual(y[0], 1, f"{solver}/{name}")
        y = flat("o=optimoptions('ga','EliteCount',2,"
                 "'CrossoverFraction',0.8);"
                 " y=[o.EliteCount o.CrossoverFraction];")
        np.testing.assert_allclose(y, [2, 0.8])
        with self.assertRaises(mr.EvalError):
            mr.run_source(
                "o=optimoptions('linprog','EliteCount',2);")

    def test_d16_missing_names_exist(self):
        y = flat("y=[exist('multistart') exist('globalsearch')"
                 " exist('optimvar') exist('optimproblem')];")
        np.testing.assert_allclose(y, [5, 5, 5, 5])

    def test_d16_multistart_run(self):
        y = flat("ms=MultiStart; p=createOptimProblem('fmincon',"
                 "'objective',@(x)(x-2)^2,'x0',0,'lb',-5,'ub',5);"
                 " [x,f,e]=run(ms,p,5); y=[x;f;e];")
        np.testing.assert_allclose(y, [2, 0, 1], atol=1e-6)

    def test_d16_globalsearch_run(self):
        y = flat("gs=GlobalSearch; p=createOptimProblem("
                 "'fmincon','objective',@(x)(x-2)^2,'x0',0,"
                 "'lb',-5,'ub',5); [x,f,e]=run(gs,p); y=[x;e];")
        np.testing.assert_allclose(y, [2, 1], atol=1e-6)

    def test_d16_optimvar_optimproblem_solve(self):
        y = flat("x=optimvar('x','LowerBound',0);"
                 " prob=optimproblem; prob.Objective=(x-2)^2;"
                 " [sol,f,e]=solve(prob,struct('x',0));"
                 " y=[sol.x;f;e];")
        np.testing.assert_allclose(y, [2, 0, 1], atol=1e-6)

    def test_d16_optimproblem_constraint(self):
        y = flat("x=optimvar('x',2,'LowerBound',[-5;-5],"
                 "'UpperBound',[5;5]); prob=optimproblem;"
                 " prob.Objective=sum((x-[1;3]).^2);"
                 " prob.Constraints.c1=x(1)<=0.5;"
                 " sol=solve(prob); y=sol.x;")
        np.testing.assert_allclose(y, [0.5, 3], atol=1e-6)

    def test_d17_fsolve_ill_conditioned(self):
        y = flat("A=[3.454427126263372 0.13137550560066596;"
                 "-0.20835495620708777 -0.0050188095848486824];"
                 " xs=[-1.2535312;0.24494572];"
                 " [x,f,e]=fsolve(@(x)A*x-A*xs,[0;0]); y=[x;e];")
        np.testing.assert_allclose(
            y, [-1.2535312, 0.24494572, 1], atol=1e-6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
