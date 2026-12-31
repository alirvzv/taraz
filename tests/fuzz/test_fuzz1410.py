#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1410 guard: D15 textscan %q + D16 textwrap deep (Lane 4).

Witness: fuzz/fuzz1410.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 232 mismatches, D15 36 -> 0 and D16 36 -> 0 (both
real defects, closed at step 1326 for the basic forms).
Extension 100 cases: E09 documented surface 48/48 green (%q
quoted spaces/delimiter/newline/inner spaces, empty quoted field,
unquoted %q as %s, %*q suppression, repeat count, textwrap
cellstr wrap/rejoin, no-wrap width, over-wide word whole,
char/width rejection); X12 adjacent defects 40/40 failing (10
kinds x4); O10 oracle-uncertain 10/12 mismatching, not pinned.

Verdict: D15/D16 were REAL, not oracle errors.  Documented
MathWorks semantics (read this run): %q removes outer quotes and
collapses paired "" to one, repeated delimiters return an empty
value unless 'MultipleDelimsAsOne', literal format text must
match, 'TextType','string' gives string columns, [C,position]
returns characters read; textwrap returns a cell array of
character vectors for cellstr/string/string-scalar input and a
second all-zero position output without a UI control.  Octave
agrees 6/6 on the %q probes (it has no textwrap).

Step 1412 (Lane 1) closed X12: the seven expectedFailure pins
below were removed after the sequential textscan scanner
(ext_fuzz374) and textwrap cell output (ext_fuzz1326) landed;
guard tests/compat/test_compat1412.py carries the exact cases.
"""
import unittest

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


class TestDocumentedGreen1410(unittest.TestCase):
    def test_q_quoted_surface(self):  # غلام: سطح سبز %q
        y = run("""y=textscan('"a b" 1','%q %d');""")
        self.assertEqual(y.data[0][0].data, [["a b"]])
        self.assertEqual(y.data[0][1].tolist(), [[1.0]])
        y = run("""y=textscan('"a,b",1','%q%d','Delimiter',',');""")
        self.assertEqual(y.data[0][0].data, [["a,b"]])
        y = run("""y=textscan('"" 1','%q %d');""")
        self.assertEqual(y.data[0][0].data, [[""]])
        y = run("y=textscan('abc 1','%q %d');")
        self.assertEqual(y.data[0][0].data, [["abc"]])
        y = run("""y=textscan('"a" "b"','%*q %q');""")
        self.assertEqual(y.data[0][0].data, [["b"]])

    def test_textwrap_cellstr_surface(self):  # غلام: سطح سبز textwrap
        self.assertEqual(
            run("y=strjoin(textwrap({'hello world foo'},5),' ');"),
            "hello world foo")
        self.assertEqual(
            run("y=textwrap({'hello world'},100);").data,
            [["hello world"]])
        self.assertEqual(
            run("y=numel(textwrap({'extraordinarily long'},5));"
                ).tolist(), [[2.0]])
        for src in ("y=textwrap('hello world',5);",
                    "y=textwrap({'hello world'},0);",
                    "y=textwrap({'hello world'},2.5);"):
            with self.assertRaises(Exception):
                run(src)


class TestAdjacentDefects1410(unittest.TestCase):
    def test_x12_doubled_quotes(self):
        y = run("""y=textscan('"a ""b"" c" 1','%q %d');""")
        self.assertEqual(y.data[0][0].data, [['a "b" c']])

    def test_x12_empty_delimiter_field(self):
        y = run("y=textscan('a,,b','%q%q%q','Delimiter',',');")
        self.assertEqual(y.data[0][1].data, [[""]])
        self.assertEqual(y.data[0][2].data, [["b"]])

    def test_x12_textscan_options(self):
        y = run("""y=textscan('"a b" 1','%q %d','TextType','string');""")
        self.assertEqual(y.data[0][0].data, [["a b"]])
        y = run("""y=textscan('"a b",,1','%q%d','Delimiter',',',"""
                """'MultipleDelimsAsOne',true);""")
        self.assertEqual(y.data[0][1].tolist(), [[1.0]])

    def test_x12_literal_and_position(self):
        y = run("""y=textscan('"a b",1','%q,%d');""")
        self.assertEqual(y.data[0][1].tolist(), [[1.0]])
        self.assertEqual(
            run("""[c,p]=textscan('"a b" 1','%q %d');y=p;"""
                ).tolist(), [[7.0]])

    def test_x12_q_width(self):
        y = run("y=textscan('abcdef','%3q');")
        self.assertEqual(y.data[0][0].data, [["abc"], ["def"]])

    def test_x12_textwrap_output_class(self):
        self.assertEqual(run('y=class(textwrap("hello world",5));'),
                         "cell")
        self.assertEqual(
            run('y=class(textwrap(["a b" "c d"],3));'), "cell")

    def test_x12_textwrap_position(self):
        self.assertEqual(
            run("[w,p]=textwrap({'hello world'},5);y=p;").tolist(),
            [[0.0, 0.0, 0.0, 0.0]])


if __name__ == "__main__":
    unittest.main()
