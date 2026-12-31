#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1401 (Lane 1, compat): close fuzz1320 D13 + fuzz1397 X10.

Documented MATLAB semantics (MathWorks strfind reference, read in
step 1397): character-vector or string-scalar str returns a double
vector; cellstr/string-array str returns a cell array; pat may be
a string scalar, character vector or pattern scalar; empty pat
and no match return []; 'ForceCellOutput',true forces a cell
array even for a character vector (false/0 is the default).

Witness, same script before/after (fuzz/fuzz1397.py, which reruns
fuzz/fuzz1320.py verbatim): 1,959 cases, mismatches 344 -> 308,
D13 36 -> 0; extension 80 cases, mismatches 55 -> 2 (both
remaining are oracle-uncertain O08, not pinned); X09 36/36 and
X10 12/12 now pass; Octave char-surface agreement stays 6/6.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestStrfindScalar1401(unittest.TestCase):
    def test_string_scalar_double(self):  # غلام: D13 هسته
        self.assertEqual(run('y=strfind("hello","ll");').tolist(),
                         [[3.0]])
        self.assertEqual(run("y=strfind('hello',\"ll\");").tolist(),
                         [[3.0]])
        self.assertEqual(run('y=strfind(["hello"],"ll");').tolist(),
                         [[3.0]])
        self.assertEqual(run('y=class(strfind("hello","ll"));'),
                         "double")

    def test_empty_and_downstream(self):  # غلام: تهی و مصرف پایین‌دستی
        self.assertEqual(run('y=strfind("hello","z");').size, 0)
        self.assertEqual(run('y=strfind("hello","");').size, 0)
        self.assertEqual(
            run('y=isempty(strfind("hello","z"));').tolist(),
            [[True]])
        self.assertEqual(run('y=strfind("aaaa","aa")+1;').tolist(),
                         [[2.0, 3.0, 4.0]])

    def test_array_inputs_stay_cell(self):  # غلام: آرایه سلول می‌ماند
        got = run('y=strfind(["hello" "world"],"l");')
        self.assertEqual([c.tolist() for c in got.data[0]],
                         [[[3.0, 4.0]], [[4.0]]])
        got = run("y=strfind({'hello';'world'},'l');")
        self.assertEqual([row[0].tolist() for row in got.data],
                         [[[3.0, 4.0]], [[4.0]]])

    def test_force_cell_output(self):  # غلام: X10 گزینهٔ مستند
        got = run("y=strfind('hello','ll','ForceCellOutput',true);")
        self.assertEqual(got.data[0][0].tolist(), [[3.0]])
        got = run('y=strfind("hello","ll","ForceCellOutput",1);')
        self.assertEqual(got.data[0][0].tolist(), [[3.0]])
        self.assertEqual(
            run('y=strfind("hello","ll","ForceCellOutput",false);')
            .tolist(), [[3.0]])
        self.assertEqual(
            run("y=strfind('hello','ll','ForceCellOutput',0);")
            .tolist(), [[3.0]])

    def test_pattern_pat(self):  # غلام: X10 الگوی pattern مستند
        self.assertEqual(
            run("y=strfind('a1b',lettersPattern);").tolist(),
            [[1.0, 3.0]])
        self.assertEqual(
            run('y=strfind("a1b",lettersPattern);').tolist(),
            [[1.0, 3.0]])
        self.assertEqual(
            run("y=strfind('a12b',digitsPattern);").tolist(),
            [[2.0, 3.0]])

    def test_errors_stay_errors(self):  # غلام: خطاهای پیشین برقرارند
        for src in ("y=strfind('hello','ll','Bogus',true);",
                    "y=strfind('hello','ll','ForceCellOutput',2);",
                    "y=strfind('hello');",
                    "y=strfind(123,'l');"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
