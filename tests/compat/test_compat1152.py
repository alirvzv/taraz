#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1152 guard: optimization compat fixes closing the
fuzz1147 defect classes (384 -> 28 mismatches of 2,600 on
the unchanged fuzz/fuzz1147.py; the 28 remaining are
documented oracle-wrong cases: D07 coneprog 26 infeasible
problems the oracle recorded as solved, D11 exist 2 cases
expecting code 1 for a function name).
Implementation: ext/compat/ext_compat1152.py.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, (np.ndarray, str)) else v.data


def flat(src, var="y"):
    return np.asarray(val(src, var), dtype=float).ravel()


class TestRun1152(unittest.TestCase):
    def test_d01_multistart_two_outputs(self):
        self.assertTrue(np.allclose(
            flat("p=createOptimProblem('fmincon','objective',"
                 "@(x)(x-2)^2,'x0',0,'lb',0,'ub',5);"
                 " [x,f]=run(MultiStart,p,3); y=[x;f];"),
            [2, 0], atol=1e-6))
        for solver, obj in (
                ("fminunc", "@(x)(x-2)^2"),
                ("lsqnonlin", "@(x)x-2"),
                ("fsolve", "@(x)x-2"),
                ("fminsearch", "@(x)(x-2)^2")):
            self.assertTrue(np.allclose(
                flat(f"p=createOptimProblem('{solver}',"
                     f"'objective',{obj},'x0',0);"
                     " [x,f]=run(MultiStart,p,3); y=x;"),
                [2], atol=1e-3), solver)

    def test_d02_globalsearch(self):
        self.assertTrue(np.allclose(
            flat("p=createOptimProblem('fmincon','objective',"
                 "@(x)(x-2)^2,'x0',0,'lb',0,'ub',5);"
                 " [x,f]=run(GlobalSearch,p); y=[x;f];"),
            [2, 0], atol=1e-6))
        self.assertTrue(np.allclose(
            flat("gs=GlobalSearch('NumTrialPoints',100);"
                 " p=createOptimProblem('fminunc','objective',"
                 "@(x)(x+1)^2,'x0',3);"
                 " [x,f,e,o,s]=run(gs,p);"
                 " y=[x;e;o.localSolverTotal>0;numel(s)>0];"),
            [-1, 1, 1, 1], atol=1e-3))

    def test_run_start_point_sets(self):
        self.assertTrue(np.allclose(
            flat("p=createOptimProblem('fmincon','objective',"
                 "@(x)(x-2)^2,'x0',0,'lb',0,'ub',5);"
                 " pts=CustomStartPointSet([0;1;2]);"
                 " [x,f,e,o,s]=run(MultiStart,p,pts);"
                 " y=[x;o.localSolverTotal;numel(s)];"),
            [2, 3, 3], atol=1e-6))
        self.assertTrue(np.allclose(
            flat("p=createOptimProblem('fmincon','objective',"
                 "@(x)(x-2)^2,'x0',0,'lb',0,'ub',5);"
                 " pts=RandomStartPointSet('NumStartPoints',4);"
                 " [x,f]=run(MultiStart,p,pts); y=x;"),
            [2], atol=1e-3))


class TestLimits1152(unittest.TestCase):
    ROSEN = "@(x)100*(x(2)-x(1)^2)^2+(1-x(1))^2"

    def test_d03_maxiterations(self):
        self.assertTrue(np.allclose(
            flat(f"o=optimoptions('fminunc','MaxIterations',1);"
                 f" [x,f,e]=fminunc({self.ROSEN},[-1;1],o);"
                 " y=e;"), [0]))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fsolve','MaxIterations',1);"
                 " [x,f,e]=fsolve(@(x)[x(1)^2+x(2)-2;"
                 "x(1)+x(2)^2-2],[-1;-1],o); y=e;"), [0]))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('lsqnonlin',"
                 "'MaxIterations',1);"
                 " [x,r,res,e]=lsqnonlin(@(x)[x(1)^2-2;"
                 "x(2)^2-3],[-1;-1],[],[],o); y=e;"), [0]))

    def test_generous_limits_converge(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','MaxIterations',"
                 "100); [x,f,e]=fminunc(@(x)(x-2)^2,0,o);"
                 " y=[x;e];"), [2, 1], atol=1e-6))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fsolve','MaxIterations',"
                 "100); [x,f,e]=fsolve(@(x)x-2,0,o);"
                 " y=[x;e];"), [2, 1], atol=1e-8))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('lsqnonlin',"
                 "'MaxIterations',100);"
                 " [x,r,res,e]=lsqnonlin(@(x)x-2,0,[],[],o);"
                 " y=[x;e];"), [2, 1], atol=1e-8))

    def test_d06_maxfunctionevaluations(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc',"
                 "'MaxFunctionEvaluations',3);"
                 f" [x,f,e]=fminunc({self.ROSEN},[-1;1],o);"
                 " y=e;"), [0]))


class TestOptions1152(unittest.TestCase):
    OPT_NAMES = [
        ("fminunc", "OutputFcn", "@(x,o,s)false"),
        ("fminunc", "PlotFcn", "@optimplotfval"),
        ("fminunc", "HessianFcn", "'objective'"),
        ("fminunc", "HessianMultiplyFcn", "@(H,Y)H*Y"),
        ("fminunc", "CheckGradients", "true"),
        ("fminunc", "FiniteDifferenceStepSize", "1e-6"),
        ("fminunc", "TypicalX", "1"),
        ("fminunc", "ObjectiveLimit", "-1"),
        ("fmincon", "OutputFcn", "@(x,o,s)false"),
        ("fmincon", "PlotFcn", "@optimplotfval"),
        ("fmincon", "HessianFcn", "'objective'"),
        ("fmincon", "HessianMultiplyFcn", "@(H,Y)H*Y"),
        ("fmincon", "CheckGradients", "true"),
        ("fmincon", "SubproblemAlgorithm", "'cg'"),
        ("fmincon", "ScaleProblem", "'obj-and-constr'"),
        ("fmincon", "TypicalX", "1"),
        ("fmincon", "FiniteDifferenceStepSize", "1e-6"),
        ("fmincon", "ObjectiveLimit", "-1"),
        ("lsqnonlin", "OutputFcn", "@(x,o,s)false"),
        ("lsqnonlin", "JacobianMultiplyFcn", "@(J,Y,f)J*Y"),
        ("lsqnonlin", "CheckGradients", "true"),
        ("lsqnonlin", "FiniteDifferenceStepSize", "1e-6"),
        ("lsqnonlin", "TypicalX", "1"),
        ("fsolve", "OutputFcn", "@(x,o,s)false"),
        ("fsolve", "JacobianMultiplyFcn", "@(J,Y,f)J*Y"),
        ("fsolve", "CheckGradients", "true"),
        ("fsolve", "FiniteDifferenceStepSize", "1e-6"),
        ("fsolve", "TypicalX", "1"),
        ("ga", "OutputFcn", "@(o,s,f)[]"),
        ("ga", "PlotFcn", "@gaplotbestf"),
        ("ga", "CreationFcn", "'gacreationuniform'"),
        ("ga", "FitnessScalingFcn", "'fitscalingrank'"),
        ("ga", "SelectionFcn", "'selectionstochunif'"),
        ("ga", "MutationFcn", "'mutationgaussian'"),
        ("ga", "CrossoverFcn", "'crossoverscattered'"),
        ("particleswarm", "OutputFcn", "@(o,s)false"),
        ("particleswarm", "PlotFcn", "@pswplotbestf"),
        ("patternsearch", "OutputFcn", "@(o,s,f)false"),
        ("patternsearch", "PlotFcn", "@psplotbestf"),
        ("patternsearch", "SearchFcn", "'searchneldermead'"),
        ("simulannealbnd", "OutputFcn", "@(o,s,f)false"),
        ("simulannealbnd", "PlotFcn", "@saplotbestf"),
        ("fminsearch", "OutputFcn", "@(x,o,s)false"),
        ("fminsearch", "PlotFcn", "@optimplotfval"),
        ("fminbnd", "OutputFcn", "@(x,o,s)false"),
        ("linprog", "OutputFcn", "@(x,o,s)false"),
        ("quadprog", "OutputFcn", "@(x,o,s)false"),
        ("intlinprog", "OutputFcn", "@(x,o,s)false"),
    ]

    def test_d04_documented_option_names(self):
        # 48 probed names; 47 were rejected before this step
        # (ga MutationFcn already worked from step 1124)
        self.assertEqual(len(self.OPT_NAMES), 48)
        for solver, name, value in self.OPT_NAMES:
            self.assertTrue(np.allclose(
                flat(f"o=optimoptions('{solver}','{name}',"
                     f"{value}); y=isfield(o,'{name}');"),
                [1]), f"{solver} {name}")

    def test_option_wrong_solver_and_optimget(self):
        with self.assertRaises(Exception):
            mr.run_source(
                "o=optimoptions('fminunc','SearchFcn',"
                "'searchneldermead'); y=1;")
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fmincon','TypicalX',2);"
                 " y=optimget(o,'TypicalX');"), [2]))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc');"
                 " y=isempty(optimget(o,'OutputFcn'));"), [1]))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','OutputFcn',"
                 "@(x,ov,s)false);"
                 " o2=optimoptions('fminunc',o,"
                 "'MaxIterations',10);"
                 " y=[o2.MaxIterations "
                 "isfield(o2,'OutputFcn')];"), [10, 1]))

    def test_d08_legacy_optimset(self):
        for name, value in (
                ("GradObj", "'on'"), ("Jacobian", "'on'"),
                ("Hessian", "'on'"),
                ("OutputFcn", "@(x,o,s)false"),
                ("PlotFcns", "@optimplotfval"),
                ("LargeScale", "'off'"), ("MaxSQPIter", "10"),
                ("DerivativeCheck", "'on'"),
                ("GoalsExactAchieve", "0"),
                ("Simplex", "'on'")):
            self.assertTrue(np.allclose(
                flat(f"o=optimset('{name}',{value});"
                     f" y=isfield(o,'{name}');"), [1]), name)
        self.assertTrue(np.allclose(
            flat("o=optimset('GradObj','on');"
                 " y=o.SpecifyObjectiveGradient;"), [1]))

    def test_d05_outputfcn_stop(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','OutputFcn',"
                 "@(x,ov,s)true);"
                 " [x,f,e]=fminunc(@(x)(x-2)^2,0,o); y=e;"),
            [-1]))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fmincon','OutputFcn',"
                 "@(x,ov,s)true);"
                 " [x,f,e]=fmincon(@(x)(x-2)^2,0,[],[],[],[],"
                 "-5,5,[],o); y=e;"), [-1]))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc','OutputFcn',"
                 "@(x,ov,s)false);"
                 " [x,f,e]=fminunc(@(x)(x-2)^2,0,o); y=[x;e];"),
            [2, 1], atol=1e-6))
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fmincon','OutputFcn',"
                 "@(x,ov,s)false);"
                 " [x,f,e]=fmincon(@(x)(x-2)^2,0,[],[],[],[],"
                 "-5,5,[],o); y=[x;e];"), [2, 1], atol=1e-6))

    def test_checkgradients_and_hessianfcn(self):
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc',"
                 "'SpecifyObjectiveGradient',true,"
                 "'CheckGradients',true);"
                 " [x,f,e]=fminunc(@(x)deal((x-2)^2,"
                 "2*(x-2)),0,o); y=[x;e];"), [2, 1],
            atol=1e-6))
        with self.assertRaises(Exception):
            mr.run_source(
                "o=optimoptions('fminunc',"
                "'SpecifyObjectiveGradient',true,"
                "'CheckGradients',true);"
                " [x,f]=fminunc(@(x)deal((x-2)^2,"
                "-2*(x-2)),0,o); y=x;")
        self.assertTrue(np.allclose(
            flat("o=optimoptions('fminunc',"
                 "'SpecifyObjectiveGradient',true,"
                 "'HessianFcn','objective');"
                 " [x,f,e]=fminunc(@(x)deal((x-2)^2,"
                 "2*(x-2),2),0,o); y=[x;e];"), [2, 1],
            atol=1e-6))


class TestGlobal1152(unittest.TestCase):
    def test_d09_particleswarm_row(self):
        self.assertTrue(np.allclose(
            flat("rng(11); [x,f]=particleswarm("
                 "@(x)sum((x-[1 2]).^2),2,[-5 -5],[5 5]);"
                 " y=x;"), [1, 2], atol=5e-2))

    def test_d10_output_fields(self):
        self.assertTrue(np.allclose(
            flat("rng(7); [x,f,e,o]=ga(@(x)(x-2)^2,1,[],[],"
                 "[],[],0,5);"
                 " y=[isfield(o,'rngstate') "
                 "isfield(o,'funccount') "
                 "isfield(o,'maxconstraint')];"), [1, 1, 1]))
        self.assertTrue(np.allclose(
            flat("rng(7); [x,f,e,o]=particleswarm("
                 "@(x)(x-2)^2,1,0,5);"
                 " y=[isfield(o,'funccount') "
                 "isfield(o,'rngstate')];"), [1, 1]))
        self.assertTrue(np.allclose(
            flat("[x,f,e,o]=patternsearch(@(x)(x-2)^2,0,[],"
                 "[],[],[],0,5);"
                 " y=[isfield(o,'funccount') "
                 "isfield(o,'maxconstraint') "
                 "o.maxconstraint];"), [1, 1, 0]))
        self.assertTrue(np.allclose(
            flat("rng(7); [x,f,e,o]=simulannealbnd("
                 "@(x)(x-2)^2,0,0,5);"
                 " y=[isfield(o,'funccount') "
                 "isfield(o,'rngstate')];"), [1, 1]))

    def test_d12_ga_problem_struct(self):
        self.assertTrue(np.allclose(
            flat("rng(11); p=struct('objective',@(x)(x-2)^2,"
                 "'nvars',1,'Aineq',[],'bineq',[],'Aeq',[],"
                 "'beq',[],'lb',0,'ub',5,'nonlcon',[],"
                 "'intcon',[],'solver','ga','options',[]);"
                 " [x,f]=ga(p); y=x;"), [2], atol=5e-2))
        self.assertTrue(np.allclose(
            flat("p=struct('objective',@(x)sum((x-[1 2]).^2),"
                 "'x0',[0 0],'Aineq',[],'bineq',[],'Aeq',[],"
                 "'beq',[],'lb',[-5 -5],'ub',[5 5],"
                 "'nonlcon',[],'solver','patternsearch',"
                 "'options',[]); [x,f]=patternsearch(p); y=x;"),
            [1, 2], atol=1e-3))


class TestConeprog1152(unittest.TestCase):
    def test_documented_soc_meaning(self):
        # ||x|| <= 1 is gamma = -1: norm(A*x-b) <= d'*x-gamma
        self.assertTrue(np.allclose(
            flat("soc=secondordercone(eye(2),[0;0],[0;0],-1);"
                 " [x,f,e]=coneprog([-1;0],soc,[],[],[],[],"
                 "[-2;-2],[2;2]); y=[x;f;e];"),
            [1, 0, -1, 1], atol=1e-6))
        # gamma = +1 with d = 0 is infeasible: exitflag -2
        self.assertTrue(np.allclose(
            flat("soc=secondordercone(eye(2),[0;0],[0;0],1);"
                 " [x,f,e]=coneprog([-1;0],soc,[],[],[],[],"
                 "[-2;-2],[2;2]); y=[e isempty(x)];"),
            [-2, 1]))


class TestProblemBased1152(unittest.TestCase):
    def test_d11_matrix_optimvar_and_evaluate(self):
        self.assertTrue(np.allclose(
            flat("x=optimvar('x',2,3); y=size(x);"), [2, 3]))
        self.assertTrue(np.allclose(
            flat("x=optimvar('x'); p=optimproblem;"
                 " p.Objective=(x-2)^2;"
                 " y=evaluate(p.Objective,struct('x',3));"),
            [1]))
        self.assertTrue(np.allclose(
            flat("x=optimvar('x'); c=x>=1;"
                 " y=[evaluate(c,struct('x',3)) "
                 "evaluate(c,struct('x',0))];"), [1, 0]))

    def test_d11_prob2struct_and_optimconstr(self):
        self.assertTrue(np.allclose(
            flat("x=optimvar('x','LowerBound',0);"
                 " p=optimproblem; p.Objective=(x-2)^2;"
                 " ps=prob2struct(p);"
                 " y=[isfield(ps,'solver') "
                 "strcmp(ps.solver,'fmincon')];"), [1, 1]))
        self.assertTrue(np.allclose(
            flat("x=optimvar('x','LowerBound',0);"
                 " p=optimproblem; p.Objective=(x-2)^2;"
                 " ps=prob2struct(p); [x,f,e]=fmincon(ps);"
                 " y=[x;e];"), [2, 1], atol=1e-6))
        self.assertTrue(np.allclose(
            flat("c=optimconstr(2,1);"
                 " y=[size(c) strcmp(class(c),"
                 "'OptimizationConstraint')];"), [2, 1, 1]))
        # exist code 5 is the documented built-in code; the
        # fuzz oracle's 1 (workspace variable) is rejected
        self.assertTrue(np.allclose(
            flat("y=[exist('prob2struct') "
                 "exist('optimconstr')];"), [5, 5]))


if __name__ == "__main__":
    unittest.main()
