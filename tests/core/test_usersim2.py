#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: second simulated-new-user run (2026-12-28, notes/usersim/).

Frictions found from a clean PyPI install, docs only, and closed:
eoq/mm1 wrong argument counts died with the cryptic matrix-index
error, eoq(-100,50,2) returned NaN and leaked a Python
RuntimeWarning with a source path, and the first-hour MATLAB
commands who/clc/input were undefined outside the REPL (who/clc
existed only as REPL session commands, input not at all).
"""
import io
import unittest
from contextlib import redirect_stdout
from unittest import mock

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


def out(src):
    return run_source(src).output


class EoqMm1Errors(unittest.TestCase):
    def test_eoq_value_unchanged(self):
        e = env("q = eoq(10000, 50, 2);")
        self.assertAlmostEqual(float(e["q"][0, 0]), 707.1067811865476)

    def test_eoq_wrong_arity_names_the_form(self):
        with self.assertRaises(Exception) as cm:
            env("q = eoq(10000, 50);")
        self.assertIn("eoq(D, S, H)", str(cm.exception))
        self.assertIn("2 داده شد", str(cm.exception))

    def test_eoq_extra_argument_is_not_silently_swallowed(self):
        # usersim 2026-12-29: on PyPI 2.0.0a1 this returned 707.107
        # with no warning; the repo must reject it and name both
        # the expected and the given argument counts.
        with self.assertRaises(Exception) as cm:
            env("q = eoq(10000, 50, 2, 99);")
        self.assertIn("eoq سه ورودی می‌خواهد", str(cm.exception))
        self.assertIn("4 داده شد", str(cm.exception))
        self.assertIn("eoq(D, S, H)", str(cm.exception))

    def test_eoq_negative_is_domain_error_not_nan(self):
        with self.assertRaises(Exception) as cm:
            env("q = eoq(-100, 50, 2);")
        self.assertIn("eoq", str(cm.exception))

    def test_eoq_zero_holding_cost(self):
        with self.assertRaises(Exception):
            env("q = eoq(100, 50, 0);")

    def test_mm1_value_unchanged(self):
        e = env("r = mm1(8, 10);")
        np.testing.assert_allclose(
            np.asarray(e["r"], dtype=float),
            [[0.8, 4.0, 3.2, 0.5, 0.4]])

    def test_mm1_wrong_arity_names_the_form(self):
        with self.assertRaises(Exception) as cm:
            env("r = mm1(8);")
        self.assertIn("mm1(lambda, mu)", str(cm.exception))

    def test_mm1_unstable_and_negative(self):
        for src in ("r = mm1(10, 8);", "r = mm1(-1, 8);",
                    "r = mm1(8, 0);"):
            with self.assertRaises(Exception, msg=src):
                env(src)


class FirstHourCommands(unittest.TestCase):
    def test_who_in_script_lists_variables(self):
        self.assertIn("A  demand",
                      out("demand = 5; A = [1 2]; who"))

    def test_who_with_output_returns_cell(self):
        e = env("x = 1; n = who; first = n{1};")
        self.assertEqual(e["first"], "x")

    def test_clc_is_silent_noop_in_script(self):
        self.assertEqual(out("clc; disp(1)"), ["1"])

    def test_input_numeric(self):
        with mock.patch.object(_sys, "stdin", io.StringIO("21\n")):
            with redirect_stdout(io.StringIO()):
                e = env("n = input('n? '); d = n * 2;")
        self.assertEqual(float(e["d"][0, 0]), 42.0)

    def test_input_string_and_matrix(self):
        with mock.patch.object(_sys, "stdin",
                               io.StringIO("sara\n")):
            with redirect_stdout(io.StringIO()):
                e = env("s = input('name? ', 's');")
        self.assertEqual(e["s"], "sara")
        with mock.patch.object(_sys, "stdin",
                               io.StringIO("[1 2 3]\n")):
            with redirect_stdout(io.StringIO()):
                e = env("v = input('v? '); t = sum(v);")
        self.assertEqual(float(e["t"][0, 0]), 6.0)

    def test_input_eof_is_named_error(self):
        with mock.patch.object(_sys, "stdin", io.StringIO("")):
            with redirect_stdout(io.StringIO()):
                with self.assertRaises(Exception) as cm:
                    env("n = input('n? ');")
        self.assertIn("EOF", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
