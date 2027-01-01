#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1500 guard: xlim/ylim command syntax + limit modes.

Witness: corpus48 control scripts FBa-08 and FCa-16 both die at
line 205 `ylim padded` — documented MATLAB command syntax that
Taraz's command-word whitelist did not include; and
ylim('padded') leaked a raw Python "could not convert string to
float". Octave parses `ylim padded` as a call (it reached ylim
and failed only on the missing graphics toolkit).
"""
import unittest

import numpy as np

import mr
from mr import EvalError


def run(src):
    return mr.run_source(src).env


P = "plot([1 2 3],[10 20 15]);"


class Test1500(unittest.TestCase):
    def test_command_syntax_padded_tight(self):
        # Gholam: دقیقاً خط ۲۰۵ هر دو اسکریپت کنترل.
        env = run(P + "ylim([0 100]); ylim padded; a = ylim();"
                  "xlim([0 100]); xlim tight; b = xlim();")
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float), [[10, 20]])
        np.testing.assert_allclose(
            np.asarray(env["b"], dtype=float), [[1, 3]])

    def test_string_modes_and_mode_query(self):
        env = run(P + "ylim('padded'); m1 = ylim('mode');"
                  "ylim('manual'); m2 = ylim('mode');"
                  "ylim('auto'); m3 = ylim('mode');")
        self.assertEqual(env["m1"], "auto")
        self.assertEqual(env["m2"], "manual")
        self.assertEqual(env["m3"], "auto")

    def test_manual_freezes_current_limits(self):
        env = run(P + "ylim manual; a = ylim();")
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float), [[10, 20]])

    def test_unknown_mode_persian_error_no_leak(self):
        with self.assertRaises(EvalError) as cm:
            run(P + "ylim('bogus');")
        self.assertIn("حالت ناشناخته", str(cm.exception))

    def test_explicit_limits_unchanged(self):
        env = run(P + "ylim([0 5]); a = ylim();")
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float), [[0, 5]])


if __name__ == "__main__":
    unittest.main()
