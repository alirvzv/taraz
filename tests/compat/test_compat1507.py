#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1507 guard: elementary dispatch on sym + ezplot/fplot.

Witness: corpus48 Lec_4_symbolic.m died at line 3 f=sin(x)
after `syms x z` -- the ext symbolic layer (steps 682/685)
had syms/solve/expand/simplify, but sin/cos/... did not
dispatch on a sym at all and ezplot did not exist.  Now
sin(x) on a sym returns a core SymExpr, operators/diff/
double work on it, the ext layer accepts it back through
its text (simplify/solve keep one owner), and
ezplot('sin(2*x)', [-pi pi]) registers a real plot series.
Expected values below are hand-computed (sin^2-cos^2 over
sin-cos is sin+cos; derivative of sin(x^2) is 2*x*cos(x^2),
checked numerically at x=0.7 against 2*0.7*cos(0.49)).
"""
import math
import unittest

import mr


def env(src):
    return mr.run_source(src).env


def text(v):
    return mr.format_value(v)


class Test1507(unittest.TestCase):
    def test_sin_of_sym_stays_symbolic(self):
        e = env("syms x; f = sin(x); g = cos(x); h = exp(x);")
        self.assertEqual(text(e["f"]), "sin(x)")
        self.assertEqual(text(e["g"]), "cos(x)")
        self.assertEqual(text(e["h"]), "exp(x)")

    def test_lec4_simplify_trig_cancels(self):
        e = env("syms x; s = simplify("
                "((sin(x))^2-(cos(x))^2)/(sin(x)-cos(x)));")
        self.assertEqual(text(e["s"]), "cos(x) + sin(x)")

    def test_simplify_rational_and_zero(self):
        e = env("syms x z; a = simplify((x^3-z^3)/(x-z));"
                " b = simplify((x^5-x^5)/(x-z));")
        # ext simplify owns the struct path; value checked by
        # substitution through subs, not by text shape
        e2 = env("syms x z; a = simplify((x^3-z^3)/(x-z));"
                 " v = subs(a, x, 5); w = subs(v, z, 2);")
        self.assertEqual(float(e2["w"].data[0][0]["SymValue"][0, 0]),
                         39.0)  # 25 + 10 + 4
        self.assertEqual(text(e["b"]), "0")

    def test_diff_and_double_of_symexpr(self):
        e = env("syms x; d = diff(sin(x^2), x);"
                " v = double(subs(d, x, sym(7)/10));")
        self.assertAlmostEqual(float(e["v"][0, 0]),
                               2 * 0.7 * math.cos(0.49), places=12)

    def test_solve_accepts_symexpr_equation(self):
        # polynomial equation through the ext solve owner
        e = env("syms x; r = solve(x^2 - 4*x + 4 == 0);"
                " s = numel(r);")
        self.assertGreaterEqual(float(e["s"][0, 0]), 1)

    def test_ezplot_string_registers_series(self):
        e = env("ezplot('sin(2*x)', [-pi pi]); hold on;"
                " ezplot('sin(x)', [-pi pi]);"
                " h = findall(gcf,'Type','line'); n = numel(h);"
                " xd = get(h(1),'XData'); yd = get(h(1),'YData');")
        self.assertEqual(float(e["n"][0, 0]), 2)
        xs = [float(v) for v in e["xd"].ravel()]
        ys = [float(v) for v in e["yd"].ravel()]
        self.assertAlmostEqual(min(xs), -math.pi, places=9)
        self.assertAlmostEqual(max(xs), math.pi, places=9)
        # one of the two series is sin(2x): peak ~1 either way,
        # and YData really is a sine of XData (sin or sin2x)
        self.assertGreater(max(ys), 0.999)
        err = min(
            max(abs(y - math.sin(x)) for x, y in zip(xs, ys)),
            max(abs(y - math.sin(2 * x)) for x, y in zip(xs, ys)))
        self.assertLess(err, 1e-9)

    def test_fplot_handle_and_sym(self):
        e = env("fplot(@(t) t.^2, [0 2]);"
                " h = findall(gcf,'Type','line');"
                " yd = get(h(1),'YData');")
        self.assertAlmostEqual(float(max(e["yd"].ravel())), 4.0,
                               places=9)
        e = env("syms x; ezplot(x^2, [0 3]);"
                " h = findall(gcf,'Type','line');"
                " yd = get(h(1),'YData');")
        self.assertAlmostEqual(float(max(e["yd"].ravel())), 9.0,
                               places=9)

    def test_numeric_elementary_unchanged(self):
        e = env("a = sin(0); b = cos(0); c = sqrt(16);")
        self.assertEqual(float(e["a"][0, 0]), 0.0)
        self.assertEqual(float(e["b"][0, 0]), 1.0)
        self.assertEqual(float(e["c"][0, 0]), 4.0)


if __name__ == "__main__":
    unittest.main()
