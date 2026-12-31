#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1083 guard: text file I/O family.

Witness: fuzz/fuzz1083.py (seed 10831083) -- 1,088 cases, 66
mismatches in 19 defect classes D01-D19 below; the rest of the
family had 0 mismatches, including 800 sprintf format cases against
live Octave 8.4.0 where MATLAB and Octave semantics coincide
(%d/%i/%u/%o/%x/%X/%e/%E/%f/%g/%G/%s/%c with flags/width/precision,
vector recycling column-major, multi-specifier formats), fopen/
fclose modes and missing-file -1+message, fprintf-to-file exact
bytes and ASCII count, fgetl/fgets/EOF/CRLF, fseek/ftell/frewind,
fscanf shapes/count/hex/skip and 60 random integer files, textscan
delimiter/header/CollectOutput/repeat/skip and 40 random float
vectors, readmatrix header/ragged/NaN-fill/Range, 30 writematrix
round-trips, readtable/writetable round-trip, importdata numeric
and header data/colheaders, fileread, and bad-fid errors.
Oracle: documented MATLAB semantics; MATLAB wins over Octave where
they differ (conversion-not-fit %e override, positional %2$s,
subtype %bx, importdata struct, writematrix plain integers).
Divergences deliberately not pinned: %*d dynamic width (Octave
only), +/space flag on %u, textscan %c output class, sprintf %s of
a char matrix, feof right after fgetl reads the final
newline-terminated line.  See fuzz/fuzz1083.py header.

TestTextIoGreen pins correct behaviour.
TestTextIoDefects1083 pins D01-D19 as expectedFailure:
  D01 fprintf screen adds newline between calls without trailing
      \\n (known since steps 1033/1048; file writes are exact).
  D02 integer conversion that does not fit the data must override
      to %e; Taraz truncates/wraps: sprintf('%d',3.7)='3'.
  D03 subtype %bx/%tx unsupported.
  D04 char vector not consumed elementwise: sprintf('%c','abc')='a'.
  D05 incomplete final recycling cycle errors instead of partial
      print; sprintf('%d',[]) errors instead of ''.
  D06 sprintf('%%d',5) hangs (infinite loop; subprocess timeout).
  D07 fseek beyond EOF succeeds instead of -1/position unchanged.
  D08 feof still 0 after exhaustive fscanf.
  D09 scanset %[...] and textscan %q unsupported.
  D10 textscan typed classes: %d double not int32, %u not uint32,
      %d8/%f32 rejected.
  D11 textscan 'EmptyValue' ignored; stops at the empty field.
  D12 fclose of invalid fid returns -1 instead of erroring.
  D13 writematrix/writetable write '1.0' and CRLF, not '1' and LF.
  D14 importdata textdata keeps only the header row.
  D15 fgets(fid,nchar) ignores nchar.
  D16 fprintf return counts characters, not bytes (non-ASCII).
  D17 ferror missing entirely.
  D18 textscan single-field format with explicit Delimiter stops
      after the first field.
  D19 0 flag not ignored when precision given for integer
      conversions: sprintf('%010.1o',36268) zero-pads.
"""
import os
import subprocess
import sys
import tempfile
import unittest

import numpy as np

import mr

TMP = tempfile.mkdtemp(prefix="taraz-test1083-")


def val(src):
    return mr.run_source(src.replace("@TMP@", TMP)).env["y"]


def arr(src):
    return np.asarray(val(src), dtype=float)


def write(name, content):
    mode = "wb" if isinstance(content, bytes) else "w"
    with open(os.path.join(TMP, name), mode) as f:
        f.write(content)


write("nums.txt", "1 2 3 4 5 6\n")
write("words.txt", "hello world\nfoo bar\n")
write("lines.txt", "one\ntwo\nthree")
write("csv.txt", "name,age\nalice,30\nbob,25\n")
write("data.csv", "1,2,3\n4,5,6\n")


class TestTextIoGreen(unittest.TestCase):
    def test_sprintf_engine(self):
        self.assertEqual(val(r"y=sprintf('%5d|%-5d|%05d|%+d',3,3,-3,3);"),
                         "    3|3    |-0003|+3")
        self.assertEqual(val(r"y=sprintf('%.2f|%8.3f|%g',3.14159,3.14159,1234567);"),
                         "3.14|   3.142|1.23457e+06")
        self.assertEqual(val(r"y=sprintf('%2$s %1$s','a','b');"), "b a")
        self.assertEqual(val(r"y=sprintf('%d ',[1 2;3 4]);"), "1 3 2 4 ")
        self.assertEqual(val(r"y=sprintf('%s ',{'a','bb'});"), "a bb ")
        self.assertEqual(val(r"y=sprintf('a\tb\nc');"), "a\tb\nc")
        self.assertEqual(val(r"y=sprintf('%s',pi);"), "3.141593e+00")

    def test_fopen_fprintf_fgetl(self):
        self.assertEqual(arr(r"[y,m]=fopen('@TMP@/nope.txt','r');")[0, 0], -1)
        mr.run_source((r"fid=fopen('@TMP@/w.txt','w'); "
                       r"fprintf(fid,'abc'); fprintf(fid,'def\n'); "
                       r"fclose(fid);").replace("@TMP@", TMP))
        self.assertEqual(open(os.path.join(TMP, "w.txt")).read(), "abcdef\n")
        self.assertEqual(val(r"fid=fopen('@TMP@/lines.txt','r'); "
                             r"y=fgetl(fid); fclose(fid);"), "one")
        self.assertEqual(val(r"fid=fopen('@TMP@/lines.txt','r'); "
                             r"y=fgets(fid); fclose(fid);"), "one\n")
        self.assertEqual(arr(r"fid=fopen('@TMP@/lines.txt','r'); "
                             r"fseek(fid,4,'bof'); y=ftell(fid); "
                             r"fclose(fid);")[0, 0], 4)
        with self.assertRaises(mr.EvalError):
            mr.run_source("y=fgetl(999);")

    def test_fscanf_textscan(self):
        np.testing.assert_array_equal(
            arr(r"fid=fopen('@TMP@/nums.txt','r'); y=fscanf(fid,'%d'); "
                r"fclose(fid);"),
            [[1], [2], [3], [4], [5], [6]])
        np.testing.assert_array_equal(
            arr(r"fid=fopen('@TMP@/nums.txt','r'); y=fscanf(fid,'%d',[2 3]); "
                r"fclose(fid);"),
            [[1, 3, 5], [2, 4, 6]])
        self.assertEqual(val(r"fid=fopen('@TMP@/words.txt','r'); "
                             r"y=fscanf(fid,'%s'); fclose(fid);"),
                         "helloworldfoobar")
        np.testing.assert_array_equal(
            arr(r"C=textscan('1 2 3 4','%f %f','CollectOutput',true); "
                r"y=C{1};"), [[1, 2], [3, 4]])

    def test_matrix_table_importdata_fileread(self):
        np.testing.assert_array_equal(
            arr(r"y=readmatrix('@TMP@/data.csv');"), [[1, 2, 3], [4, 5, 6]])
        np.testing.assert_array_equal(
            arr(r"writematrix([1 2;3 4],'@TMP@/rt.csv'); "
                r"y=readmatrix('@TMP@/rt.csv');"), [[1, 2], [3, 4]])
        np.testing.assert_array_equal(
            arr(r"T=readtable('@TMP@/csv.txt'); y=T.age;"), [[30], [25]])
        np.testing.assert_array_equal(
            arr(r"S=importdata('@TMP@/csv.txt'); y=S.data;"), [[30], [25]])
        self.assertEqual(val(r"y=fileread('@TMP@/words.txt');"),
                         "hello world\nfoo bar\n")


class TestTextIoDefects1083(unittest.TestCase):
    @unittest.expectedFailure
    def test_d01_fprintf_screen_newline(self):
        out = mr.run_source(r"fprintf('abc'); fprintf('def');").output
        self.assertEqual("\n".join(out), "abcdef")

    def test_d02_int_conversion_override(self):
        self.assertEqual(val(r"y=sprintf('%d',3.7);"), "3.700000e+00")
        self.assertEqual(val(r"y=sprintf('%x',-1);"), "-1.000000e+00")
        self.assertEqual(val(r"y=sprintf('%u',-1);"), "-1.000000e+00")

    def test_d03_subtype_specifier(self):
        self.assertEqual(val(r"y=sprintf('%bx',1.5);"),
                         "3ff8000000000000")
        self.assertEqual(val(r"y=sprintf('%tx',1.5);"), "3fc00000")

    def test_d04_char_vector_consumption(self):
        self.assertEqual(val(r"y=sprintf('%c','abc');"), "abc")
        self.assertEqual(val(r"y=sprintf('%d ','ABC');"), "65 66 67 ")

    def test_d05_incomplete_recycle(self):
        self.assertEqual(val(r"y=sprintf('%d %d\n',[1 2 3]);"), "1 2\n3 ")
        self.assertEqual(val(r"y=sprintf('%d',[]);"), "")

    def test_d06_percent_extra_arg_hang(self):
        root = os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__))))
        code = ("import sys; sys.path.insert(0, %r); import mr; "
                "print(mr.run_source(%r).env['y'])" %
                (root, "y=sprintf('%%d',5);"))
        r = subprocess.run([sys.executable, "-c", code],
                           capture_output=True, timeout=8)
        self.assertEqual(r.stdout.decode().strip(), "%d")

    @unittest.expectedFailure
    def test_d07_fseek_beyond_eof(self):
        self.assertEqual(arr(r"fid=fopen('@TMP@/lines.txt','r'); "
                             r"y=fseek(fid,1000,'bof'); fclose(fid);")[0, 0],
                         -1)

    @unittest.expectedFailure
    def test_d08_feof_after_fscanf(self):
        self.assertEqual(arr(r"fid=fopen('@TMP@/nums.txt','r'); "
                             r"fscanf(fid,'%d'); y=feof(fid); "
                             r"fclose(fid);")[0, 0], 1)

    @unittest.expectedFailure
    def test_d09_scanset_quoted(self):
        self.assertEqual(val(r"C=textscan('a,b,c','%[^,]'); y=C{1}{2};"),
                         "b")
        self.assertEqual(val(r"""C=textscan('"hi there" 5','%q %f'); y=C{1}{1};"""),
                         "hi there")

    @unittest.expectedFailure
    def test_d10_textscan_classes(self):
        self.assertEqual(val(r"C=textscan('1 2','%d'); y=class(C{1});"),
                         "int32")
        self.assertEqual(val(r"C=textscan('1 2','%u'); y=class(C{1});"),
                         "uint32")
        self.assertEqual(val(r"C=textscan('1.5','%f32'); y=class(C{1});"),
                         "single")

    # غلام گام ۱۴۱۲: پین برداشته شد، اصلاح X12 این دو را هم بست
    def test_d11_textscan_emptyvalue(self):
        np.testing.assert_array_equal(
            arr(r"C=textscan('1,,3','%f','Delimiter',',',"
                r"'EmptyValue',-1); y=C{1};"), [[1], [-1], [3]])

    @unittest.expectedFailure
    def test_d12_fclose_invalid_fid(self):
        with self.assertRaises(mr.EvalError):
            mr.run_source("y=fclose(999);")

    @unittest.expectedFailure
    def test_d13_writematrix_text(self):
        mr.run_source(r"writematrix([1 2;3 4],'@TMP@/wm.csv');"
                      .replace("@TMP@", TMP))
        self.assertEqual(open(os.path.join(TMP, "wm.csv"), "rb").read(),
                         b"1,2\n3,4\n")

    @unittest.expectedFailure
    def test_d14_importdata_textdata(self):
        np.testing.assert_array_equal(
            arr(r"S=importdata('@TMP@/csv.txt'); y=size(S.textdata);"),
            [[3, 2]])
        self.assertEqual(val(r"S=importdata('@TMP@/csv.txt'); "
                             r"y=S.textdata{2,1};"), "alice")

    @unittest.expectedFailure
    def test_d15_fgets_nchar(self):
        self.assertEqual(val(r"fid=fopen('@TMP@/lines.txt','r'); "
                             r"y=fgets(fid,2); fclose(fid);"), "on")

    def test_d16_fprintf_byte_count(self):
        self.assertEqual(arr("fid=fopen('@TMP@/uni.txt','w'); "
                             "y=fprintf(fid,'سلام'); fclose(fid);")[0, 0], 8)

    @unittest.expectedFailure
    def test_d17_ferror_missing(self):
        self.assertEqual(arr(r"y=exist('ferror');")[0, 0], 5)

    # غلام گام ۱۴۱۲: پین برداشته شد، اصلاح X12 این دو را هم بست
    def test_d18_textscan_delimiter_repeat(self):
        np.testing.assert_array_equal(
            arr(r"C=textscan('1,2,3','%f','Delimiter',','); y=C{1};"),
            [[1], [2], [3]])

    def test_d19_zero_flag_precision(self):
        self.assertEqual(val(r"y=sprintf('%010.1o',36268);"),
                         "     106654")
        self.assertEqual(val(r"y=sprintf('%0+11.2d',-230);"),
                         "       -230")


if __name__ == "__main__":
    unittest.main()
