#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 685 Symbolic Math Toolbox compat.

D1-D8 of step 682 (fuzz682-fa.md) addressed in
ext_compat685.py: 21 overrides and 4 new names (dsolve,
fourier, ifourier, iztrans), mr.py untouched.  Witnesses
are documented MathWorks contracts: symbolic arithmetic
x+1 with unexpanded children, double of a constant sym,
diff/int/gradient/factor/simplify dispatching on sym
while keeping their numeric meanings, dsolve for
y'=a*y+b with an initial condition, geometric symsum to
Inf, exact limit sin(x)/x, a callable matlabFunction
(f(3)=9, vectorised, 'File' writes an .m file), two-line
pretty for a fraction, assumptions filtering solve roots
and simplify(sqrt(x^2)), sympref HeavisideAtOrigin,
Decimal vpa(pi,50) with correct digits, fourier/ifourier
of a Gaussian, iztrans of z/(z-2), ztrans of exp(2*n),
ilaplace of a shifted quadratic, laplace with a constant
phase, piecewise with a sym inequality condition and a
callable symfun.  One expectedFailure pin per defect for
the unverified remainder.  The step-682 fuzz basket still
reports mismatches=0; its D1/D2/D4/D5/D6/D7 pins were
removed because those contracts now pass, D3 stays.
"""
import math
import os
import tempfile
import unittest

import numpy as np

import mr

OVERRIDES = ("diff int gradient factor simplify double "
             "matlabFunction pretty assume assumeAlso "
             "sympref heaviside solve symsum limit vpa "
             "str2sym piecewise ztrans ilaplace "
             "laplace").split()
NEW = "dsolve fourier ifourier iztrans".split()


def env(src):
    return mr.run_source(src).env


def get(e, key="s"):
    return np.asarray(e[key], dtype=float)


class TestCompat685(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(OVERRIDES), 21)
        self.assertEqual(len(NEW), 4)
        for n in OVERRIDES + NEW:
            self.assertIn(n, mr.BUILTINS, n)

    def test_help_examples_run_twice(self):
        # rerunning every example in one process is safe:
        # assumptions cleared, sympref restored
        for _trial in (1, 2):
            for n in OVERRIDES + NEW:
                ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                      if l.startswith("مثال:")]
                self.assertEqual(len(ex), 1, n)
                e = env(ex[0][len("مثال:"):].strip())
                self.assertIn("s", e, n)

    # ----- D1: symbolic arithmetic, children, double -----
    def test_d1_arithmetic_and_children(self):
        e = env("x=sym('x'); y=x+1; "
                "s=[subs(y,sym('x'),2).SymValue "
                "subs(x^2,sym('x'),3).SymValue "
                "double(sym('2'))];")
        np.testing.assert_allclose(get(e).ravel(), [3, 9, 2])
        e = env("c=children(str2sym('(x+1)^2')); "
                "s=[numel(c) strcmp(c{1}.SymExpr,'x + 1') "
                "c{2}.SymValue];")
        np.testing.assert_allclose(get(e).ravel(), [2, 1, 2])
        e = env("x=sym('x'); q=(x>0); "
                "s=strcmp(q.SymExpr,'x > 0');")
        np.testing.assert_allclose(get(e).ravel(), [1])

    def test_d1_pin_command_form_syms(self):
        # Paid at step 1507: command form syms x reaches the
        # builtin (corpus48 Lec_4 opens with syms x z).
        e = env("syms x685cmd; s=strcmp(x685cmd.SymExpr,"
                "'x685cmd');")
        np.testing.assert_allclose(get(e).ravel(), [1])

    # ----- D2: diff/int/gradient/factor/simplify -----
    def test_d2_symbolic_dispatch_numeric_kept(self):
        e = env("d=diff(str2sym('x^3'),sym('x'),2); "
                "s=[strcmp(d.SymExpr,'6*x') diff([1 4 9]) "
                "int(str2sym('x^2'),sym('x'),0,3).SymValue "
                "factor(360)];")
        np.testing.assert_allclose(
            get(e).ravel(), [1, 3, 5, 9, 2, 2, 2, 3, 3, 5])
        e = env("s=strcmp(int(str2sym('sin(x)'),sym('x'))"
                ".SymExpr,'-cos(x)');")
        np.testing.assert_allclose(get(e).ravel(), [1])
        e = env("g=gradient(str2sym('x^2*y'),{'x','y'}); "
                "s=[numel(g) strcmp(g{1}.SymExpr,'2*x*y')];")
        np.testing.assert_allclose(get(e).ravel(), [2, 1])
        e = env("f=factor(str2sym('x^2-1')); "
                "s=subs(f,sym('x'),3).SymValue;")
        np.testing.assert_allclose(get(e).ravel(), [8])
        e = env("s=strcmp(simplify(str2sym("
                "'sin(x)^2+cos(x)^2')).SymExpr,'1');")
        np.testing.assert_allclose(get(e).ravel(), [1])

    @unittest.expectedFailure
    def test_d2_pin_nonelementary_int(self):
        e = env("s=int(str2sym('exp(x^2)'),sym('x')).SymExpr;")
        self.assertIn("erfi", e["s"])

    # ----- D3: dsolve, symsum Inf, exact limit -----
    def test_d3_dsolve_symsum_limit(self):
        e = env("syms('y685t(x)'); "
                "y=dsolve(diff(y685t,sym('x'))==y685t, "
                "str2sym('y685t(0)==3')); "
                "s=subs(y,sym('x'),1).SymValue;")
        np.testing.assert_allclose(get(e).ravel(), [3 * math.e])
        e = env("s=[symsum(str2sym('(1/2)^k'),sym('k'),0,"
                "sym('Inf')).SymValue "
                "limit(str2sym('sin(x)/x'),sym('x'),0)"
                ".SymValue];")
        np.testing.assert_allclose(get(e).ravel(), [2, 1])

    @unittest.expectedFailure
    def test_d3_pin_nonlinear_dsolve(self):
        e = env("syms('y685n(x)'); "
                "s=dsolve(diff(y685n,sym('x'))==y685n^2)"
                ".SymExpr;")
        self.assertIn("C1", e["s"])

    # ----- D4: matlabFunction handle, pretty -----
    def test_d4_matlab_function_and_pretty(self):
        e = env("f=matlabFunction(str2sym('x^2')); "
                "s=[f(3) f([1 2])];")
        np.testing.assert_allclose(get(e).ravel(), [9, 1, 4])
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "mf685")
            e = env("f=matlabFunction(str2sym('x^2'),"
                    f"'File','{path}'); s=f(2);")
            np.testing.assert_allclose(get(e).ravel(), [4])
            with open(path + ".m", encoding="utf-8") as fh:
                self.assertIn("function out = mf685(x)",
                              fh.read())
        e = env("s=pretty(str2sym('(x+1)/(x+2)'));")
        self.assertIn("-----", e["s"])

    @unittest.expectedFailure
    def test_d4_pin_solve_system_sym_struct(self):
        # Basket-pinned: system solutions are strings, not
        # sym structs.
        e = env("S=solve({'x+y==1','x-y==3'},{'x','y'}); s=1;")
        self.assertIsInstance(e["S"].data[0][0]["x"], dict)

    # ----- D5: assumptions and sympref -----
    def test_d5_assumptions_filter_and_pref(self):
        e = env("assume(sym('x685d5'),'positive'); "
                "r=solve(str2sym('x685d5^2-4'),"
                "sym('x685d5')); s=numel(r); "
                "assume(sym('x685d5'),'clear');")
        np.testing.assert_allclose(get(e).ravel(), [1])
        e = env("assume(sym('x685d5'),'positive'); "
                "s=strcmp(simplify(str2sym("
                "'sqrt(x685d5^2)')).SymExpr,'x685d5'); "
                "assume(sym('x685d5'),'clear');")
        np.testing.assert_allclose(get(e).ravel(), [1])
        e = env("sympref('HeavisideAtOrigin',0); "
                "s=heaviside(0).SymValue; "
                "sympref('HeavisideAtOrigin',1/2);")
        np.testing.assert_allclose(get(e).ravel(), [0])
        e = env("s=heaviside(0).SymValue;")
        np.testing.assert_allclose(get(e).ravel(), [0.5])

    @unittest.expectedFailure
    def test_d5_pin_other_symprefs(self):
        e = env("s=sympref('FourierParameters');")
        self.assertIn("s", e)

    # ----- D6: Decimal vpa -----
    def test_d6_vpa_arbitrary_precision(self):
        e = env("s=vpa(sym('pi'),50).SymExpr;")
        self.assertTrue(e["s"].startswith(
            "3.1415926535897932384626433832795028841971693993751"))
        e = env("s=vpa(str2sym('sqrt(2)'),40).SymExpr;")
        self.assertTrue(e["s"].startswith(
            "1.414213562373095048801688724209698078570"))

    @unittest.expectedFailure
    def test_d6_pin_vpa_special_functions(self):
        e = env("s=vpa(str2sym('gamma(1/2)'),40).SymExpr;")
        self.assertTrue(e["s"].startswith(
            "1.772453850905516027298167483341145182798"))

    # ----- D7: transforms -----
    def test_d7_transforms(self):
        e = env("F=fourier(str2sym('exp(-t^2)')); "
                "s=subs(F,sym('w'),0).SymValue;")
        np.testing.assert_allclose(get(e).ravel(),
                                   [math.sqrt(math.pi)])
        e = env("f=iztrans(str2sym('z/(z-2)'),sym('z'),"
                "sym('n')); s=subs(f,sym('n'),3).SymValue;")
        np.testing.assert_allclose(get(e).ravel(), [8])
        e = env("F=ztrans(str2sym('exp(2*n)'),sym('n'),"
                "sym('z')); s=subs(F,sym('z'),10).SymValue;")
        np.testing.assert_allclose(
            get(e).ravel(), [10 / (10 - math.e ** 2)])
        e = env("f=ilaplace(str2sym('1/(s^2+2*s+5)'),"
                "sym('s'),sym('t')); "
                "s=subs(f,sym('t'),0.5).SymValue;")
        np.testing.assert_allclose(
            get(e).ravel(),
            [0.5 * math.exp(-0.5) * math.sin(1.0)], rtol=1e-9)
        e = env("F=laplace(str2sym('sin(2*t+1)'),sym('t'),"
                "sym('s')); s=subs(F,sym('s'),3).SymValue;")
        want = (2 * math.cos(1) + 3 * math.sin(1)) / 13
        np.testing.assert_allclose(get(e).ravel(), [want],
                                   rtol=1e-12)

    @unittest.expectedFailure
    def test_d7_pin_fourier_polynomial(self):
        e = env("s=fourier(str2sym('t^2')).SymExpr;")
        self.assertIn("dirac", e["s"])

    # ----- D8: piecewise sym cond, callable symfun -----
    def test_d8_piecewise_and_symfun_call(self):
        e = env("s=[subs(piecewise(sym('x')>0,1,-1),"
                "sym('x'),-2).SymValue "
                "subs(piecewise(sym('x')>0,1,-1),"
                "sym('x'),2).SymValue];")
        np.testing.assert_allclose(get(e).ravel(), [-1, 1])
        e = env("f=symfun(str2sym('x^2'),{'x'}); "
                "s=f(2).SymValue;")
        np.testing.assert_allclose(get(e).ravel(), [4])

    @unittest.expectedFailure
    def test_d8_pin_dotted_names(self):
        # Engine boundary: dotted names do not reach
        # BUILTINS (sym.empty, sym.*).
        self.assertIn("sym.empty", mr.BUILTINS)


if __name__ == "__main__":
    unittest.main(verbosity=2)
