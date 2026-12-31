#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1320 guard: string/text family, deep pass (Lane 4).

Witness: fuzz/fuzz1320.py (seed 13201320) -- 1,959 cases, 3,389
compared elements.  Green with 0 mismatches (1,180 cases): string
array algebra (plus/append/strcat/comparisons/sort/unique/ismember/
set ops/max/min/sortrows/groupcounts), missing-string semantics,
existing pattern constructors (digits/letters/whitespace/
alphanumerics, exact and range counts), regexp deep forms (names,
tokenExtents, lookahead/behind, cell input, regexprep $n/${name}/$0,
once, split, ignorecase, lineanchors), sscanf/sprintf/num2str/
int2str/mat2str/str2num/str2double/textscan/validatestring/compose
single-argument, conversions (cellstr/string/char/convert scalar),
splitlines/strsplit/split/join forms.  Step 1211 classes D01, D02,
D04, D05 spot-check closed, not recounted.
Defects (documented MATLAB signatures), every case in the fuzz run
failing: D01 pattern + and | composition (40); D02 nine missing
pattern constructors (45); D03 pattern boundary rejected by
extractBefore/After/Between, eraseBetween, replaceBetween, strip
(42); D04 extractBetween returns only the first match (40); D05
convertCharsToStrings/convertStringsToChars do not convert inside
cell/struct/table (42); D06 fillmissing string array (36);
D07 mode string array retired step 1409 (false defect: documented
mode rejects strings, green S07 in the fuzz run); D08 regexp multiple outputs without an output
option (40); D09 regexprep dynamic ${expression} (36); D10 compose
multiple array arguments pair by recycling, not elementwise (40);
D11 string curly-brace indexing (36); D12 base2dec/hex2dec/bin2dec
char-matrix rows (36); D13 strfind string scalar returns cell (36);
D14 sscanf %[...] scanset (36); D15 textscan %q (36); D16 textwrap
undefined (36); D17 char-matrix row-wise functions collapse to the
first row (42); D18 wildcardPattern is zero-or-more, not a single
character (36); D19 sscanf %s-only returns char, not numeric codes
(24).
Oracle-uncertain, not defects, not pinned here: O01 (50 of 64):
pad width array, insertBefore position vector, contains
pattern+IgnoreCase, string(pattern), extract position vector,
unique duplicate missing, regexp empty matches, num2str matrix
padding, str2double hex/underscore, splitlines trailing newline,
fillmissing 'previous' on strings, mode on cellstr.
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env["y"]


def sdata(src):
    return run(src).data


def num(src):
    return np.asarray(run(src), dtype=float)


class TestStringGreen1320(unittest.TestCase):
    def test_string_algebra(self):
        self.assertEqual(sdata('y="a"+"b";'), [["ab"]])
        self.assertEqual(sdata('y="a"+1;'), [["a1"]])
        self.assertEqual(sdata('y=sort(["b" "A" "a"]);'),
                         [["A", "a", "b"]])
        self.assertEqual(sdata('y=unique(["b" "a" "b"]);'),
                         [["a", "b"]])
        self.assertEqual(num('y=ismember(["b" "x"],["a" "b"]);').tolist(),
                         [[1.0, 0.0]])

    def test_missing_semantics(self):
        self.assertEqual(
            num('y=ismissing(["a" string(missing)]);').tolist(),
            [[0.0, 1.0]])
        self.assertEqual(sdata('y=sort(["b" string(missing) "a"]);'),
                         [["a", "b", None]])
        self.assertEqual(sdata('y=rmmissing(["a" string(missing)]);'),
                         [["a"]])

    def test_pattern_basics(self):
        self.assertEqual(run("y=extract('a12b3',digitsPattern);").data,
                         [["12"], ["3"]])
        self.assertEqual(num("y=count('a12b345',digitsPattern(2));")
                         .tolist(), [[2.0]])
        self.assertEqual(run("y=class(digitsPattern);"), "pattern")

    def test_regexp_deep(self):
        self.assertEqual(
            run("y=regexp('a1 b2','(?<L>\\w)(?<D>\\d)','names');")
            .data[0][1], {"L": "b", "D": "2"})
        self.assertEqual(run("y=regexprep('a1b2','\\d','[$0]');"),
                         "a[1]b[2]")
        self.assertEqual(
            run("y=regexp('foobar','foo(?=bar)','match');").data,
            [["foo"]])

    def test_parse_format(self):
        self.assertEqual(num("y=sscanf('1 2 3 4','%d',[2 2]);").tolist(),
                         [[1.0, 3.0], [2.0, 4.0]])
        self.assertEqual(run("y=sprintf('%05d',42);"), "00042")
        self.assertEqual(run("y=compose('%05d',[1 22]);").data,
                         [["00001", "00022"]])

    def test_conversions(self):
        self.assertEqual(run('y=char(["ab" "c"]);').rows, ("ab", "c "))
        self.assertEqual(sdata("y=string(['ab';'c ']);"),
                         [["ab"], ["c"]])
        self.assertEqual(run("y=convertStringsToChars(\"a\");"), "a")
        self.assertEqual(sdata('y=join(["a" "b" "c"],["-" "+"]);'),
                         [["a-b+c"]])


class TestStringDefects1320(unittest.TestCase):
    # closed step 1347 (mr.py): no longer expectedFailure
    def test_d01_pattern_composition(self):
        got = run("y=extract('a1 b22',lettersPattern+digitsPattern);")
        self.assertEqual(got.data, [["a1"], ["b22"]])

    # closed step 1326 (ext/fuzz): no longer expectedFailure
    def test_d02_missing_constructors(self):
        self.assertEqual(run("y=class(characterListPattern('abc'));"),
                         "pattern")

    # closed step 1332 (ext/compat): no longer expectedFailure
    def test_d03_pattern_boundary(self):
        self.assertEqual(run("y=extractBefore('a1b2',digitsPattern);"),
                         "a")

    # closed step 1357 (ext/phase): no longer expectedFailure
    def test_d04_extractbetween_multi(self):
        got = run("y=extractBetween('a[x]b[y]c','[',']');")
        self.assertEqual(got.data, [["x"], ["y"]])

    # Gholam: step1429 oracle error retired; documented: non-char input unaltered
    def test_d05_convert_nested(self):
        self.assertEqual(
            run("c=convertCharsToStrings({'a',1});y=class(c{1});"),
            "char")

    # closed step 1402 (mr.py wrap): no longer expectedFailure
    def test_d06_fillmissing_string(self):
        got = run('y=fillmissing(["a" string(missing)],'
                  '\'constant\',"x");')
        self.assertEqual(got.data, [["a", "x"]])

    # غلام: D07 گام ۱۴۰۹ بازنشسته شد؛ رد رشته رفتار مستند است
    def test_d07_mode_string_retired(self):
        with self.assertRaises(Exception):
            run('y=mode(["b" "a" "b"]);')

    def test_d08_regexp_multi_output(self):
        got = num("[st,en]=regexp('a1b22','\\d+');y=en;")
        self.assertEqual(got.tolist(), [[2.0, 5.0]])

    def test_d09_regexprep_dynamic(self):
        self.assertEqual(
            run("y=regexprep('a1b2','\\d+',"
                "'${num2str(str2double($0)*2)}');"), "a2b4")

    @unittest.expectedFailure
    def test_d10_compose_multi_arg(self):
        got = run("y=compose('%d-%d',[1 2],[3 4]);")
        self.assertEqual(got.data, [["1-3", "2-4"]])

    def test_d11_string_curly(self):
        self.assertEqual(run('s=["ab" "cd"];y=s{2};'), "cd")

    # Gholam: closed step1426, pin removed
    def test_d12_base2dec_rows(self):
        got = num("y=base2dec(['ff';'10'],16);")
        self.assertEqual(got.tolist(), [[255.0], [16.0]])

    # غلام: D13 بسته شد گام ۱۴۰۱ (mr.py)
    def test_d13_strfind_string(self):
        self.assertEqual(run('y=class(strfind("abcabc","bc"));'),
                         "double")

    # Gholam: closed step1426, pin removed
    def test_d14_sscanf_scanset(self):
        got = num("y=sscanf('abc123','%[a-z]%d');")
        self.assertEqual(got.tolist(),
                         [[97.0], [98.0], [99.0], [123.0]])

    # closed step 1326 (ext/fuzz): no longer expectedFailure
    def test_d15_textscan_q(self):
        got = run("y=textscan('\"a b\" 1','%q %d');")
        self.assertEqual(got.data[0][0].data, [["a b"]])

    # closed step 1326 (ext/fuzz): no longer expectedFailure
    def test_d16_textwrap(self):
        got = run("y=textwrap({'hello world foo'},5);")
        self.assertEqual(got.data, [["hello"], ["world"], ["foo"]])

    # closed step 1341: pin removed step 1357 (was unexpected success at HEAD)
    def test_d17_charmatrix_rows(self):
        self.assertEqual(run("y=upper(['ab';'cd']);").rows,
                         ("AB", "CD"))

    def test_d18_wildcard_single(self):
        self.assertEqual(num("y=count('abc',wildcardPattern);")
                         .tolist(), [[3.0]])

    @unittest.expectedFailure
    def test_d19_sscanf_s_codes(self):
        self.assertEqual(run("y=class(sscanf('ab cd','%s'));"),
                         "double")


if __name__ == "__main__":
    unittest.main()
