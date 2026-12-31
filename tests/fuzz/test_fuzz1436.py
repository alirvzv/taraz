#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1436 guard: D17 remainder retired, char-matrix truncation
pinned (Lane 4).

Witness: fuzz/fuzz1436.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 184 mismatches, D17 down to 8 after step 1426
(reverse 5, strlength 3, all unequal-length rows).  Extension
210 cases: V17 (original 42 D17 shapes, corrected wants) 42/42
green, E13 documented adjacent surface 48/48 green, X16 char
matrix as plain array 60/60 failing, X17 text-function
first-row truncation 36/36 failing, O14 oracle-uncertain 21/24
mismatching their hypotheses, not pinned.  Octave 8.4.0
differential 14/14 on classic surfaces; reverse/strlength do
not exist in Octave.

Oracle verdicts:
  - The 8 remaining D17 cases are oracle error.  fuzz1320 kept
    blank padding as data (reverse -> leading spaces, strlength
    -> width per row); documented conversion semantics treat a
    char-matrix row as deblanked text (string/cellstr/
    convertCharsToStrings, all green), so reverse re-pads on
    the right and strlength counts deblanked lengths.  The
    compat lane must NOT "fix" reverse/strlength to keep
    padding.
  - X16 is a proven real defect: a char array is an array, and
    flip/transpose/sort/sortrows/unique-rows/cat/indexing/
    reshape/repmat/elementwise tests truncate it to the first
    row or reject it.  Octave agrees with the wants below on
    every classic surface sampled.
  - X17 is a proven real defect by sibling inconsistency:
    matches, eraseBetween, replaceBetween, extract and
    splitlines truncate a char matrix to its first row while
    contains/count/extractBetween/extractBefore are row-wise.
"""
import unittest

import numpy as np

import mr


def run(src):  # غلام: اجرای تک‌خطی و گرفتن y
    return mr.run_source(src).env["y"]


def rows(src):  # غلام: ردیف‌های ماتریس نویسه‌ای
    return run(src).rows


def num(src):
    return np.asarray(run(src), dtype=float).tolist()


class TestD17Retired1436(unittest.TestCase):
    def test_reverse_strlength_deblanked_rows(self):
        # غلام: پدینگ داده نیست؛ reverse راست پد می‌کند
        self.assertEqual(rows("y=reverse(['alpha';'mu   ']);"),
                         ("ahpla", "um   "))
        self.assertEqual(num("y=strlength(['alpha';'mu   ']);"),
                         [[5.0], [2.0]])
        # غلام: فاصلهٔ صریح بردار تک‌سطری شمرده می‌شود
        self.assertEqual(num("y=strlength('ab ');"), [[3.0]])
        self.assertEqual(run("y=reverse('ab ');"), " ba")

    def test_closed_d17_surfaces_stay_closed(self):
        # غلام: پنج سطح بستهٔ D17 همچنان ردیفی‌اند
        self.assertEqual(rows("y=upper(['ab';'c ']);"), ("AB", "C "))
        self.assertEqual(rows("y=lower(['AB';'C ']);"), ("ab", "c "))
        self.assertEqual(rows("y=strtrim([' ab ';' cd ']);"),
                         ("ab", "cd"))
        self.assertEqual(rows("y=deblank(['ab  ';'cd ']);"),
                         ("ab", "cd"))
        self.assertEqual(run("y=sprintf('%s|',['ab';'c ']);"),
                         "ab|c|")

    def test_documented_adjacent_rows(self):
        # غلام: تبدیل و مقایسه و جست‌وجوی ردیفی سبز می‌مانند
        self.assertEqual(run("y=cellstr(['ab';'c ']);").data,
                         [["ab"], ["c"]])
        self.assertEqual(run("y=string(['ab';'c ']);").data,
                         [["ab"], ["c"]])
        self.assertEqual(num("y=hex2dec(['ff';'10']);"),
                         [[255.0], [16.0]])
        self.assertEqual(num("y=strcmp(['ab';'cd'],'ab');"),
                         [[1.0], [0.0]])
        self.assertEqual(num("y=contains(['alpha';'mu   '],'mu');"),
                         [[0.0], [1.0]])
        self.assertEqual(rows("y=replace(['aba';'bab'],'a','X');"),
                         ("XbX", "bXb"))
        self.assertEqual(
            rows("y=extractBetween(['a[x]b';'c[y]d'],'[',']');"),
            ("x", "y"))


class TestCharMatrixArrayX16(unittest.TestCase):
    # غلام: هر تست یک سطح X16 است تا اصلاح جزئی دیده شود
    def test_flip_family(self):
        self.assertEqual(rows("y=flipud(['ab';'cd']);"),
                         ("cd", "ab"))
        self.assertEqual(rows("y=fliplr(['ab';'c ']);"),
                         ("ba", " c"))
        self.assertEqual(rows("y=flip(['ab';'cd'],2);"),
                         ("ba", "dc"))

    def test_transpose(self):
        self.assertEqual(rows("y=transpose(['ab';'cd']);"),
                         ("ac", "bd"))
        self.assertEqual(rows("y=['ab';'cd']';"), ("ac", "bd"))

    def test_sort_dims(self):
        self.assertEqual(rows("y=sort(['ba';'ab']);"), ("aa", "bb"))
        self.assertEqual(rows("y=sort(['ba';'dc'],2);"),
                         ("ab", "cd"))

    def test_sortrows(self):
        self.assertEqual(rows("y=sortrows(['ba';'ab']);"),
                         ("ab", "ba"))
        self.assertEqual(rows("y=sortrows(['ba';'ab'],2);"),
                         ("ba", "ab"))
        self.assertEqual(num("[b,i]=sortrows(['ba';'ab']);y=i;"),
                         [[2.0], [1.0]])

    def test_unique_and_set_rows(self):
        self.assertEqual(rows("y=unique(['ab';'ab';'cd'],'rows');"),
                         ("ab", "cd"))
        self.assertEqual(
            num("y=ismember(['ab';'cd'],['cd';'ef'],'rows');"),
            [[0.0], [1.0]])
        self.assertEqual(
            run("y=setdiff(['ab';'cd'],['cd';'ef'],'rows');"), "ab")

    def test_cat_family(self):
        self.assertEqual(rows("y=horzcat(['ab';'cd'],['x';'y']);"),
                         ("abx", "cdy"))
        self.assertEqual(rows("y=vertcat('ab','cd');"), ("ab", "cd"))
        self.assertEqual(rows("y=[['ab';'cd'] ['x';'y']];"),
                         ("abx", "cdy"))

    def test_indexing(self):
        self.assertEqual(run("a=['ab';'cd'];y=a(2,:);"), "cd")
        self.assertEqual(rows("a=['ab';'cd'];y=a(:,2);"),
                         ("b", "d"))
        # غلام: اندیس خطی ستون‌محور است، a(2) حرف c است
        self.assertEqual(run("a=['ab';'cd'];y=a(2);"), "c")
        self.assertEqual(rows("a=['ab';'cd'];y=a(:);"),
                         ("a", "c", "b", "d"))

    def test_reshape_repmat(self):
        self.assertEqual(run("y=reshape(['ab';'cd'],1,4);"), "acbd")
        self.assertEqual(rows("y=repmat('ab',2,1);"), ("ab", "ab"))
        self.assertEqual(rows("y=permute(['ab';'cd'],[2 1]);"),
                         ("ac", "bd"))

    def test_rot90_circshift(self):
        self.assertEqual(rows("y=rot90(['ab';'cd']);"),
                         ("bd", "ac"))
        self.assertEqual(rows("y=circshift(['ab';'cd'],1);"),
                         ("cd", "ab"))

    def test_elementwise_and_maxmin(self):
        self.assertEqual(num("y=isletter(['a1';'b ']);"),
                         [[1.0, 0.0], [1.0, 0.0]])
        self.assertEqual(num("y=isspace(['a ';' b']);"),
                         [[0.0, 1.0], [1.0, 0.0]])
        self.assertEqual(run("y=max(['ab';'cd']);"), "cd")
        self.assertEqual(run("y=min(['ab';'cd']);"), "ab")

    def test_classic_row_functions(self):
        self.assertEqual(rows("y=strjust(['ab';'c '],'right');"),
                         ("ab", " c"))
        self.assertEqual(rows("y=strcat(['ab';'c '],'X');"),
                         ("abX", "cX "))
        self.assertEqual(rows("y=strvcat('ab','c');"), ("ab", "c "))
        self.assertEqual(rows("y=dec2hex([250;232]);"),
                         ("FA", "E8"))
        # غلام: sprintf مقادیر را ستون‌محور قالب می‌زند
        self.assertEqual(run("y=sprintf('%c',['ab';'cd']);"), "acbd")

    def test_row_assignment(self):
        self.assertEqual(rows("a=['ab';'cd'];a(2,:)='xy';y=a;"),
                         ("ab", "xy"))


class TestTextTruncationX17(unittest.TestCase):
    # غلام: هر تست یک سطح X17 است؛ خواهرهای ردیفی شاهدند
    def test_matches_rows(self):
        self.assertEqual(num("y=matches(['ab';'cd'],'ab');"),
                         [[1.0], [0.0]])

    def test_erase_replace_between_rows(self):
        self.assertEqual(
            rows("y=eraseBetween(['a[x]b';'c[y]d'],'[',']');"),
            ("a[]b", "c[]d"))
        self.assertEqual(
            rows("y=replaceBetween(['a[x]b';'c[y]d'],'[',']','Z');"),
            ("a[Z]b", "c[Z]d"))

    def test_extract_rows(self):
        got = run("y=extract(['a1';'b22'],digitsPattern);")
        self.assertEqual(got.data[1][0].data, [["22"]])
        self.assertEqual(run("y=extract(['ax';'bx'],'x');").data,
                         [["x"], ["x"]])

    def test_splitlines_rows(self):
        self.assertEqual(run("y=splitlines(['ab';'cd']);").data,
                         [["ab"], ["cd"]])


if __name__ == "__main__":
    unittest.main()
