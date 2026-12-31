#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1211 guard: string/text functions (Lane 2).

Witness: fuzz/fuzz1211.py (seed 12111211) -- 1,245 cases, 2,128
compared elements, 205 mismatches in 5 defect classes (D01-D05),
every case in each defect class failing.
Green with 0 mismatches (1,040 cases): S01 upper/lower/reverse/
strlength/strip/pad/strtrim/deblank, S02 contains/startsWith/
endsWith/count (non-overlapping) vs strfind (overlapping)/matches/
strcmp family, S03 replace/erase/strrep/extractBefore/After/
Between/eraseBetween/replaceBetween/insert position forms, S04
split (column cell) vs strsplit (row cell, collapse on/off)/strjoin/
join/strcat (trailing-space strip)/sort/unique cellstr, S05 regexp/
regexpi/regexprep vs Python re, S06 sprintf/sscanf/num2str/int2str/
mat2str/compose, S07 str2double plain/base conversions/char/double
codes/num2hex/hex2num, S08 isletter/isspace/isstrprop classes.
Oracle: Python str/re semantics coinciding with documented MATLAB
semantics for the asserted forms.
Doc-proven defects (MathWorks reference semantics, no live MATLAB):
  D01 insertBefore/insertAfter insert only at the FIRST occurrence
      of pat; documented: every occurrence (45).
  D02 str2double returns NaN for complex text ('123 + 45i',
      '2.7i - 3.14', '40.43j') and thousands separators
      ('1,200.34') (45).
  D03 char(s1,s2,...) errors, char(cellstr) returns the cell
      unchanged, char(numeric matrix) flattens column-major instead
      of keeping padded rows (45).
  D04 append(str1,...,strN) rejects text inputs entirely (35).
  D05 pattern constructors (digitsPattern, lettersPattern,
      whitespacePattern, alphanumericsPattern, wildcardPattern) and
      unicode2native/native2unicode are undefined (35).
Not asserted: empty-pattern forms, num2str matrix padding, compose
char-formatSpec output class, repeated-boundary extractBetween,
sprintf %x of negative doubles, error text.
Fixes belong in mr.py / ext registrations owned by other lanes, so
the defects are pinned here as expectedFailure, unfixed.
"""
import unittest

import numpy as np

import mr


def norm(v):
    if isinstance(v, mr.CharArray):
        return '\n'.join(v.rows)
    if isinstance(v, str):
        return v
    if isinstance(v, (mr.CellArray, mr.StringArray)):
        return tuple(tuple(norm(x) for x in row) for row in v.data)
    if isinstance(v, np.ndarray):
        if v.size == 0:
            return ()
        return tuple(tuple(complex(x) for x in row)
                     for row in np.atleast_2d(v))
    return v


def val(src):
    return norm(mr.run_source(src).env["y"])


class TestStringGreen1211(unittest.TestCase):
    def test_case_strip_pad(self):
        self.assertEqual(val("y=upper('aBc9');"), "ABC9")
        self.assertEqual(val("y=reverse('abc');"), "cba")
        self.assertEqual(val("y=strip('xxaxx','left','x');"), "axx")
        self.assertEqual(val("y=pad('a',4,'both');"), " a  ")
        self.assertEqual(val("y=strlength({'a','bb'});"),
                         ((1 + 0j, 2 + 0j),))

    def test_search_compare(self):
        self.assertEqual(val("y=count('aaa','aa');"), ((1 + 0j,),))
        self.assertEqual(val("y=strfind('aaa','aa');"),
                         ((1 + 0j, 2 + 0j),))
        self.assertEqual(
            val("y=contains('Hello','ell','IgnoreCase',true);"),
            ((1 + 0j,),))
        self.assertEqual(val("y=strncmp('abc','ab',5);"), ((0j,),))
        self.assertEqual(val("y=strncmp('abc','abc',5);"), ((1 + 0j,),))

    def test_replace_extract_insert_pos(self):
        self.assertEqual(val("y=replace('aaa','aa','b');"), "ba")
        self.assertEqual(val("y=extractBefore('hello','l');"), "he")
        self.assertEqual(val("y=extractAfter('hello',2);"), "llo")
        # step 1357: char input returns a 1x1 cell (N06)
        self.assertEqual(val("y=extractBetween('aXbYc','X','Y');"),
                         (("b",),))
        self.assertEqual(val("y=insertBefore('hello',3,'Q');"), "heQllo")
        self.assertEqual(val("y=insertAfter('hello',2,'Q');"), "heQllo")

    def test_split_join_strcat(self):
        self.assertEqual(val("y=split('a,,b',',');"),
                         (("a",), ("",), ("b",)))
        self.assertEqual(val("y=strsplit('a,,b',',');"), (("a", "b"),))
        self.assertEqual(val("y=strjoin({'a','b'},'-');"), "a-b")
        self.assertEqual(val("y=strcat('a  ','b ');"), "ab")
        self.assertEqual(val("y=sort({'banana','apple'});"),
                         (("apple", "banana"),))

    def test_regexp_sprintf_conversions(self):
        self.assertEqual(val(r"y=regexp('a1b22','\d+','match');"),
                         (("1", "22"),))
        self.assertEqual(val(r"y=regexprep('2024-01','(\d+)-(\d+)','$2/$1');"),
                         "01/2024")
        self.assertEqual(val("y=sprintf('%05d|%-6s|%.2f',42,'hi',3.14159);"),
                         "00042|hi    |3.14")
        self.assertEqual(val("y=sscanf('10 20 30','%d');"),
                         ((10 + 0j,), (20 + 0j,), (30 + 0j,)))
        self.assertEqual(val("y=str2double('3.5');"), ((3.5 + 0j,),))
        self.assertEqual(val("y=dec2base(255,16);"), "FF")
        self.assertEqual(val("y=base2dec('ff',16);"), ((255 + 0j,),))
        self.assertEqual(val("y=isstrprop('a1 ','digit');"),
                         ((0j, 1 + 0j, 0j),))


class TestStringDefects1211(unittest.TestCase):
    def test_d01_insert_every_occurrence(self):
        self.assertEqual(val("y=insertBefore('hello','l','Q');"),
                         "heQlQlo")
        self.assertEqual(val("y=insertAfter('hello','l','Q');"),
                         "helQlQo")

    def test_d02_str2double_complex_and_comma(self):
        self.assertEqual(val("y=str2double('123 + 45i');"),
                         ((123 + 45j,),))
        self.assertEqual(val("y=str2double('1,200.34');"),
                         ((1200.34 + 0j,),))

    def test_d03_char_matrix_forms(self):
        self.assertEqual(val("y=char('a','bb');"), "a \nbb")
        self.assertEqual(val("y=char({'a';'bb'});"), "a \nbb")
        self.assertEqual(val("y=char([97 98;99 100]);"), "ab\ncd")

    def test_d04_append_text(self):
        self.assertEqual(val('y=append("a","b","c");'), (("abc",),))
        self.assertEqual(val("y=append('a','b');"), "ab")

    def test_d05_pattern_and_unicode(self):
        self.assertEqual(val("y=class(digitsPattern);"), "pattern")
        self.assertEqual(val("y=unicode2native('abc','UTF-8');"),
                         ((97 + 0j, 98 + 0j, 99 + 0j),))
        self.assertEqual(val("y=native2unicode([97 98],'UTF-8');"), "ab")


if __name__ == "__main__":
    unittest.main()
