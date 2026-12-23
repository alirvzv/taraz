#!/usr/bin/env python3
"""Guard for mean() in the AOT subset (Plan-2 speed axis).

mean is the reduction beside sum: a vector mean and mean(a,'all')
are scalars, b = mean(a,1) / mean(a,2) is an array assignment.
Before this step every form fell back to the interpreter
("call mean" / "assigned name also called: b"), so a hot loop
averaging a vector never compiled. The compiled forms mirror
sum exactly: long-double accumulation rounded once, divided by
the count in long double, so mean([1e308 1e308]) is 1e308 and
not inf, as the interpreter's _accurate_sum(divide=count) gives.
A matrix mean(a) with no dimension is a row vector in MATLAB
(step 110), so it falls back at run time; 'omitnan', a
non-literal or out-of-range dimension, and an empty dimension
in the assignment form stay with the interpreter too.
"""
import math
import shutil
import unittest

from aot import run_aot
from mr import run_source

CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


@unittest.skipUnless(CC, "no C compiler on this machine")
class TestAotMean(unittest.TestCase):
    def check(self, src, expected, path="compiled"):
        value, got_path = run_aot(src, "r")
        self.assertEqual(got_path, path, src)
        interp = float(run_source(src).env["r"].ravel()[0])
        if math.isnan(expected):
            self.assertTrue(math.isnan(value), src)
            self.assertTrue(math.isnan(interp), src)
        else:
            # Exact equality, not closeness: same long-double
            # accumulation and one rounding in both paths.
            self.assertEqual(value, expected, src)
            self.assertEqual(value, interp, src)

    def test_vector_and_all_forms(self):
        self.check("a=[2 3 4]; r=mean(a);", 3.0)
        self.check("a=[2;3;4]; r=mean(a);", 3.0)
        self.check("a=[5]; r=mean(a);", 5.0)
        self.check("a=[2 3;4 5]; r=mean(a,'all');", 3.5)
        self.check("a=[0.1 0.2 0.3]; r=mean(a);", 0.2)

    def test_dim_assignment_forms(self):
        self.check("a=[2 3;4 5]; b=mean(a,1); r=b(1)*1000+b(2);",
                   3004.0)
        self.check("a=[2 3;4 5]; b=mean(a,2); r=b(1)*1000+b(2);",
                   2504.5)
        # In place: the source is read before it is replaced.
        self.check("a=[2 3;4 5]; a=mean(a,1); r=a(1)*1000+a(2);",
                   3004.0)
        self.check("a=[1 2 3]; b=mean(a,1); r=b(1)*100+b(2)*10+b(3);",
                   123.0)

    def test_edge_values(self):
        # Divided in long double before rounding: not inf.
        self.check("a=[1e308 1e308]; r=mean(a);", 1e308)
        self.check("a=zeros(1,0); r=mean(a);", math.nan)
        self.check("a=[1 0/0 3]; r=mean(a);", math.nan)
        self.check("a=[1 1/0]; r=mean(a);", math.inf)
        self.check("a=[1/0 -1/0]; r=mean(a);", math.nan)

    def test_hot_loop(self):
        self.check(
            "r=0; for k=1:100, a=[k k+1 k+2]; r=r+mean(a); end",
            5150.0)

    def test_fallbacks_stay_with_interpreter(self):
        # Matrix mean(a) is a row vector: runtime fallback.
        self.check("a=[2 3;4 5]; b=mean(a); r=b(1)*1000+b(2);",
                   3004.0, path="interpreter")
        # 'omitnan' and dim 3 are not compiled.
        self.check("a=[1 0/0 3]; r=mean(a,'omitnan');", 2.0,
                   path="interpreter")
        self.check("a=[2 3;4 5]; b=mean(a,3); r=b(1,1);", 2.0,
                   path="interpreter")
        # Empty dimension in assignment form: NaN row, interpreter.
        self.check("a=zeros(0,3); b=mean(a,1); r=b(1);", math.nan,
                   path="interpreter")


if __name__ == "__main__":
    unittest.main()
