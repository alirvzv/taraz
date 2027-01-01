#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1526 guard (lane 1): cell logical-mask orientation and
char transpose, the two named gaps from step 1525.

Before: C={10 20 30 40}; C([true false true false]) was 2x1
(compat1030's one red check) and 'ab' transposed to itself, so
['ab';'cd']' lost its second column through the plain-str path.

Oracle: GNU Octave 8.4.0, run 2027-01-01.  A vector keeps its
own orientation under a vector index or mask (row cell -> 1x2,
column cell -> 2x1, empty row selection -> 1x0, empty column or
matrix selection -> 0x1); struct arrays follow the same rule.
Char transpose: 'ab' -> 2x1 ('a'/'b'), 'abcd' -> 4x1,
['ab';'cd']' -> 2x2 ('ac'/'bd'), double transpose returns the
row, transpose()/ctranspose() agree with the operators, and a
char column indexed by a vector stays a column.  Empty char
keeps the pre-existing Taraz '' model (1x0); Octave reports
0x0 for '' itself, a separate known difference not pinned here.
"""
import unittest

import mr


def run(src):
    return mr.run_source(src).env


def size_of(src, name="y"):
    return run(f"{src}; y=size({name});")["y"].tolist()


class TestCellMaskOrientation(unittest.TestCase):
    def test_row_cell_mask_stays_row(self):
        # Gholam: کیس قرمز compat1030 گام ۱۵۲۵.
        y = run("C={10 20 30 40}; y=C([true false true false]);")["y"]
        self.assertEqual(y.shape, (1, 2))
        self.assertEqual([y.data[0][0], y.data[0][1]], [10.0, 30.0])

    def test_column_cell_mask_stays_column(self):
        y = run("C={10;20;30}; y=C([true;false;true]);")["y"]
        self.assertEqual(y.shape, (2, 1))
        self.assertEqual([y.data[0][0], y.data[1][0]], [10.0, 30.0])

    def test_column_mask_on_row_cell(self):
        # Gholam: جهت مال بردار پایه است، نه شکل ماسک.
        self.assertEqual(
            size_of("C={10 20 30 40}; y=C([true;false;true;false])"),
            [[1.0, 2.0]])

    def test_numeric_vector_index_orientation(self):
        self.assertEqual(size_of("C={10 20 30 40}; y=C([1;3])"),
                         [[1.0, 2.0]])
        self.assertEqual(size_of("C={10;20;30;40}; y=C([1 3])"),
                         [[2.0, 1.0]])
        self.assertEqual(size_of("C={10;20;30;40}; y=C(1:2)"),
                         [[2.0, 1.0]])

    def test_matrix_cell_mask_is_column(self):
        y = run("C={10 20;30 40}; y=C([true false;false true]);")["y"]
        self.assertEqual(y.shape, (2, 1))
        self.assertEqual([y.data[0][0], y.data[1][0]], [10.0, 40.0])

    def test_empty_selection_orientation(self):
        self.assertEqual(
            size_of("C={10 20 30 40}; y=C([false false false false])"),
            [[1.0, 0.0]])
        self.assertEqual(
            size_of("C={10;20;30}; y=C([false;false;false])"),
            [[0.0, 1.0]])
        self.assertEqual(
            size_of("C={10 20;30 40}; y=C([false false;false false])"),
            [[0.0, 1.0]])

    def test_matrix_index_shape_kept(self):
        self.assertEqual(size_of("C={10 20 30 40}; y=C([1 3;2 4])"),
                         [[2.0, 2.0]])

    def test_struct_mask_orientation(self):
        # Gholam: همان باگ در شاخهٔ استراکت بود و با همان
        # قاعده بسته شد.
        self.assertEqual(
            size_of("S=struct('a',{1,2,3,4});"
                    " y=S([true false true false])"),
            [[1.0, 2.0]])
        self.assertEqual(
            size_of("S=struct('a',{1,2,3,4});"
                    " y=S([false false false false])"),
            [[1.0, 0.0]])


class TestCharTranspose(unittest.TestCase):
    def test_row_char_transposes_to_column(self):
        y = run("r='ab'; y=r';")["y"]
        self.assertEqual(y.shape, (2, 1))
        self.assertEqual(y.rows, ("a", "b"))

    def test_plain_transpose_and_size(self):
        self.assertEqual(size_of("y=('abcd')'"), [[4.0, 1.0]])
        y = run("y='ab'.';")["y"]
        self.assertEqual((y.shape, y.rows), ((2, 1), ("a", "b")))

    def test_char_matrix_transpose_keeps_both_columns(self):
        # Gholam: خانوادهٔ گم‌شدن داده در پروب تفاضلی ۱۵۲۵.
        y = run("y=['ab';'cd']';")["y"]
        self.assertEqual(y.shape, (2, 2))
        self.assertEqual(y.rows, ("ac", "bd"))

    def test_double_transpose_returns_row(self):
        env = run("c='ab'; y=c'';")
        self.assertEqual(env["y"], "ab")
        self.assertEqual(size_of("c='ab'; y=c''"), [[1.0, 2.0]])

    def test_function_forms_agree(self):
        for fn in ("transpose", "ctranspose"):
            y = run(f"y={fn}('ab');")["y"]
            self.assertEqual((y.shape, y.rows), ((2, 1), ("a", "b")))

    def test_scalar_and_empty_char_unchanged(self):
        self.assertEqual(size_of("a='a'; y=a'"), [[1.0, 1.0]])
        self.assertEqual(run("e=''; y=e';")["y"], "")

    def test_transposed_column_behaves_as_array(self):
        env = run("c='ab'; c=c'; a=c(2); b=size(c(1:2));"
                  " d=double(c); e=length(c); f=numel(c);")
        self.assertEqual(env["a"], "b")
        self.assertEqual(env["b"].tolist(), [[2.0, 1.0]])
        self.assertEqual(env["d"].tolist(), [[97.0], [98.0]])
        self.assertEqual(env["e"].tolist(), [[2.0]])
        self.assertEqual(env["f"].tolist(), [[2.0]])

    def test_char_column_index_stays_column(self):
        y = run("y=['a';'b']; y=y(1:2);")["y"]
        self.assertEqual((y.shape, y.rows), ((2, 1), ("a", "b")))

    def test_transpose_inside_concatenation(self):
        # Gholam: ['x'; 'ab''] در اوکتاو 3x1 است.
        self.assertEqual(size_of("t=('ab')'; y=['x'; t]"),
                         [[3.0, 1.0]])


if __name__ == "__main__":
    unittest.main()
