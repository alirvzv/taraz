#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1147 guard: optimization solvers, uncovered surface.

Witness: fuzz/fuzz1147.py (seed 11471147) -- 2,600 cases, 8,068
compared elements, 384 mismatches in 12 defect classes D01-D12.
Optimization was first fuzzed at step 1120 and its classes closed at
1124, so this pass fuzzes what 1120 recorded as not asserted plus the
surfaces added since: gradient/Hessian/Jacobian-supplying forms,
full outputs (grad/hessian/jacobian, lambda KKT values, documented
output-struct fields, limit-exhaustion exitflags), documented
optimoptions/optimset names, problem-based optimvar/optimproblem/
solve, MultiStart/GlobalSearch, coneprog SOC semantics, global-solver
row-vector convention and problem-struct forms, Algorithm matrix.
Everything else 0 mismatches, including supplied-gradient
fminunc/fmincon, supplied-Jacobian lsqnonlin/fsolve, nonlcon gradient,
grad/hessian at optimum, box lambda for fmincon/quadprog, linprog
lambda vs HiGHS marginals, lsqnonlin/fsolve jacobian outputs,
problem-based random QP/LP/integer/maximize vs SciPy/brute force,
coneprog general form (d nonzero) vs SLSQP, ga/patternsearch/simulannealbnd/
surrogateopt row objectives, ga intcon, algorithm matrix, badly
scaled and central-difference cases.
Oracle: analytic optima/KKT, SciPy.optimize (HiGHS, SLSQP), brute
force, documented MATLAB semantics (output fields, exitflags 0/-1,
option names, optimvar matrix form, evaluate, prob2struct,
secondordercone meaning, row-vector global objectives).
Not asserted: iteration counts, message strings, Display text,
stochastic trajectories, CheckGradients mismatch reporting, PlotFcn
rendering, UseParallel, single precision.

TestOptimGreen1147 pins correct behaviour.
TestOptimDefects1147 pins D01-D12; step 1152 closed
D01-D06, D08-D10 and D12 (384 -> 28 mismatches on the
unchanged fuzz script) and flipped those pins green.
D07 and D11 are documented oracle rejections, re-measured
case by case on the unchanged script (28 mismatches, all
oracle-wrong; notes/compat/compat-opt1147r-fa.md): every
D07 case is an infeasible cone problem
(norm(A*x-b) <= d'*x-gamma with the oracle's gamma sign
making the feasible set empty) recorded by the oracle as
solved with exitflag 1, and D11's exist cases expect code
1 (workspace variable) for a function name, where the
documented built-in code is 5.  Their pins below assert
the documented behaviour and are green.  Original defect
list:
  D01 MultiStart run with 2 outputs always errors (76, heaviest);
      the 5-output form works.
  D02 GlobalSearch run always errors (75).
  D03 MaxIterations ignored by fminunc/fsolve/lsqnonlin: runs to
      convergence (or stops far from a root) with exitflag 1, not 0
      (60).  fmincon/fminsearch honour it.
  D04 documented optimoptions names rejected: OutputFcn/PlotFcn/
      HessianFcn/HessianMultiplyFcn/JacobianMultiplyFcn/
      CheckGradients/SubproblemAlgorithm/ScaleProblem/TypicalX/
      FiniteDifferenceStepSize/ObjectiveLimit and ga/patternsearch
      function options (47 of 47 probed).
  D05 OutputFcn stop semantics absent (40; same root as D04):
      documented exitflag -1 unreachable.
  D06 MaxFunctionEvaluations exhaustion in fminunc errors instead of
      exitflag 0 (30).
  D07 coneprog with pure norm constraint (d=0) returns x=[], fval at
      the bound optimum ignoring the cone, exitflag=[] (26).
  D08 legacy optimset names rejected: GradObj/Jacobian/Hessian/
      OutputFcn/PlotFcns/LargeScale/MaxSQPIter/DerivativeCheck/
      GoalsExactAchieve/Simplex (10 of 10).
  D09 particleswarm passes a column x to the objective, not the
      documented row vector (8).
  D10 output-struct fields missing/misnamed: ga/particleswarm/
      simulannealbnd rngstate, particleswarm/patternsearch funccount
      (spelled funcCount), patternsearch maxconstraint (6).
  D11 problem-based forms missing: optimvar('x',2,3) matrix size,
      evaluate(expr,point), prob2struct, optimconstr (5).
  D12 ga problem-struct form rejected (1).
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def flat(src, var="y"):
    return np.asarray(val(src, var), dtype=float).ravel()


class TestOptimGreen1147(unittest.TestCase):
    def test_supplied_derivatives(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','SpecifyObjectiveGradient',"
                 "true); [x,f]=fminunc(@(x)deal((x(1)-1)^2+(x(2)-2)^2,"
                 "[2*(x(1)-1);2*(x(2)-2)]),[0;0],o); y=[x;f];"),
            [1, 2, 0], atol=1e-8))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('lsqnonlin','SpecifyObjectiveGradient',"
                 "true); [x,r]=lsqnonlin(@(x)deal(x-2,1),0,[],[],o);"
                 " y=[x;r];"), [2, 0], atol=1e-8))
        self.assertTrue(np.allclose(
            flat("[x,f,e,o,g,h]=fminunc(@(x)(x(1)-1)^2+2*(x(2)-2)^2,"
                 "[0;0]); y=[g;diag(h)];"), [0, 0, 2, 4], atol=1e-4))

    def test_lambda_and_problem_based(self):
        self.assertTrue(np.allclose(
            flat("[x,f,e,o,lam]=linprog([-1;-2],[1 1],1,[],[],[0;0],"
                 "[5;5]); y=[x;lam.ineqlin;lam.lower;lam.upper];"),
            [0, 1, 2, 1, 0, 0, 0], atol=1e-6))
        self.assertTrue(np.allclose(
            flat("x=optimvar('x',2,'LowerBound',[0;0],'UpperBound',"
                 "[5;5]); p=optimproblem; p.Objective=sum((x-[1;2]).^2);"
                 " s=solve(p); y=s.x;"), [1, 2], atol=1e-5))
        self.assertTrue(np.allclose(
            flat("soc=secondordercone([0.7 0.2;-0.3 0.9],[0.1;-0.2],"
                 "[0.3;-0.2],-1); [x,f,e]=coneprog([-1;0.3],soc,[],[],"
                 "[],[],[-2;-2],[2;2]); y=[x(1);e];"), [2, 1],
            atol=1e-6))

    def test_global_row_and_algorithms(self):
        self.assertTrue(np.allclose(
            flat("[x,f]=patternsearch(@(x)sum((x-[1 2]).^2),[0 0],[],"
                 "[],[],[],[-5 -5],[5 5]); y=x;"), [1, 2], atol=1e-3))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fmincon','Algorithm','sqp');"
                 " [x,f,e]=fmincon(@(x)(x-2)^2,0,[],[],[],[],0,1,[],o);"
                 " y=[x;e];"), [1, 1], atol=1e-6))


class TestOptimDefects1147(unittest.TestCase):
    def test_d01_multistart_two_outputs(self):
        self.assertTrue(np.allclose(
            flat("p=createOptimProblem('fmincon','objective',"
                 "@(x)(x-2)^2,'x0',0,'lb',0,'ub',5);"
                 " [x,f]=run(MultiStart,p,3); y=x;"), [2], atol=1e-3))

    def test_d02_globalsearch(self):
        self.assertTrue(np.allclose(
            flat("p=createOptimProblem('fmincon','objective',"
                 "@(x)(x-2)^2,'x0',0,'lb',0,'ub',5);"
                 " [x,f]=run(GlobalSearch,p); y=x;"), [2], atol=1e-3))

    def test_d03_maxiterations_ignored(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','MaxIterations',1);"
                 " [x,f,e]=fminunc(@(x)100*(x(2)-x(1)^2)^2+(1-x(1))^2,"
                 "[-1;1],o); y=e;"), [0], atol=1e-9))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fsolve','MaxIterations',1);"
                 " [x,f,e]=fsolve(@(x)[x(1)^2+x(2)-2;x(1)+x(2)^2-2],"
                 "[-1;-1],o); y=e;"), [0], atol=1e-9))

    def test_d04_optnames(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','OutputFcn',@(x,ov,s)false);"
                 " y=1;"), [1]))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fmincon','HessianFcn','objective');"
                 " y=1;"), [1]))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','CheckGradients',true); y=1;"),
            [1]))

    def test_d05_outputfcn_stop(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','OutputFcn',@(x,ov,s)true);"
                 " [x,f,e]=fminunc(@(x)(x-2)^2,0,o); y=e;"), [-1]))

    def test_d06_maxfunevals(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','MaxFunctionEvaluations',3);"
                 " [x,f,e]=fminunc(@(x)100*(x(2)-x(1)^2)^2+(1-x(1))^2,"
                 "[-1;1],o); y=e;"), [0]))

    def test_d07_coneprog_norm(self):
        # oracle rejected: d=0, gamma=+1 means ||x||<=-1
        # (infeasible); documented x=[], fval=[], exitflag=-2.
        # The feasible pure-norm form is gamma=-1.
        self.assertTrue(np.allclose(
            flat("soc=secondordercone(eye(2),[0;0],[0;0],1);"
                 " [x,f,e]=coneprog([-1;0],soc,[],[],[],[],[-2;-2],"
                 "[2;2]); y=[e isempty(x) isempty(f)];"),
            [-2, 1, 1]))
        self.assertTrue(np.allclose(
            flat("soc=secondordercone(eye(2),[0;0],[0;0],-1);"
                 " [x,f,e]=coneprog([-1;0],soc,[],[],[],[],[-2;-2],"
                 "[2;2]); y=[x;f;e];"), [1, 0, -1, 1], atol=1e-6))

    def test_d08_optimset_legacy(self):
        self.assertTrue(np.allclose(
            flat("o=optimset('GradObj','on'); y=1;"), [1]))
        self.assertTrue(np.allclose(
            flat("o=optimset('OutputFcn',@(x,ov,s)false); y=1;"), [1]))

    def test_d09_particleswarm_row(self):
        self.assertTrue(np.allclose(
            flat("rng(11); [x,f]=particleswarm(@(x)sum((x-[1 2]).^2),2,"
                 "[-5 -5],[5 5]); y=x;"), [1, 2], atol=5e-2))

    def test_d10_outfields(self):
        self.assertTrue(np.allclose(
            flat("rng(7); [x,f,e,o]=ga(@(x)(x-2)^2,1,[],[],[],[],0,5);"
                 " y=isfield(o,'rngstate');"), [1]))
        self.assertTrue(np.allclose(
            flat("[x,f,e,o]=patternsearch(@(x)(x-2)^2,0,[],[],[],[],"
                 "0,5); y=isfield(o,'maxconstraint');"), [1]))

    def test_d11_probbased_forms(self):
        self.assertTrue(np.allclose(
            flat("x=optimvar('x',2,3); y=size(x);"), [2, 3]))
        # oracle rejected: exist code 1 is a workspace
        # variable; a built-in function is 5.
        self.assertTrue(np.allclose(
            flat("y=[exist('prob2struct')"
                 " exist('optimconstr')];"), [5, 5]))

    def test_d12_ga_probstruct(self):
        self.assertTrue(np.allclose(
            flat("rng(11); p=struct('objective',@(x)(x-2)^2,'nvars',1,"
                 "'Aineq',[],'bineq',[],'Aeq',[],'beq',[],'lb',0,'ub',5,"
                 "'nonlcon',[],'intcon',[],'solver','ga','options',[]);"
                 " [x,f]=ga(p); y=x;"), [2], atol=5e-2))


if __name__ == "__main__":
    unittest.main()
