#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1020 guard (Lane 1 compat): closes the three string/text
defect classes pinned as expectedFailure by fuzz1016
(tests/fuzz/test_fuzz1016.py, notes/fuzz/fuzz1016-fa.md).

Witness, same script and seed before/after (fuzz/fuzz1016_strings.py,
seed 10161016): 1,844 cases, 23 mismatches -> 0 mismatches.
Oracle: documented MATLAB semantics (Octave is not on this machine):
  D1 strcat removes trailing spaces from CHAR inputs only; string
     inputs keep theirs: strcat("a ","b") is "a b" while
     strcat('a ','b') is 'ab'.
  D2 strcat accepts a cell array of character vectors and
     concatenates elementwise, scalar inputs broadcasting:
     strcat({'a ','b '},'c') is {'ac','bc'}.
  D3 sprintf spells non-finite values 'Inf'/'-Inf'/'NaN' for every
     float conversion (%f %e %g %E %F %G), never 'inf'/'INF'/'nan';
     sign flags and field width still apply, the 0 flag does not
     zero-pad a non-finite value.
"""
import unittest

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


def text(src, name="x"):
    v = val(src, name)
    if isinstance(v, str):
        return v
    return v.data[0][0]  # StringArray scalar


class TestStrcatStringTrailing1020(unittest.TestCase):
    def test_d1_string_keeps_trailing_space(self):
        self.assertEqual(text('x=strcat("a ","b")'), "a b")
        self.assertEqual(text('x=strcat("xC","Bc9A ")'), "xCBc9A ")
        self.assertEqual(text('x=strcat("a  ","b")'), "a  b")

    def test_d1_char_still_trimmed(self):
        self.assertEqual(text("x=strcat('a ','b')"), "ab")
        # mixed: char side trims, string side keeps
        self.assertEqual(text('x=strcat("a ",\'b \')'), "a b")
        self.assertEqual(text('x=strcat(\'a \',"b")'), "ab")
        self.assertEqual(val('x=strcat(["a " "b"],\'c \')').data,
                         [["a c", "bc"]])


class TestStrcatCellstr1020(unittest.TestCase):
    def test_d2_cell_elementwise(self):
        self.assertEqual(val("x=strcat({'a','b'},{'c','d'})").data,
                         [["ac", "bd"]])
        self.assertEqual(val("x=strcat({'a '},{'b'})").data, [["ab"]])

    def test_d2_scalar_broadcast_and_expansion(self):
        self.assertEqual(val("x=strcat({'a ','b '},'c')").data,
                         [["ac", "bc"]])
        self.assertEqual(val("x=strcat('c',{'a','b'})").data,
                         [["ca", "cb"]])
        self.assertEqual(val("x=strcat({'a';'b'},{'c','d'})").data,
                         [["ac", "ad"], ["bc", "bd"]])

    def test_d2_shape_mismatch_and_bad_cell_error(self):
        with self.assertRaises(Exception):
            val("x=strcat({'a','b'},{'c','d','e'})")
        with self.assertRaises(Exception):
            val("x=strcat({[1 2]},{'c'})")

    def test_numeric_extension_kept(self):
        self.assertEqual(text("x=strcat('Q=',707)"), "Q=707")
        self.assertEqual(val('x=strcat("n=",[1 2])').data,
                         [["n=1", "n=2"]])


class TestSprintfNonFinite1020(unittest.TestCase):
    def test_d3_inf_nan_spelling_all_float_convs(self):
        for conv in "feEgGF":
            self.assertEqual(
                text(f"x=sprintf('%{conv}',Inf)"), "Inf", conv)
            self.assertEqual(
                text(f"x=sprintf('%{conv}',-Inf)"), "-Inf", conv)
            self.assertEqual(
                text(f"x=sprintf('%{conv}',NaN)"), "NaN", conv)

    def test_d3_width_flags(self):
        self.assertEqual(text("x=sprintf('%10f|',Inf)"),
                         "       Inf|")
        self.assertEqual(text("x=sprintf('%-10f|',-Inf)"),
                         "-Inf      |")
        self.assertEqual(text("x=sprintf('%+f',Inf)"), "+Inf")
        self.assertEqual(text("x=sprintf('% f',Inf)"), " Inf")
        # 0 flag never zero-pads a non-finite value
        self.assertEqual(text("x=sprintf('%010f',-Inf)"),
                         "      -Inf")

    def test_d3_percent_s_override(self):
        self.assertEqual(text("x=sprintf('%s',Inf)"), "Inf")
        self.assertEqual(text("x=sprintf('%s',NaN)"), "NaN")

    def test_finite_formats_unchanged(self):
        self.assertEqual(text("x=sprintf('%.2f %e',1.5,12345.678)"),
                         "1.50 1.234568e+04")
        self.assertEqual(text("x=sprintf('%05d|%-5d|',42,42)"),
                         "00042|42   |")


if __name__ == "__main__":
    unittest.main()
