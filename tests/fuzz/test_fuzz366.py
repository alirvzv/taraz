#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 366 guard: string/text family fuzz (fuzz366_scratch.py,
19932 elements, 3069 cases, 3 seeds, Python str/re + documented
MathWorks contract): 1802 mismatched before ext_fuzz366, 1760
after; the delta is the three missing documented names strvcat,
formattedDisplayText and evalc.  The residue is catalogued
D1-D8 in fuzz366-fa.md and pinned here as expectedFailure.
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def val(src, var="x"):
    return np.asarray(env(src)[var], dtype=float)


class TestNewNames366(unittest.TestCase):
    def test_exist(self):
        for name in ("strvcat", "formattedDisplayText", "evalc"):
            self.assertEqual(
                val("x=exist('%s');" % name)[0, 0], 5, name)

    def test_strvcat_pads_and_ignores_empty(self):
        # Gholam: strvcat now returns a real CharArray matrix (D8
        # closed), not the old newline-joined string, so pin
        # .data/shape plus the double/cellstr views of the matrix.
        x = env("x=strvcat('ab','c');")["x"]
        self.assertIsInstance(x, mr.CharArray)
        self.assertEqual(x.data, [["ab"], ["c "]])
        self.assertEqual(x.shape, (2, 2))
        self.assertEqual(
            val("x=double(strvcat('ab','c'));").tolist(),
            [[97, 98], [99, 32]])
        self.assertEqual(
            env("x=cellstr(strvcat('ab','c'));")["x"].data,
            [["ab"], ["c"]])
        # Empty rows are ignored: '' contributes no row at all.
        # Gholam: a single remaining row is a plain char row
        # (1x2 'ab'), the same representation as a char literal.
        x = env("x=strvcat('','ab');")["x"]
        self.assertEqual(x, "ab")
        self.assertEqual(
            val("x=size(strvcat('','ab'));").tolist(), [[1, 2]])
        x = env("x=strvcat({'a','bcd'});")["x"]
        self.assertIsInstance(x, mr.CharArray)
        self.assertEqual(x.data, [["a  "], ["bcd"]])
        self.assertEqual(x.shape, (2, 3))
        with self.assertRaises(mr.EvalError):
            env("x=strvcat();")

    def test_formatted_display_text(self):
        t = env("x=formattedDisplayText(3.14);")["x"]
        self.assertIsInstance(t, mr.StringArray)
        self.assertIn("3.14", t.data[0][0])
        t = env("x=formattedDisplayText(true,"
                "'UseTrueFalseForLogical',true);")["x"]
        self.assertEqual(t.data[0][0], "true")
        with self.assertRaises(mr.EvalError):
            env("x=formattedDisplayText(1,'Bogus',1);")

    def test_evalc(self):
        self.assertIn("42", env("x=evalc('disp(42)');")["x"])
        e = env("[r,x]=evalc('1+2');")
        self.assertEqual(float(np.asarray(e["x"]).ravel()[0]), 3.0)
        self.assertIn("3", e["r"])
        with self.assertRaises(mr.EvalError):
            env("x=evalc(1);")

    def test_text_core_spot_checks(self):
        # reference-verified spot values from the fuzz sections
        self.assertEqual(
            val("x=strfind('aaaa','aa');").ravel().tolist(),
            [1, 2, 3])
        self.assertEqual(
            env("x=strsplit('a,,b',',');")["x"].data, [["a", "b"]])
        self.assertEqual(
            env("x=sprintf('%.2f|%x',3.14159,255);")["x"],
            "3.14|ff")
        self.assertEqual(
            env("x=regexprep('a12b3','(\\d+)','<$1>');")["x"],
            "a<12>b<3>")


class TestCatalogued366(unittest.TestCase):
    def test_d1_num2str_precision(self):
        self.assertEqual(env("x=num2str(3.14159,3);")["x"], "3.14")

    # D2 closed step 373
    def test_d2_num2str_default(self):
        self.assertEqual(env("x=num2str(pi);")["x"], "3.1416")
        self.assertEqual(env("x=num2str(eps);")["x"], "2.2204e-16")

    # D3 closed step 373
    def test_d3_sprintf_conversions(self):
        self.assertEqual(env("x=sprintf('%d','a');")["x"], "97")
        self.assertEqual(env("x=sprintf('%s',65);")["x"], "A")
        # Gholam: step 1088's guarded decision (compat1088) --
        # a negative value under %u prints in %e form, not as a
        # wrapped uint32; the old 4294967295 pin is superseded.
        self.assertEqual(env("x=sprintf('%u',-1);")["x"],
                         "-1.000000e+00")
        self.assertEqual(
            env("x=sprintf('%2$s %1$s','a','b');")["x"], "b a")
        self.assertEqual(env(r"x=sprintf('a\nb');")["x"], "a\nb")

    def test_d4_strsplit_ends(self):
        self.assertEqual(env("x=strsplit(',a,',',');")["x"].data,
                         [["", "a", ""]])
        self.assertEqual(env("x=strsplit(' a b ');")["x"].data,
                         [["", "a", "b", ""]])

    def test_d5_strsplit_matches(self):
        e = env("[x,m]=strsplit('a,,b',',');")
        self.assertEqual(e["m"].data, [[",,"]])

    def test_d6_str2num_negative(self):
        self.assertEqual(val("x=str2num('[1 -2]');").ravel().tolist(),
                         [1, -2])

    # D7 closed step 373
    def test_d7_empty_shapes(self):
        self.assertEqual(val("x=size(strfind('bb','a'));")
                         .ravel().tolist(), [0, 0])
        self.assertEqual(
            val("x=size(regexp('cd','a','match'));")
            .ravel().tolist(), [1, 0])
        self.assertEqual(val("x=size(isletter(''));")
                         .ravel().tolist(), [0, 0])

    # D8 closed: strvcat returns a real char matrix now, so the
    # expectedFailure pin is stale (Gholam).
    def test_d8_strvcat_matrix(self):
        self.assertEqual(val("x=size(strvcat('ab','c'));")
                         .ravel().tolist(), [2, 2])


if __name__ == "__main__":
    unittest.main()
