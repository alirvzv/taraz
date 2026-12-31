#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1397 guard: D13 strfind string scalar deep (Lane 4).

Witness: fuzz/fuzz1397.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 380 mismatches, D13 36 before and after.  Extension
80 cases: E07 adjacent documented surface 24/24 green (char/char,
overlap, no-match and empty-pattern [], string-array and cellstr
row/column returning cells); X09 D13 deep 36/36 failing (string
scalar str with string or char pat, char str with string pat,
1x1 bracketed string, class/isempty/numel/arithmetic downstream,
overlap, empty, case-sensitive -- Taraz returns a 1x1 cell
whenever either argument is a string); X10 documented
'ForceCellOutput' option and pattern-scalar pat 12/12 failing
(rejected outright); O08 oracle-uncertain 7/8 mismatching, not
pinned.  Documented MATLAB semantics (MathWorks strfind
reference): character vector or string scalar str returns a
double vector, cellstr/string-array str returns a cell array,
empty pat and no match return [].  GNU Octave agreed 6/6 on the
char surface (it has no string class, so it cannot oracle D13).
X09 deepens D13 and must not be added to the pinned count; X10
is a newly catalogued adjacent defect for the compatibility lane.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestAdjacentGreen1397(unittest.TestCase):
    def test_char_char_and_overlap(self):  # غلام: سطح char سالم است
        self.assertEqual(run("y=strfind('abcabc','bc');").tolist(),
                         [[2.0, 5.0]])
        self.assertEqual(run("y=strfind('aaaa','aa');").tolist(),
                         [[1.0, 2.0, 3.0]])
        self.assertEqual(run("y=strfind('hello','z');").size, 0)
        self.assertEqual(run("y=strfind('hello','');").size, 0)

    def test_string_array_and_cellstr_cells(self):  # غلام: آرایه سلول می‌دهد
        got = run('y=strfind(["hello" "world"],"l");')
        self.assertEqual([c.tolist() for c in got.data[0]],
                         [[[3.0, 4.0]], [[4.0]]])
        got = run("y=strfind({'hello';'world'},'l');")
        self.assertEqual([row[0].tolist() for row in got.data],
                         [[[3.0, 4.0]], [[4.0]]])


class TestStringScalarDefects1397(unittest.TestCase):
    # غلام: X09 بسته شد گام ۱۴۰۱، دیگر expectedFailure نیست
    def test_x09_string_scalar_double(self):
        self.assertEqual(run('y=strfind("hello","ll");').tolist(),
                         [[3.0]])
        self.assertEqual(run("y=strfind('hello',\"ll\");").tolist(),
                         [[3.0]])
        self.assertEqual(run('y=strfind(["hello"],"ll");').tolist(),
                         [[3.0]])

    # غلام: بسته شد گام ۱۴۰۱
    def test_x09_class_and_downstream(self):
        self.assertEqual(run('y=class(strfind("hello","ll"));'),
                         "double")
        self.assertEqual(run('y=isempty(strfind("hello","z"));')
                         .tolist(), [[True]])
        self.assertEqual(run('y=strfind("aaaa","aa")+1;').tolist(),
                         [[2.0, 3.0, 4.0]])

    # غلام: بسته شد گام ۱۴۰۱
    def test_x09_empty_and_case(self):
        self.assertEqual(run('y=strfind("hello","z");').size, 0)
        self.assertEqual(run('y=strfind("hello","");').size, 0)
        self.assertEqual(run('y=strfind("Hello","h");').size, 0)

    # غلام: X10 بسته شد گام ۱۴۰۱
    def test_x10_force_cell_output(self):
        got = run("y=strfind('hello','ll','ForceCellOutput',true);")
        self.assertEqual(got.data[0][0].tolist(), [[3.0]])
        self.assertEqual(
            run('y=strfind("hello","ll","ForceCellOutput",false);')
            .tolist(), [[3.0]])

    # غلام: X10 بسته شد گام ۱۴۰۱
    def test_x10_pattern_pat(self):
        self.assertEqual(
            run("y=strfind('a1b',lettersPattern);").tolist(),
            [[1.0, 3.0]])
        self.assertEqual(
            run('y=strfind("a1b",lettersPattern);').tolist(),
            [[1.0, 3.0]])


if __name__ == "__main__":
    unittest.main()
