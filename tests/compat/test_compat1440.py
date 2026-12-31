#!/usr/bin/env python3
import os as _os, sys as _sys  # غلام: بوت‌استرپ مسیر ریشهٔ ریپو
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1440 guard: X16/X17 char-matrix truncation closed
(Lane 1).

Witness: fuzz/fuzz1436.py pinned X16 (char matrix as a plain
array) 60/60 mismatching and X17 (text-function first-row
truncation) 36/36, in 16 expectedFailure surfaces of
tests/fuzz/test_fuzz1436.py.  Root cause: CharArray is a str
subclass holding the first row, so array and text paths that
only saw str truncated it.  One row-preserving helper
(_char1440_grid/make/multi) now routes flip/transpose/sort/
sortrows/set-rows/cat/indexing/reshape/repmat/permute/
rot90/circshift/elementwise tests/max-min/strjust/strcat/
strvcat/dec2hex/sprintf %c/row assignment and the X17 text
functions through the full grid; every other form delegates
to the previous implementation unchanged.  Oracle: documented
MATLAB array semantics plus GNU Octave 8.4.0 differential on
the classic surfaces (flip/sort/sortrows/unique-rows/cat/
indexing/reshape/repmat/permute/rot90/circshift/isletter/
strjust/strcat/strvcat/dec2hex/sprintf %c/assignment agree);
text rows are deblanked, per the D17 verdict of step 1436.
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


class TestCharMatrixArray1440(unittest.TestCase):
    # غلام: هر تست یک خانوادهٔ X16 است
    def test_flip_transpose_rot_circ(self):
        self.assertEqual(rows("y=flipud(['ab';'cd']);"),
                         ("cd", "ab"))
        self.assertEqual(rows("y=fliplr(['ab';'c ']);"),
                         ("ba", " c"))
        self.assertEqual(rows("y=flip(['ab';'cd']);"),
                         ("cd", "ab"))
        self.assertEqual(rows("y=flip(['ab';'cd'],2);"),
                         ("ba", "dc"))
        self.assertEqual(rows("y=transpose(['ab';'cd']);"),
                         ("ac", "bd"))
        self.assertEqual(rows("y=['ab';'cd']';"), ("ac", "bd"))
        self.assertEqual(rows("y=rot90(['ab';'cd']);"),
                         ("bd", "ac"))
        self.assertEqual(rows("y=circshift(['ab';'cd'],1);"),
                         ("cd", "ab"))
        self.assertEqual(
            rows("y=circshift(['ab';'cd'],[0 1]);"),
            ("ba", "dc"))

    def test_sort_sortrows(self):
        self.assertEqual(rows("y=sort(['ba';'ab']);"),
                         ("aa", "bb"))
        self.assertEqual(rows("y=sort(['ba';'dc'],2);"),
                         ("ab", "cd"))
        self.assertEqual(
            rows("y=sort(['ba';'ab'],'descend');"),
            ("bb", "aa"))
        self.assertEqual(num("[s,i]=sort(['ba';'ab']);y=i;"),
                         [[2.0, 1.0], [1.0, 2.0]])
        self.assertEqual(rows("y=sortrows(['ba';'ab']);"),
                         ("ab", "ba"))
        self.assertEqual(rows("y=sortrows(['ba';'ab'],2);"),
                         ("ba", "ab"))
        self.assertEqual(
            num("[b,i]=sortrows(['ba';'ab']);y=i;"),
            [[2.0], [1.0]])

    def test_set_rows_and_elements(self):
        self.assertEqual(
            rows("y=unique(['ab';'ab';'cd'],'rows');"),
            ("ab", "cd"))
        self.assertEqual(
            num("[c,ia,ic]=unique(['ab';'ab';'cd'],'rows');"
                "y=ic;"),
            [[1.0], [1.0], [2.0]])
        self.assertEqual(rows("y=unique(['ba';'ab']);"),
                         ("a", "b"))
        self.assertEqual(
            num("y=ismember(['ab';'cd'],['cd';'ef'],'rows');"),
            [[0.0], [1.0]])
        self.assertEqual(num("y=ismember(['ab';'cd'],'a');"),
                         [[1.0, 0.0], [0.0, 0.0]])
        self.assertEqual(
            run("y=setdiff(['ab';'cd'],['cd';'ef'],'rows');"),
            "ab")
        self.assertEqual(
            run("y=intersect(['ab';'cd'],['cd';'ef'],'rows');"),
            "cd")
        self.assertEqual(
            rows("y=union(['ab';'cd'],['cd';'ef'],'rows');"),
            ("ab", "cd", "ef"))
        self.assertEqual(
            rows("y=setxor(['ab';'cd'],['cd';'ef'],'rows');"),
            ("ab", "ef"))

    def test_cat_reshape_repmat_permute(self):
        self.assertEqual(
            rows("y=horzcat(['ab';'cd'],['x';'y']);"),
            ("abx", "cdy"))
        self.assertEqual(rows("y=vertcat('ab','cd');"),
                         ("ab", "cd"))
        self.assertEqual(rows("y=cat(1,'ab','c');"),
                         ("ab", "c "))
        self.assertEqual(rows("y=[['ab';'cd'] ['x';'y']];"),
                         ("abx", "cdy"))
        self.assertEqual(run("y=reshape(['ab';'cd'],1,4);"),
                         "acbd")
        self.assertEqual(rows("y=reshape(['ab';'cd'],4,1);"),
                         ("a", "c", "b", "d"))
        self.assertEqual(rows("y=repmat('ab',2,1);"),
                         ("ab", "ab"))
        self.assertEqual(rows("y=repmat(['ab';'cd'],2,1);"),
                         ("ab", "cd", "ab", "cd"))
        self.assertEqual(rows("y=permute(['ab';'cd'],[2 1]);"),
                         ("ac", "bd"))

    def test_indexing_and_assignment(self):
        self.assertEqual(run("a=['ab';'cd'];y=a(2,:);"), "cd")
        self.assertEqual(rows("a=['ab';'cd'];y=a(:,2);"),
                         ("b", "d"))
        # غلام: اندیس خطی ستون‌محور است، a(2) حرف c است
        self.assertEqual(run("a=['ab';'cd'];y=a(2);"), "c")
        self.assertEqual(rows("a=['ab';'cd'];y=a(:);"),
                         ("a", "c", "b", "d"))
        self.assertEqual(run("a=['ab';'cd'];y=a([1 3]);"),
                         "ab")
        self.assertEqual(
            rows("a=['ab';'cd'];a(2,:)='xy';y=a;"),
            ("ab", "xy"))
        self.assertEqual(
            rows("a=['ab';'cd'];a(3,:)='ef';y=a;"),
            ("ab", "cd", "ef"))
        self.assertEqual(
            rows("a=['ab';'cd'];a(:,3)='xy';y=a;"),
            ("abx", "cdy"))
        self.assertEqual(run("a=['ab';'cd'];a(2,:)=[];y=a;"),
                         "ab")
        self.assertEqual(
            rows("a=['ab';'cd'];a(:)='wxyz';y=a;"),
            ("wy", "xz"))

    def test_elementwise_maxmin_classic(self):
        self.assertEqual(num("y=isletter(['a1';'b ']);"),
                         [[1.0, 0.0], [1.0, 0.0]])
        self.assertEqual(num("y=isspace(['a ';' b']);"),
                         [[0.0, 1.0], [1.0, 0.0]])
        self.assertEqual(
            num("y=isstrprop(['a1';'b2'],'digit');"),
            [[0.0, 1.0], [0.0, 1.0]])
        self.assertEqual(run("y=max(['ab';'cd']);"), "cd")
        self.assertEqual(run("y=min(['ab';'cd']);"), "ab")
        self.assertEqual(rows("y=max(['ab';'cd'],[],2);"),
                         ("b", "d"))
        self.assertEqual(num("[m,i]=max(['ab';'cd']);y=i;"),
                         [[2.0, 2.0]])
        self.assertEqual(run("y=max(['ab';'cd'],[],'all');"),
                         "d")
        self.assertEqual(
            rows("y=strjust(['ab';'c '],'right');"),
            ("ab", " c"))
        self.assertEqual(rows("y=strcat(['ab';'c '],'X');"),
                         ("abX", "cX "))
        self.assertEqual(rows("y=strvcat('ab','c');"),
                         ("ab", "c "))
        self.assertEqual(rows("y=dec2hex([250;232]);"),
                         ("FA", "E8"))
        self.assertEqual(rows("y=dec2hex([250 232]);"),
                         ("FA", "E8"))
        # غلام: sprintf مقادیر را ستون‌محور مصرف می‌کند
        self.assertEqual(run("y=sprintf('%c',['ab';'cd']);"),
                         "acbd")
        self.assertEqual(run("y=sprintf('%d',['ab';'cd']);"),
                         "979998100")


class TestTextRows1440(unittest.TestCase):
    # غلام: X17؛ سطر متنی دی‌بلنک‌شده دیده می‌شود (حکم D17)
    def test_matches_rows(self):
        self.assertEqual(num("y=matches(['ab';'cd'],'ab');"),
                         [[1.0], [0.0]])
        self.assertEqual(num("y=matches(['ab';'c '],'c');"),
                         [[0.0], [1.0]])
        self.assertEqual(
            num("y=matches(['ab';'cd'],['ab';'xy']);"),
            [[1.0], [0.0]])

    def test_erase_replace_between_rows(self):
        self.assertEqual(
            rows("y=eraseBetween(['a[x]b';'c[y]d'],'[',']');"),
            ("a[]b", "c[]d"))
        self.assertEqual(
            rows("y=replaceBetween(['a[x]b';'c[y]d'],"
                 "'[',']','Z');"),
            ("a[Z]b", "c[Z]d"))

    def test_extract_rows(self):
        got = run("y=extract(['a1';'b22'],digitsPattern);")
        self.assertEqual(got.data[0][0].data, [["1"]])
        self.assertEqual(got.data[1][0].data, [["22"]])
        self.assertEqual(run("y=extract(['ax';'bx'],'x');").data,
                         [["x"], ["x"]])

    def test_splitlines_rows(self):
        self.assertEqual(run("y=splitlines(['ab';'cd']);").data,
                         [["ab"], ["cd"]])
        self.assertEqual(
            run("y=splitlines(['fig   ';'Cherry']);").data,
            [["fig"], ["Cherry"]])


class TestDelegatePreserved1440(unittest.TestCase):
    # غلام: صورت‌های غیرچندسطری عیناً مسیر پیشین‌اند
    def test_plain_and_numeric_unchanged(self):
        self.assertEqual(num("y=sort([3 1 2]);"),
                         [[1.0, 2.0, 3.0]])
        self.assertEqual(num("y=flip([1 2 3]);"),
                         [[3.0, 2.0, 1.0]])
        self.assertEqual(run("y=sort('ba');"), "ab")
        self.assertEqual(run("y=unique('banana');"), "abn")
        self.assertEqual(run("y=max('ab');"), "b")
        self.assertEqual(run("y=strcat('ab ','X');"), "abX")
        self.assertEqual(run("y=dec2hex(250);"), "FA")
        self.assertEqual(run("y=sprintf('%c','abc');"), "abc")
        # غلام: صورت %s ردیفی بستهٔ D17 سر جایش است
        self.assertEqual(run("y=sprintf('%s|',['ab';'c ']);"),
                         "ab|c|")
        self.assertEqual(run("y=extract('a1b2',digitsPattern);")
                         .data, [["1"], ["2"]])

    def test_late_ext_wrapper_no_cycle(self):
        # غلام: ext تنبلی که بعد از wrap بنشیند و wrap را
        # predecessor بگیرد نباید چرخه بسازد (هسته تست ۵۶۶).
        prev = mr.BUILTINS["sortrows"]

        def late(it, a, _prev=prev):
            return _prev(it, a)

        mr.BUILTINS["sortrows"] = late
        try:
            mr._reseat1440()
            self.assertEqual(
                num("[B,I]=sortrows([2 5;1 9;2 3]);y=B;"),
                [[1.0, 9.0], [2.0, 3.0], [2.0, 5.0]])
            self.assertEqual(
                rows("y=sortrows(['ba';'ab']);"), ("ab", "ba"))
        finally:
            mr.BUILTINS["sortrows"] = prev
            mr._CM1440_ORIG["sortrows"] = prev


if __name__ == "__main__":
    unittest.main()
