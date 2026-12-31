#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1342 guard: Global Optimization vertical depth.

34 documented cases; before ext/globalopt/ext_globalopt1342.py
16/34 were green, after it 34/34.  Oracles are closed-form
optima and the documented MathWorks worked examples
(six-hump camel minimum -1.0316284 at (0.0898,-0.7127);
Rosenbrock in a disk fval 0.11944; surrogateopt default
budget 100*nvars with exitflag 0 at the evaluation limit).
Octave is absent on this VM, so no Octave differential claim.
"""
import unittest

import numpy as np

import mr


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float).ravel()


CAMEL = ("@(x) 4*x(1)^2-2.1*x(1)^4+x(1)^6/3+x(1)*x(2)"
         "-4*x(2)^2+4*x(2)^4")


class TestAlreadyDeepSolvers(unittest.TestCase):
    def test_particleswarm_and_options_cap(self):
        y = run("rng(1); [x,f,e,o]=particleswarm(@(x) sum(x.^2),"
                "2,[-5 -5],[5 5]); y=[f e o.funccount];")
        self.assertLess(y[0], 1e-8)
        self.assertGreater(y[2], 0)
        y = run("rng(1); o=optimoptions('particleswarm',"
                "'SwarmSize',10,'MaxIterations',5); "
                "[x,f,e,o2]=particleswarm(@(x) sum(x.^2),2,"
                "[-5 -5],[5 5],o); y=o2.funccount;")
        self.assertLessEqual(y[0], 60)

    def test_simulannealbnd_and_patternsearch(self):
        y = run("rng(1); [x,f]=simulannealbnd(@(x) sum((x-2).^2),"
                "[0 0],[-5 -5],[5 5]); y=f;")
        self.assertLess(y[0], 0.01)
        y = run("[x,f,e,o]=patternsearch(@(x) sum((x-3).^2),"
                "[0 0],[],[],[],[],[-1 -1],[1 1]); y=[x f];")
        self.assertAlmostEqual(y[2], 8.0, places=3)
        y = run("[x,f]=patternsearch(@(x) sum((x-2).^2),[0 0],"
                "[1 1],1,[],[],[-5 -5],[5 5]); y=[x f];")
        self.assertAlmostEqual(y[2], 4.5, places=3)

    def test_ga_and_gamultiobj(self):
        y = run("rng(1); [x,f]=ga(@(x) (x(1)-2.4)^2+(x(2)-1.6)^2,"
                "2,[],[],[],[],[0 0],[5 5],[],[1 2]); y=x;")
        np.testing.assert_allclose(y, [2, 2], atol=1e-6)
        y = run("rng(1); o=optimoptions('ga','PopulationSize',20,"
                "'MaxGenerations',30); [x,f,e,o2]=ga("
                "@(x) sum((x-1).^2),2,[],[],[],[],[-5 -5],[5 5],"
                "[],[],o); y=[f o2.generations];")
        self.assertLess(y[0], 0.01)
        self.assertLessEqual(y[1], 31)
        y = run("rng(1); [x,f]=gamultiobj(@(x) [x(1)^2 (x(1)-2)^2],"
                "1,[],[],[],[],[-1],[3]); "
                "y=[min(f(:,1)) min(f(:,2))];")
        self.assertTrue(np.all(y < 0.1))
        y = run("rng(1); o=optimoptions('gamultiobj',"
                "'PopulationSize',40,'ParetoFraction',0.5,"
                "'MaxGenerations',20); [x,f]=gamultiobj("
                "@(x) [x(1)^2 (x(1)-2)^2],1,[],[],[],[],[-1],[3],"
                "[],o); y=size(x,1);")
        self.assertTrue(1 <= y[0] <= 25)

    def test_multistart_globalsearch(self):
        base = ("p=createOptimProblem('fmincon','objective',"
                "@(x) sum((x-1).^2),'x0',[0 0],'lb',[-5 -5],"
                "'ub',[5 5]); ")
        self.assertLess(run("rng(1); " + base
                            + "[x,f]=run(MultiStart,p,5); y=f;")[0],
                        1e-6)
        self.assertLess(run("rng(1); " + base
                            + "[x,f]=run(GlobalSearch,p); y=f;")[0],
                        1e-6)


class TestSurrogateopt(unittest.TestCase):
    def test_documented_camel(self):
        y = run(f"rng(1); [x,f]=surrogateopt({CAMEL},"
                "[-2.1 -2.1],[2.1 2.1]); y=[x f];")
        self.assertAlmostEqual(y[2], -1.0316284, places=5)

    def test_budget_is_a_hard_cap(self):
        y = run("rng(1); o=optimoptions('surrogateopt',"
                "'MaxFunctionEvaluations',60); [x,f,e,o2]="
                "surrogateopt(@(x) sum((x-1).^2),[-5 -5],[5 5],o);"
                " y=[f e o2.funccount];")
        self.assertEqual(y[1], 0)
        self.assertEqual(y[2], 60)
        y = run(f"rng(1); o=optimoptions('surrogateopt',"
                f"'MaxFunctionEvaluations',20); [x,f,e,o2]="
                f"surrogateopt({CAMEL},[-2.1 -2.1],[2.1 2.1],o);"
                " y=[e o2.funccount];")
        np.testing.assert_array_equal(y, [0, 20])
        # documented default: 100*nvars evaluations
        y = run("rng(1); [x,f,e,o2]=surrogateopt(@(x) sum(x.^2),"
                "[-5 -5],[5 5]); y=[e o2.funccount];")
        np.testing.assert_array_equal(y, [0, 200])

    def test_integer_and_linear_constraints(self):
        y = run("rng(1); [x,f]=surrogateopt("
                "@(x) (x(1)-2.4)^2+(x(2)-1.6)^2,[0 0],[5 5],[1 2]);"
                " y=x;")
        np.testing.assert_allclose(y, [2, 2], atol=1e-9)
        y = run("rng(1); [x,f]=surrogateopt(@(x) sum((x-2).^2),"
                "[-5 -5],[5 5],[],[1 1],1,[],[]); y=[x f];")
        self.assertAlmostEqual(y[2], 4.5, delta=0.05)
        self.assertLessEqual(y[0] + y[1], 1.001)

    def test_struct_objective_ineq(self):
        # documented Rosenbrock-in-a-disk example, fval 0.11944
        y = run("rng(1); [x,f,e,o2]=surrogateopt(@(x) struct("
                "'Fval',100*(x(2)-x(1)^2)^2+(1-x(1))^2,"
                "'Ineq',(x(1)-1/3)^2+(x(2)-1/3)^2-(1/3)^2),"
                "[0 0],[2/3 2/3]); y=[x f o2.constrviolation];")
        self.assertAlmostEqual(y[2], 0.11944, delta=0.02)
        self.assertLessEqual(y[3], 1e-3)

    def test_output_trials_problem_rng_empty(self):
        y = run("rng(1); o=optimoptions('surrogateopt',"
                "'MaxFunctionEvaluations',30); [x,f,e,o2]="
                "surrogateopt(@(x) sum(x.^2),[-1 -1],[1 1],o);"
                " y=[o2.funccount o2.constrviolation "
                "isfield(o2,'elapsedtime') isfield(o2,'rngstate') "
                "isfield(o2,'ineq') isfield(o2,'message')];")
        self.assertEqual(y[0], 30)
        self.assertTrue(np.all(y[2:] == 1))
        y = run("rng(1); o=optimoptions('surrogateopt',"
                "'MaxFunctionEvaluations',25); [x,f,e,o2,t]="
                "surrogateopt(@(x) sum(x.^2),[-1 -1],[1 1],o);"
                " y=[size(t.X,1) size(t.Fval,1)];")
        np.testing.assert_array_equal(y, [25, 25])
        y = run("rng(1); p=struct('objective',"
                "@(x) sum((x-1).^2),'lb',[-5 -5],'ub',[5 5],"
                "'options',optimoptions('surrogateopt',"
                "'MaxFunctionEvaluations',80),'solver',"
                "'surrogateopt'); [x,f,e,o2]=surrogateopt(p);"
                " y=[f o2.funccount];")
        self.assertLess(y[0], 0.05)
        self.assertLessEqual(y[1], 80)
        y = run("rng(5); [x1,f1]=surrogateopt(@(x) sum(x.^2),"
                "[-5 -5],[5 5],optimoptions('surrogateopt',"
                "'MaxFunctionEvaluations',15)); rng(5); "
                "[x2,f2]=surrogateopt(@(x) sum(x.^2),[-5 -5],"
                "[5 5],optimoptions('surrogateopt',"
                "'MaxFunctionEvaluations',15)); rng(6); "
                "[x3,f3]=surrogateopt(@(x) sum(x.^2),[-5 -5],"
                "[5 5],optimoptions('surrogateopt',"
                "'MaxFunctionEvaluations',15)); "
                "y=[abs(f1-f2) abs(f1-f3)];")
        self.assertEqual(y[0], 0)
        self.assertGreater(y[1], 0)
        y = run("rng(1); [x,f]=surrogateopt([],[-1 -1],[1 1]);"
                " y=size(x);")
        np.testing.assert_array_equal(y, [1, 2])

    def test_errors(self):
        with self.assertRaises(Exception):
            run("o=optimoptions('surrogateopt',"
                "'NoSuchOptionXYZ',3); y=1;")
        with self.assertRaises(Exception):
            run("rng(1); [x,f]=surrogateopt(@(x) sum(x.^2),"
                "[5 5],[-5 -5]); y=f;")
        with self.assertRaises(Exception):
            run("rng(1); [x,f]=surrogateopt(@(x) sum(x.^2),"
                "[-inf -inf],[inf inf]); y=f;")


class TestParetosearch(unittest.TestCase):
    def test_front_and_measures(self):
        y = run("rng(1); [x,f,e,o]=paretosearch("
                "@(x) [x(1)^2 (x(1)-2)^2],1,[],[],[],[],[-1],[3]);"
                " y=[min(f(:,1)) min(f(:,2)) o.averagedistance "
                "o.spread o.volume];")
        self.assertTrue(np.all(y[:2] < 0.05))
        self.assertGreater(y[2], 0)
        self.assertGreater(y[3], 0)
        y = run("rng(1); [x,f]=paretosearch("
                "@(x) [x(1)^2 (x(1)-2)^2],1,[],[],[],[],[-1],[3]);"
                " d=0; for i=1:size(f,1), for j=1:size(f,1), "
                "if all(f(j,:)<=f(i,:)) && any(f(j,:)<f(i,:)), "
                "d=d+1; end, end, end; y=d;")
        self.assertEqual(y[0], 0)

    def test_set_size_nonlcon_residuals(self):
        y = run("rng(1); o=optimoptions('paretosearch',"
                "'ParetoSetSize',10); [x,f]=paretosearch("
                "@(x) [x(1)^2 (x(1)-2)^2],1,[],[],[],[],[-1],[3],"
                "[],o); y=size(x,1);")
        self.assertEqual(y[0], 10)
        y = run("rng(1); [x,f]=paretosearch("
                "@(x) [sum(x.^2) sum((x-2).^2)],2,[],[],[],[],"
                "[-2 -2],[2 2],@(x) deal(sum(x.^2)-1,[]));"
                " y=max(sum(x.^2,2));")
        self.assertLessEqual(y[0], 1.01)
        y = run("rng(1); [x,f,e,o,r]=paretosearch("
                "@(x) [x(1)^2 (x(1)-2)^2],1,[1],1,[],[],[-1],[3]);"
                " y=[isfield(r,'Ineq') max(x)];")
        self.assertEqual(y[0], 1)
        self.assertLessEqual(y[1], 1.001)


class TestCreateOptimProblem(unittest.TestCase):
    def test_global_solvers(self):
        y = run("p=createOptimProblem('gamultiobj','fitnessfcn',"
                "@(x) [x(1)^2 (x(1)-2)^2],'nvars',1,'lb',-1,"
                "'ub',3); y=isfield(p,'fitnessfcn');")
        self.assertEqual(y[0], 1)
        y = run("p=createOptimProblem('surrogateopt','objective',"
                "@(x) sum(x.^2),'lb',[-1 -1],'ub',[1 1]);"
                " y=isfield(p,'objective');")
        self.assertEqual(y[0], 1)
        y = run("rng(1); p=createOptimProblem('paretosearch',"
                "'objective',@(x) [x(1)^2 (x(1)-2)^2],'nvars',1,"
                "'lb',-1,'ub',3); [x,f]=paretosearch(p);"
                " y=min(f(:,1));")
        self.assertLess(y[0], 0.1)
        y = run("rng(1); p=createOptimProblem('gamultiobj',"
                "'fitnessfcn',@(x) [x(1)^2 (x(1)-2)^2],'nvars',1,"
                "'lb',-1,'ub',3); [x,f]=gamultiobj(p);"
                " y=min(f(:,1));")
        self.assertLess(y[0], 0.1)


if __name__ == "__main__":
    unittest.main()
