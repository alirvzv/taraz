#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1329 guard (Lane 1, corpus/compatibility): corpus was
142/142 before the change; the new external-style script
samples/external/ie/bin_grade_code_arithmetic.m (warehouse bin
codes / ABC grade letters) exposed that char arithmetic did not
follow the documented MATLAB code-point semantics: 'A'+1
concatenated to 'A1', 'a'-'A' errored, 'AB'=='A' was a scalar
string comparison, -'A' errored, and double of a char matrix
dropped every row after the first. Char operands now convert by
code point in binary/unary operators and double(); string
(double quotes) + still concatenates text. Expected values
computed independently in Python from the documented semantics;
no MATLAB code copied.
"""
import unittest

import numpy as np

import mr


def val(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def raw(src):
    return mr.run_source(src).env["y"]


class TestCharCodePoint1329(unittest.TestCase):
    def test_plus_is_code_point_not_concat(self):
        self.assertEqual(val("y='A'+1;").tolist(), [[66]])
        self.assertEqual(val("y='a'+'b';").tolist(), [[195]])
        self.assertEqual(val("y=1+'A';").tolist(), [[66]])
        self.assertEqual(val("y='ABC'+[1;2];").tolist(),
                         [[66, 67, 68], [67, 68, 69]])

    def test_minus_and_case_gap(self):
        self.assertEqual(val("y='a'-'A';").tolist(), [[32]])
        self.assertEqual(val("y='D'-'AABCC';").tolist(),
                         [[3, 3, 2, 1, 1]])

    def test_elementwise_comparison(self):
        self.assertEqual(val("y=double('AB'=='A');").tolist(),
                         [[1, 0]])
        self.assertEqual(val("y=double('abc'>='b');").tolist(),
                         [[0, 1, 1]])
        self.assertEqual(val("y=double('abc'~='abd');").tolist(),
                         [[0, 0, 1]])

    def test_matrix_and_elementwise_ops(self):
        self.assertEqual(val("y='AB'.*[1 2];").tolist(), [[65, 132]])
        self.assertEqual(val("y='A'*[1 2];").tolist(), [[65, 130]])
        self.assertEqual(val("y='A'^2;").tolist(), [[4225]])
        self.assertEqual(val("y='A'/5;").tolist(), [[13]])
        self.assertEqual(val("y=double('A'&1);").tolist(), [[1]])
        self.assertEqual(val("y=double('A'|0);").tolist(), [[1]])

    def test_unary(self):
        self.assertEqual(val("y=-'A';").tolist(), [[-65]])
        self.assertEqual(val("y=+'AB';").tolist(), [[65, 66]])
        self.assertEqual(val("y=double(~'A');").tolist(), [[0]])

    def test_char_matrix_rows_kept(self):
        self.assertEqual(val("c=['ab';'cd']; y=double(c);").tolist(),
                         [[97, 98], [99, 100]])
        self.assertEqual(val("c=['ab';'cd']; y=c+1;").tolist(),
                         [[98, 99], [100, 101]])
        self.assertEqual(val("y=size(double(''));").tolist(),
                         [[0, 0]])

    def test_integer_class_of_other_operand_wins(self):
        self.assertEqual(raw("y=class('A'+uint8(1));"), "uint8")
        self.assertEqual(val("y=double('A'+uint8(1));").tolist(),
                         [[66]])

    def test_string_plus_still_concatenates(self):
        self.assertEqual(raw('y="A"+1;').data, [["A1"]])
        self.assertEqual(raw("y='A'+\"B\";").data, [["AB"]])
        self.assertEqual(raw("y=char('A'+1);"), "B")
        self.assertEqual(raw("y=['ab' 'cd'];"), "abcd")


if __name__ == "__main__":
    unittest.main()
