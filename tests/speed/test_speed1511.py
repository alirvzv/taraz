#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1511 guard: pure scalar user functions and anonymous
handles inline into the hot-loop JIT (mr.py _jit_compile).

Witness: s=s+f(i) over 20000 iterations cost a median
4095 ms (205 us/call) before this step, against 1.6 ms for
the same arithmetic written inline, which the JIT already
compiled.  Every case below is checked differentially:
JIT on vs JIT off (mr._JIT_ENABLED), bit-for-bit on the
result, plus the shapes that must NOT inline (bool output,
if body, caller-workspace read, arity error, shadowed
builtin, reassigned handle) keeping interpreter semantics.
Loops use 3000 iterations, above the 2048 JIT threshold.
"""
import unittest

import numpy as np

import mr


def run_both(src, name="s"):
    """(jit_value, interp_value) for env[name]."""
    out = []
    for enabled in (True, False):
        old = mr._JIT_ENABLED
        mr._JIT_ENABLED = enabled
        try:
            out.append(mr.run_source(src).env[name])
        finally:
            mr._JIT_ENABLED = old
    return out


class Test1511Inline(unittest.TestCase):
    def assert_same(self, src, name="s"):
        jit, interp = run_both(src, name)
        self.assertEqual(type(jit), type(interp), src)
        if isinstance(jit, np.ndarray):
            self.assertEqual(jit.dtype, interp.dtype, src)
            self.assertTrue(
                np.array_equal(jit, interp, equal_nan=True),
                f"{src}: {jit} != {interp}")
        else:
            self.assertEqual(jit, interp, src)
        return jit

    def test_user_function_taken(self):
        before = mr._JIT_STATS["executed"]
        got = self.assert_same(
            "function y=f(x)\n y=x*2+1;\nend\n"
            "s=0;\nfor i=1:3000\n s=s+f(i);\nend\n")
        self.assertEqual(float(got[0, 0]), 9006000.0)
        self.assertGreater(mr._JIT_STATS["executed"], before)

    def test_multi_assign_and_params(self):
        self.assert_same(
            "function y=f(a,b)\n t=a*b;\n a=t+1;\n y=a-b;\nend\n"
            "s=0;\nfor i=1:3000\n s=s+f(i,3);\nend\n")

    def test_nested_user_call_and_math(self):
        self.assert_same(
            "function y=g(x)\n y=sin(x)+pi;\nend\n"
            "function y=f(x)\n y=g(x)*2;\nend\n"
            "s=0;\nfor i=1:3000\n s=s+f(i/100);\nend\n")

    def test_param_shadows_math_name(self):
        self.assert_same(
            "function y=f(sin)\n y=sin*2;\nend\n"
            "s=0;\nfor i=1:3000\n s=s+f(i);\nend\n")

    def test_division_by_zero_is_inf(self):
        got = self.assert_same(
            "function y=f(x)\n y=1/(x-1500);\nend\n"
            "s=0;\nfor i=1:3000\n s=s+f(i);\nend\n")
        self.assertTrue(np.isinf(got[0, 0]))

    def test_complex_constant(self):
        self.assert_same(
            "function y=f(x)\n y=x*i;\nend\n"
            "s=0;\nfor i=1:3000\n s=s+f(i);\nend\n")

    def test_anon_handle_with_capture_snapshot(self):
        # capture is by value at creation: c=100 after must not
        # change the handle, in either tier
        self.assert_same(
            "c=5;\nf=@(x) x*2+c;\nc=100;\n"
            "s=0;\nfor i=1:3000\n s=s+f(i);\nend\n")

    def test_bool_output_not_inlined_but_correct(self):
        got = self.assert_same(
            "function y=f(x)\n y=x>1500;\nend\n"
            "s=false;\nfor i=1:3000\n s=f(i);\nend\n")
        self.assertEqual(got.dtype, np.dtype(bool))
        self.assertTrue(bool(got[0, 0]))

    def test_if_body_falls_back(self):
        self.assert_same(
            "function y=f(x)\n if x>1500\n  y=1;\n else\n"
            "  y=2;\n end\nend\n"
            "s=0;\nfor i=1:3000\n s=s+f(i);\nend\n")

    def test_caller_workspace_not_visible(self):
        # MATLAB functions do not see the caller: q is defined
        # in the script, not in f, so this must error in both
        # tiers, never inline-read the caller's q
        src = ("function y=f(x)\n y=x+q;\nend\nq=7;\n"
               "s=0;\nfor i=1:3000\n s=s+f(i);\nend\n")
        for enabled in (True, False):
            old = mr._JIT_ENABLED
            mr._JIT_ENABLED = enabled
            try:
                with self.assertRaises(Exception):
                    mr.run_source(src)
            finally:
                mr._JIT_ENABLED = old

    def test_arity_error_preserved(self):
        src = ("function y=f(x)\n y=x*2;\nend\n"
               "s=0;\nfor i=1:3000\n s=s+f(i,i);\nend\n")
        for enabled in (True, False):
            old = mr._JIT_ENABLED
            mr._JIT_ENABLED = enabled
            try:
                with self.assertRaises(Exception):
                    mr.run_source(src)
            finally:
                mr._JIT_ENABLED = old

    def test_shadowed_builtin_name_falls_back(self):
        self.assert_same(
            "function y=sin(x)\n y=x+100;\nend\n"
            "s=0;\nfor i=1:3000\n s=s+sin(i);\nend\n")

    def test_array_indexing_unchanged(self):
        self.assert_same(
            "A=1:3000;\ns=0;\n"
            "for i=1:3000\n s=s+A(i);\nend\n")

    def test_handle_reassigned_in_loop(self):
        self.assert_same(
            "f=@(x) x*2;\ns=0;\nfor i=1:3000\n"
            " s=s+f(i);\n f=@(x) x*3;\nend\n")

    def test_deep_chain_falls_back_correctly(self):
        src = "".join(
            f"function y=g{k}(x)\n y=g{k+1}(x)+1;\nend\n"
            for k in range(1, 6))
        src += ("function y=g6(x)\n y=x;\nend\n"
                "s=0;\nfor i=1:3000\n s=s+g1(i);\nend\n")
        self.assert_same(src)


if __name__ == "__main__":
    unittest.main()
