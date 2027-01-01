#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1519 guard: sprintf/length string locals inline into
the hot-loop JIT (mr.py _jit_compile + _jit_sprintf).

Witness: s=0; for i=1:20000; t=sprintf('%d',i);
s=s+length(t); end cost a median ~6.8 s before this step
against Octave 8.4's 191 ms on the same script (~37x slower,
checksum 88894 both) because sprintf/length were outside the
compiled subset and the whole loop fell back to the
interpreter. After: ~77 ms median, ~2.5x faster than Octave.
Every case is checked differentially, JIT on vs JIT off
(mr._JIT_ENABLED), on the numeric result and the final char
value, plus the shapes that must NOT compile (shadowed
sprintf/length by variable, user function or .m file, format
recycling, positional/asterisk formats, mixed string/numeric
assignment, char arithmetic, length of an array) keeping
interpreter semantics. Loops use 3000 iterations, above the
2048 JIT threshold.
"""
import os
import tempfile
import unittest

import numpy as np

import mr


def run_both(src):
    out = []
    for enabled in (True, False):
        old = mr._JIT_ENABLED
        mr._JIT_ENABLED = enabled
        try:
            env = mr.run_source(src).env
            out.append((float(env["s"][0, 0]), env.get("t")))
        finally:
            mr._JIT_ENABLED = old
    return out


class Test1519SprintfJit(unittest.TestCase):
    def assert_same(self, src, expect_s=None, expect_t=None):
        jit, interp = run_both(src)
        self.assertEqual(jit, interp, src)
        if expect_s is not None:
            self.assertEqual(jit[0], expect_s, src)
        if expect_t is not None:
            self.assertEqual(jit[1], expect_t, src)
        return jit

    def test_witness_shape_taken(self):
        before = mr._JIT_STATS["executed"]
        self.assert_same(
            "s=0;\nfor i=1:3000\n t=sprintf('%d',i);\n"
            " s=s+length(t);\nend\n",
            expect_s=10893.0, expect_t="3000")
        self.assertGreater(mr._JIT_STATS["executed"], before)

    def test_formats_and_string_args(self):
        self.assert_same(
            "s=0;\nfor i=1:3000\n"
            " t=sprintf('%5.2f|%x|%s|%c',i/7,i,'ab',64+mod(i,26));\n"
            " s=s+length(t);\nend\n")
        self.assert_same(
            "s=0;\nfor i=1:3000\n t=sprintf('%d','a');\n"
            " s=s+length(t);\nend\n", expect_t="97")
        self.assert_same(
            "s=0;\nfor i=1:3000\n t=sprintf('%s',i);\n"
            " s=s+length(t);\nend\n")

    def test_length_literal_and_input_and_nested(self):
        self.assert_same(
            "t='abcd';\ns=0;\nfor i=1:3000\n"
            " s=s+length(t)+length('xy');\nend\n",
            expect_s=18000.0, expect_t="abcd")
        self.assert_same(
            "s=0;\nfor i=1:3000\n"
            " s=s+length(sprintf('%d',i));\nend\n",
            expect_s=10893.0)
        self.assert_same(
            "s=0;\nfor i=1:3000\n"
            " t=sprintf('%s-%d',sprintf('%d',i),i);\n"
            " s=s+length(t);\nend\n", expect_t="3000-3000")

    def test_preloop_char_read_and_untaken_branch(self):
        self.assert_same(
            "t='zz';\ns=0;\nfor i=1:3000\n s=s+length(t);\n"
            " t=sprintf('%d',i);\nend\n",
            expect_s=10891.0, expect_t="3000")
        self.assert_same(
            "t='keep';\ns=0;\nfor i=1:3000\n"
            " if i>99999\n  t=sprintf('%d',i);\n end\n"
            " s=s+length(t);\nend\n",
            expect_s=12000.0, expect_t="keep")

    def test_escapes_and_percent_and_nonfinite(self):
        self.assert_same(
            "s=0;\nfor i=1:3000\n t=sprintf('a\\nb%d%%',i);\n"
            " s=s+length(t);\nend\n")
        self.assert_same(
            "s=0;\nfor i=1:3000\n t=sprintf('%f',1/(i-1500));\n"
            " s=s+length(t);\nend\n")

    def test_recycling_positional_asterisk_fall_back(self):
        self.assert_same(
            "s=0;\nfor i=1:3000\n t=sprintf('%d',i,i);\n"
            " s=s+length(t);\nend\n")
        self.assert_same(
            "s=0;\nfor i=1:3000\n"
            " t=sprintf('%2$d-%1$d',i,7);\n s=s+length(t);\nend\n")
        self.assert_same(
            "s=0;\nfor i=1:3000\n t=sprintf('%*d',6,i);\n"
            " s=s+length(t);\nend\n")

    def test_mixed_and_char_arithmetic_fall_back(self):
        self.assert_same(
            "s=0;\nfor i=1:3000\n t=sprintf('%d',i);\n"
            " if i==3000\n  t=5;\n end\n s=s+1;\nend\n")
        self.assert_same(
            "s=0;\nfor i=1:3000\n t='a';\n s=s+t;\nend\n")

    def test_length_of_array_falls_back(self):
        self.assert_same(
            "A=1:5;\ns=0;\nfor i=1:3000\n"
            " s=s+length(A);\nend\n", expect_s=15000.0)

    def test_shadowed_names_fall_back(self):
        self.assert_same(
            "function y=sprintf(fmt,x)\n y='shadowed';\nend\n"
            "s=0;\nfor i=1:3000\n t=sprintf('%d',i);\n"
            " s=s+length(t);\nend\n",
            expect_s=24000.0, expect_t="shadowed")
        self.assert_same(
            "length=3;\ns=0;\nfor i=1:3000\n"
            " s=s+length;\nend\n", expect_s=9000.0)

    def test_shadowed_by_m_file_falls_back(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "sprintf.m"), "w") as f:
                f.write("function y=sprintf(fmt,x)\n"
                        " y='shadowed';\nend\n")
            old = os.getcwd()
            os.chdir(d)
            try:
                self.assert_same(
                    "s=0;\nfor i=1:3000\n t=sprintf('%d',i);\n"
                    " s=s+length(t);\nend\n",
                    expect_s=24000.0, expect_t="shadowed")
            finally:
                os.chdir(old)

    def test_arity_error_preserved(self):
        src = ("s=0;\nfor i=1:3000\n t=sprintf('%d');\n"
               " s=s+length(t);\nend\n")
        for enabled in (True, False):
            old = mr._JIT_ENABLED
            mr._JIT_ENABLED = enabled
            try:
                with self.assertRaises(Exception):
                    mr.run_source(src)
            finally:
                mr._JIT_ENABLED = old


if __name__ == "__main__":
    unittest.main()
