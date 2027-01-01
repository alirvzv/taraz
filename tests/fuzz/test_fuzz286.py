#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 286 guard: text/string family.

Witness: fuzz286_scratch.py -- seeds 286286/2718/42 vs Python
str/re semantics adapted to the documented MathWorks contract;
3,371 mismatches / 24,549 elements before ext_fuzz286, 2,825
after (the two documented names added there: splitlines,
newline).  Remaining mismatches are the catalogued defects
D1-D14 in fuzz286-fa.md, pinned below as expectedFailure.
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
    return env(src)[var]


def num(src, var="x"):
    return np.asarray(val(src, var), dtype=float)


class TestTextGreen286(unittest.TestCase):
    def test_new_documented_names(self):
        self.assertEqual(val("x=newline;"), "\n")
        self.assertEqual(val("x=newline();"), "\n")
        got = val("x=splitlines(string(sprintf('a\\nb\\nc')));")
        self.assertEqual(type(got).__name__, "StringArray")
        self.assertEqual(got.data, [["a"], ["b"], ["c"]])
        got = val("x=splitlines(sprintf('a\\r\\nb\\rc'));")
        self.assertEqual(type(got).__name__, "CellArray")
        self.assertEqual(got.data, [["a"], ["b"], ["c"]])
        got = val("x=splitlines(missing);")
        self.assertEqual(got.data, [[None]])
        with self.assertRaises(Exception):
            val("x=splitlines(5);")
        with self.assertRaises(Exception):
            val("x=newline(1);")

    def test_exact_existing_families(self):
        self.assertTrue(bool(num("x=contains('Hello','ell',"
                                 "'IgnoreCase',true);")[0, 0]))
        np.testing.assert_array_equal(
            num("x=strfind('aaa','aa');"), [[1, 2]])
        self.assertEqual(val("x=strrep('aaa','aa','b');"), "ba")
        self.assertEqual(val("x=split('a,,b',',');").data,
                         [["a"], [""], ["b"]])
        self.assertEqual(val("x=strsplit('a,,b',',');").data,
                         [["a", "b"]])
        self.assertEqual(val("x=strcat('a  ','b');"), "ab")
        self.assertEqual(val("x=sprintf('%5.2f|%-5d',3.14159,3);"),
                         " 3.14|3    ")
        np.testing.assert_array_equal(
            num("x=sscanf('1 2 3 4','%d',[2 2]);"),
            [[1, 3], [2, 4]])
        self.assertEqual(val("x=regexprep('a1b2','([a-z])([0-9])',"
                             "'$2$1');"), "1a2b")
        self.assertEqual(num("x=count('aaa','aa');")[0, 0], 1)
        self.assertEqual(val("x=pad('hi',5,'both','*');"), "*hi**")


class TestCoreDefects286(unittest.TestCase):
    def test_d1_append_name_collision(self):
        # String append; Taraz append is the signals append.
        self.assertEqual(val('x=append("a  ","b");').data, [["a  b"]])

    def test_d2_strcat_cell_and_string_trailing(self):  # closed step 1020
        self.assertEqual(val("x=strcat({'a ','b '},'c');").data,
                         [["ac", "bc"]])
        # String strcat keeps trailing spaces (char trims them).
        self.assertEqual(val('x=strcat("a  ","b");').data, [["a  b"]])

    @unittest.expectedFailure
    def test_d3_extract_missing(self):
        self.assertTrue(bool(num(
            'x=ismissing(extractBefore("hello","z"));')[0, 0]))
        self.assertTrue(bool(num(
            'x=ismissing(extractAfter("hello","z"));')[0, 0]))

    @unittest.expectedFailure
    def test_d4_extract_between_multiple_and_missing(self):
        self.assertEqual(
            val('x=extractBetween("a[b]c[d]e","[","]");').data,
            [["b"], ["d"]])
        self.assertTrue(bool(num(
            'x=ismissing(extractBetween("abc","[","]"));')[0, 0]))

    def test_d5_insert_pattern_every_occurrence(self):
        self.assertEqual(val("x=insertBefore('foo-bar-baz','-','X');"),
                         "fooX-barX-baz")
        self.assertEqual(val("x=insertAfter('foo-bar-baz','-','X');"),
                         "foo-Xbar-Xbaz")

    @unittest.expectedFailure
    def test_d6_join_matrix_default_dim(self):
        # Default dim is the first non-singleton dimension (1).
        self.assertEqual(val('x=join(["a" "b";"c" "d"],"-");').data,
                         [["a-c", "b-d"]])

    def test_d7_num2str_precision(self):
        self.assertEqual(val("x=num2str(pi,10);"), "3.141592654")

    def test_d8_str2double_complex(self):
        got = np.asarray(val("x=str2double('3+4i');"), dtype=complex)
        self.assertEqual(got[0, 0], 3 + 4j)

    @unittest.expectedFailure
    def test_d9_compose_char_kind(self):
        # compose returns a string array even for char formatSpec
        # (Taraz documents cell here; MathWorks contract differs).
        self.assertTrue(bool(num(
            "x=isstring(compose('v=%d',[1 2]));")[0, 0]))

    @unittest.expectedFailure
    def test_d10_cellstr_and_char_array_shapes(self):
        self.assertEqual(val('x=cellstr(["a" "bb"]);').data,
                         [["a", "bb"]])
        got = val('x=char(["ab" "c"]);')
        self.assertTrue(bool(num("x=ischar(char([\"ab\" \"c\"]));")[0, 0]))
        self.assertEqual(got, "ab\nc ")

    @unittest.expectedFailure
    def test_d11_strjust_cell_padding(self):
        self.assertEqual(val("x=strjust({'a','bb'},'right');").data,
                         [[" a", "bb"]])

    @unittest.expectedFailure
    def test_d12_strip_pattern_array_and_invalid_side(self):
        self.assertEqual(val("x=strip('abhiab','both',{'a','b'});"),
                         "hi")
        with self.assertRaises(Exception):
            val("x=strip('hi','middle');")

    def test_d13_regexprep_ampersand_token(self):
        self.assertEqual(val("x=regexprep('a1b2','[0-9]','<$&>');"),
                         "a<1>b<2>")

    # D14 closed step 373
    def test_d14_sprintf_unsigned_code_altform(self):
        # Gholam: step 1088's guarded decision (compat1088) --
        # a negative value under %u/%x prints in %e form, not as
        # a wrapped uint32; the old 4294967295/ffffffff pins are
        # superseded.
        self.assertEqual(val("x=sprintf('%u',-1);"),
                         "-1.000000e+00")
        self.assertEqual(val("x=sprintf('%x',-1);"),
                         "-1.000000e+00")
        self.assertEqual(val("x=sprintf('%s',65);"), "A")
        self.assertEqual(val("x=sprintf('%d','a');"), "97")
        self.assertEqual(val("x=sprintf('%#o',8);"), "010")


if __name__ == "__main__":
    unittest.main()
