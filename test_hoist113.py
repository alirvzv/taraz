#!/usr/bin/env python3
"""Guard step 113: AOT hoists local functions like MATLAB.

Witness before: test_aot_functions had 2 failures on HEAD --
compiled s=sqrt(4) before a local sqrt definition answered the
builtin 2 while the interpreter answered the local 104, and a
call before its definition fell back expecting an interpreter
error that no longer exists. MathWorks (Local Functions): local
functions are visible throughout the file and take precedence
over functions in other files.
"""
import shutil
import unittest

from aot import run_aot, transpile
from mr import run_source

CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


@unittest.skipUnless(CC, "no C compiler on this machine")
class TestHoisting113(unittest.TestCase):
    def check(self, src, expected):
        value, path = run_aot(src, "s")
        self.assertEqual(path, "compiled")
        self.assertAlmostEqual(value, expected, places=9)
        interp = float(run_source(src).env["s"].ravel()[0])
        self.assertAlmostEqual(value, interp, places=9)

    def test_call_before_definition(self):
        self.check("s=sq(3);\nfunction y=sq(x)\n y=x*x;\nend\n", 9.0)

    def test_local_shadows_builtin_before_definition(self):
        self.check("s=sqrt(4);\nfunction y=sqrt(x)\n y=x+100;\nend\n",
                   104.0)

    def test_loop_calling_later_definition(self):
        self.check("s=0;\nfor i=1:100\n s=s+sq(i);\nend\n"
                   "function y=sq(x)\n y=x*x;\nend\n",
                   100 * 101 * 201 / 6)

    def test_standalone_build_hoists(self):
        c = transpile("s=sq(3);\ndisp(s);\n"
                      "function y=sq(x)\n y=x*x;\nend\n",
                      None, standalone=True)
        self.assertIn("taraz_fn_sq", c)

    def test_assign_then_call_still_falls_back(self):
        # Hoisting must not weaken the shadowing fallback: a
        # variable assignment makes f(3) indexing, not a call.
        from aot import AotUnsupported
        with self.assertRaises(AotUnsupported):
            transpile("s=f(3);\nf=5;\nfunction y=f(x)\n y=x*2;\nend\n",
                      "s")


if __name__ == "__main__":
    unittest.main()
