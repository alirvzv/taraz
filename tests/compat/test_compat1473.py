#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1473: documented command form `makedist -reset`.

Step 1472 built the bare `list = makedist` form and
`makedist('-reset')`, but left the documented command syntax
`makedist -reset` as a named remainder: it parsed as subtraction
and errored with "undefined variable: reset", and
`makedist Normal` errored as two statements.  Step 1473 adds
`makedist` to the parser's command-syntax word lists in mr.py
(the compatibility lane owns mr.py), so both forms parse as
makedist('-reset') / makedist('Normal').

Oracle: MathWorks makedist page -- `list = makedist` returns the
cell array of distributions makedist can create and
`makedist -reset` resets that list; the list itself is guarded
against reality by tests/statistics/test_vertical1472.py (every
name really creates an object).  Here we guard only the parse:
command form equals the parenthesised form, unknown command
arguments still error by name, and the non-command readings
stay put -- assignment RHS is still subtraction, a user
variable named makedist still subtracts with no space, and
`a b` is still a parse error.
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


class Test1473(unittest.TestCase):
    def test_command_reset_runs_and_list_unchanged(self):
        # Gholam: فرم دستوری مستند باید اجرا شود و فهرست پس از
        # آن همان ۳۲ نام گام ۱۴۷۲ باشد.
        e = env("makedist -reset; y=makedist; n=numel(y)")
        self.assertEqual(float(np.asarray(e["n"], dtype=float).ravel()[0]), 32.0)
        names = [str(c) for row in e["y"].data for c in row]
        self.assertEqual(names[0], "Beta")
        self.assertEqual(names[-1], "Weibull")
        self.assertIn("Normal", names)

    def test_command_name_form(self):
        # Gholam: `makedist Normal` همان makedist('Normal') است؛
        # شیء ساخته می‌شود و خطا نمی‌دهد.
        env("makedist Normal")
        env("makedist -reset")

    def test_unknown_command_argument_errors_by_name(self):
        with self.assertRaises(EvalError):
            env("makedist -bogus")
        with self.assertRaises(EvalError):
            env("makedist Bogus")

    def test_non_command_readings_unchanged(self):
        # Assignment RHS is not command syntax in MATLAB.
        with self.assertRaises(EvalError):
            env("y=makedist -reset")
        # A user variable named makedist still subtracts.
        e = env("makedist=10; reset=3; y=makedist-reset")
        self.assertEqual(float(np.asarray(e["y"], dtype=float).ravel()[0]), 7.0)
        e = env("makedist=10; y=makedist-3")
        self.assertEqual(float(np.asarray(e["y"], dtype=float).ravel()[0]), 7.0)
        # Bare two-word statements stay a parse error.
        with self.assertRaises(Exception):
            env("a b")


if __name__ == "__main__":
    unittest.main()
