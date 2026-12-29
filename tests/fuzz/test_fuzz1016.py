#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1016 guard: string/text functions (Lane 2).

Witness: fuzz/fuzz1016_strings.py (seed 10161016) -- 1,844 cases,
23 mismatches, all in the three defect classes D1-D3 below.  Oracle:
documented MATLAB semantics computed independently in Python (strfind
overlapping; count/strrep/replace/erase non-overlapping; strcmp exact
with trailing spaces significant; split keeps '' pieces and returns a
column cellstr for char input; strsplit CollapseDelimiters=true merges
delimiter runs; strcat strips trailing spaces of CHAR inputs but
preserves them for STRING inputs and accepts cellstr; sprintf recycles
the format column-major and spells Inf/NaN with that capitalization).
Octave is not on this machine, so no Octave oracle this step.
Unverified, deliberately not pinned: strsplit empty end pieces for
leading/trailing delimiters, sprintf %d of non-integers, %u/%x of
negatives, positional %n$, strncmp n=0, empty-pattern strfind/strrep/
count/erase, join cellstr result type, deblank of a trailing tab.

TestStringsGreen pins correct behaviour.  TestStringsDefects1016 pins
D1-D3 as expectedFailure; all three live in mr.py core string code,
which lane 2 may not patch, and ext_fuzz registration cannot override
existing names (see ext_fuzz374), so no lane-2 fix was possible:
  D1 strcat strips trailing spaces of STRING inputs too:
     strcat("a ","b") gives "ab", MATLAB documents "a b" (only char
     inputs are trimmed).  5/30 random string cases.
  D2 strcat rejects cellstr inputs entirely (EvalError), MATLAB
     documents cell arrays of char vectors as a valid input class
     with elementwise concatenation.  10/10 cases.
  D3 sprintf spells non-finite values lowercase: sprintf('%f',Inf)
     gives 'inf' (and 'INF' for %E, 'nan' for NaN); MATLAB gives
     'Inf' / 'NaN' for every float conversion.  8/43 sprintf cases.
"""
import unittest

import numpy as np

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


def text(src, name="x"):
    v = val(src, name)
    if isinstance(v, str):
        return v
    return v.data[0][0]  # StringArray scalar


def cell(src, name="x"):
    return val(src, name).data


class TestStringsGreen(unittest.TestCase):
    def test_strfind_count_overlap(self):
        self.assertEqual(val("x=strfind('aaa','aa')").tolist(), [[1.0, 2.0]])
        self.assertEqual(val("x=count('aaa','aa')").tolist(), [[1.0]])
        self.assertEqual(val("x=strfind('abc','x')").size, 0)
        self.assertEqual(
            [c.tolist() if hasattr(c, "tolist") else c
             for c in cell("x=strfind({'hello','world'},'o')")[0]],
            [[[5.0]], [[2.0]]])

    def test_strrep_replace_erase(self):
        self.assertEqual(text("x=strrep('aaa','a','bb')"), "bbbbbb")
        self.assertEqual(text("x=replace('hello','l','L')"), "heLLo")
        self.assertEqual(text("x=erase('hello','l')"), "heo")
        self.assertEqual(cell("x=strrep({'ab','cd'},'b','Z')"),
                         [["aZ", "cd"]])

    def test_strcmp_family(self):
        self.assertTrue(bool(val("x=strcmp('a','a')")[0, 0]))
        self.assertFalse(bool(val("x=strcmp('a ','a')")[0, 0]))
        self.assertTrue(bool(val("x=strcmpi('Ab','aB')")[0, 0]))
        self.assertTrue(bool(val("x=strncmp('ab','ab',5)")[0, 0]))
        self.assertFalse(bool(val("x=strncmp('ab','abc',5)")[0, 0]))
        self.assertTrue(bool(val("x=strncmpi('Abc','aBd',2)")[0, 0]))
        self.assertEqual(val("x=strcmp({'a','b'},'a')").tolist(),
                         [[True, False]])

    def test_starts_ends_contains(self):
        self.assertTrue(bool(val("x=startsWith('Hello','he','IgnoreCase',true)")[0, 0]))
        self.assertTrue(bool(val("x=endsWith('hello','LO','IgnoreCase',true)")[0, 0]))
        self.assertTrue(bool(val("x=contains('hello',{'x','ell'})")[0, 0]))
        self.assertTrue(bool(val("x=contains('abc','')")[0, 0]))
        self.assertEqual(val("x=contains({'ab','cd'},'b')").tolist(),
                         [[True, False]])

    def test_extract(self):
        self.assertEqual(text("x=extractBefore('hello','ll')"), "he")
        self.assertEqual(text("x=extractAfter('hello','ll')"), "o")
        self.assertEqual(text("x=extractBefore('hello','x')"), "")
        self.assertEqual(text("x=extractBefore('hello',3)"), "he")
        self.assertEqual(text("x=extractAfter('hello',3)"), "lo")

    def test_split_strsplit(self):
        self.assertEqual(cell("x=split('a,,b',',')"), [["a"], [""], ["b"]])
        self.assertEqual(cell("x=split('  a  b ')"), [["a"], ["b"]])
        self.assertEqual(cell("x=strsplit('a,,b',',')"), [["a", "b"]])
        self.assertEqual(
            cell("x=strsplit('a,,b',',','CollapseDelimiters',false)"),
            [["a", "", "b"]])
        self.assertEqual(cell("x=strsplit('a  b')"), [["a", "b"]])

    def test_join_strjoin(self):
        self.assertEqual(text("x=strjoin({'a','b'},'-')"), "a-b")
        self.assertEqual(text("x=strjoin({'a','b'})"), "a b")
        self.assertEqual(text('x=join(["a" "b"],"-")'), "a-b")
        self.assertEqual(text('x=join(["a" "b"])'), "a b")

    def test_case_trim_length_strcat_char(self):
        self.assertEqual(text("x=upper('aBc')"), "ABC")
        self.assertEqual(text("x=lower('aBc')"), "abc")
        self.assertEqual(cell("x=upper({'aB','c'})"), [["AB", "C"]])
        self.assertEqual(text("x=strtrim('  x  ')"), "x")
        self.assertEqual(text("x=deblank('  x  ')"), "  x")
        self.assertEqual(val("x=strlength('abc')").tolist(), [[3.0]])
        self.assertEqual(text("x=strcat('a ','b')"), "ab")  # char: trimmed

    def test_sprintf(self):
        self.assertEqual(text("x=sprintf('%05d|%-5d|',42,42)"),
                         "00042|42   |")
        self.assertEqual(text("x=sprintf('%#x %o',255,8)"), "0xff 10")
        self.assertEqual(text("x=sprintf('%.2f %e',1.5,12345.678)"),
                         "1.50 1.234568e+04")
        self.assertEqual(text("x=sprintf('%d ',[1 2;3 4])"), "1 3 2 4 ")
        self.assertEqual(text("x=sprintf('%10s|','hi')"), "        hi|")
        self.assertEqual(text("x=sprintf('100%%')"), "100%")

    def test_errors(self):
        for src in ("x=strcmp('a',1)", "x=strfind(1,'a')", "x=upper(1)",
                    "x=strncmp('a','a',-1)", "x=extractBefore('abc',0)"):
            with self.assertRaises(Exception, msg=src):
                val(src)


class TestStringsDefects1016(unittest.TestCase):
    # D1-D3 closed step 1020; pins flipped to plain tests.
    def test_d1_strcat_string_trailing_space(self):
        self.assertEqual(text('x=strcat("a ","b")'), "a b")
        self.assertEqual(text('x=strcat("xC","Bc9A ")'), "xCBc9A ")

    def test_d2_strcat_cellstr(self):
        self.assertEqual(cell("x=strcat({'a','b'},{'c','d'})"),
                         [["ac", "bd"]])
        self.assertEqual(cell("x=strcat({'a '},{'b'})"), [["ab"]])

    def test_d3_sprintf_inf_nan_case(self):
        self.assertEqual(text("x=sprintf('%f',Inf)"), "Inf")
        self.assertEqual(text("x=sprintf('%f',-Inf)"), "-Inf")
        self.assertEqual(text("x=sprintf('%g',NaN)"), "NaN")
        self.assertEqual(text("x=sprintf('%E',Inf)"), "Inf")
        self.assertEqual(text("x=sprintf('%10f|',Inf)"), "       Inf|")


if __name__ == "__main__":
    unittest.main()
