#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1088 (Lane 1, compat): sprintf/fprintf format engine --
fuzz1083 defects D02-D06, D16, D19 closed by the
ext_compat1088 override (mr.py untouched this run).

Witness: fuzz/fuzz1083.py, seed 10831083, same script before
and after. Octave is not on this machine, so its 800-case
oracle section skips both times: 288 structured cases,
mismatches 66 -> 35, the 31 closed being exactly
D02 (11) + D03 (4) + D04 (4) + D05 (4) + D06 (2) + D16 (2)
+ D19 (4). D06 was the worst: sprintf('%%d',5) hung >8s
(core _SPEC_RE.findall sees a phantom '%d' inside '%%d',
the main loop consumes nothing, recycling never ends).
"""
import os
import subprocess
import sys
import tempfile
import unittest

import mr


def val(src):
    return mr.run_source(src).env["y"]


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))


class TestPercentHang1088(unittest.TestCase):
    def test_d06_percent_extra_arg_no_hang(self):
        # Subprocess with timeout, as in fuzz1083: a regression
        # must fail this test, never hang the suite.
        for src, want in (("y=sprintf('%%d',5);", "%d"),
                          ("y=sprintf('100%% done',5);",
                           "100% done"),
                          ("y=sprintf('%%',1,2,3);", "%"),
                          ("y=fprintf('%%d\\n',5);", "3")):
            code = ("import sys; sys.path.insert(0, %r); "
                    "import mr; "
                    "print(mr.run_source(%r).env['y'])" %
                    (ROOT, src))
            r = subprocess.run([sys.executable, "-c", code],
                               capture_output=True, timeout=30)
            got = r.stdout.decode().strip()
            if want == "3":
                self.assertIn("3.", got, src)
            else:
                self.assertEqual(got, want, src)

    def test_percent_green_unchanged(self):
        self.assertEqual(val(r"y=sprintf('100%%');"), "100%")
        self.assertEqual(val(r"y=sprintf('%%%d',5);"), "%5")
        self.assertEqual(val(r"y=sprintf('%d%%',[1 2]);"),
                         "1%2%")
        self.assertEqual(val(r"y=sprintf('abc',1,2);"), "abc")


class TestIntOverride1088(unittest.TestCase):
    def test_d02_conversion_override(self):
        for fmt, v in [("%d", 3.7), ("%d", -3.7), ("%i", 0.5),
                       ("%x", -1), ("%X", -255), ("%u", -1),
                       ("%o", -8), ("%x", 3.5), ("%u", 3.5),
                       ("%d", 1e20)]:
            self.assertEqual(val(f"y=sprintf('{fmt}',{v!r});"),
                             f"{v:.6e}", (fmt, v))
        self.assertEqual(val(r"y=sprintf('%d',Inf);"), "Inf")
        self.assertEqual(val(r"y=sprintf('%u',-Inf);"), "-Inf")
        self.assertEqual(val(r"y=sprintf('%x',NaN);"), "NaN")

    def test_d02_integer_still_integer(self):
        self.assertEqual(val(r"y=sprintf('%d',-3);"), "-3")
        self.assertEqual(val(r"y=sprintf('%x',255);"), "ff")
        self.assertEqual(val(r"y=sprintf('%d',2^53);"),
                         "9007199254740992")
        self.assertEqual(val(r"y=sprintf('%d','A');"), "65")
        self.assertEqual(val(r"y=sprintf('%d',true);"), "1")


class TestSubtype1088(unittest.TestCase):
    def test_d03_subtype_specifiers(self):
        self.assertEqual(val(r"y=sprintf('%bx',1.5);"),
                         "3ff8000000000000")
        self.assertEqual(val(r"y=sprintf('%tx',1.5);"),
                         "3fc00000")
        self.assertEqual(val(r"y=sprintf('%bu',1.5);"),
                         str(0x3FF8000000000000))
        self.assertEqual(val(r"y=sprintf('%bX',-2.5);"),
                         "C004000000000000")
        self.assertEqual(val(r"y=sprintf('%bd',-2.5);"),
                         str(0xC004000000000000 - 2 ** 64))
        self.assertEqual(val(r"y=sprintf('%tu',1.5);"),
                         str(0x3FC00000))

    def test_d03_subtype_invalid(self):
        with self.assertRaises(Exception):
            val(r"y=sprintf('%bf',1.5);")
        with self.assertRaises(Exception):
            val(r"y=sprintf('%b',1.5);")


class TestCharVector1088(unittest.TestCase):
    def test_d04_elementwise_consumption(self):
        self.assertEqual(val(r"y=sprintf('%c','abc');"), "abc")
        self.assertEqual(val(r"y=sprintf('%d ','ABC');"),
                         "65 66 67 ")
        self.assertEqual(val(r"y=sprintf('%f ','AB');"),
                         "65.000000 66.000000 ")
        self.assertEqual(val(r"y=sprintf('%c|','xy');"), "x|y|")

    def test_d04_string_still_whole(self):
        self.assertEqual(val(r"y=sprintf('%s','abc');"), "abc")
        self.assertEqual(val(r"y=sprintf('%s|','abc');"), "abc|")
        self.assertEqual(val(r"y=sprintf('%s ',{'a','bb'});"),
                         "a bb ")
        self.assertEqual(val(r'y=sprintf("%s","hi");'), "hi")


class TestIncompleteRecycle1088(unittest.TestCase):
    def test_d05_partial_format(self):
        self.assertEqual(val(r"y=sprintf('%d %d\n',[1 2 3]);"),
                         "1 2\n3 ")
        self.assertEqual(
            val(r"y=sprintf('%d-%d-%d\n',[1 2 3 4 5]);"),
            "1-2-3\n4-5-")
        self.assertEqual(val(r"y=sprintf('%d',[]);"), "")
        self.assertEqual(val(r"y=sprintf('%d %s',1);"), "1 ")

    def test_d05_no_argument_still_errors(self):
        with self.assertRaises(Exception) as cm:
            val(r"y=sprintf('%d');")
        self.assertIn("ورودی کم", str(cm.exception))


class TestZeroFlagPrecision1088(unittest.TestCase):
    def test_d19_zero_flag_ignored_with_precision(self):
        self.assertEqual(val(r"y=sprintf('%010.1o',36268);"),
                         "     106654")
        self.assertEqual(val(r"y=sprintf('%#08.4X',442608);"),
                         "  0X6C0F0")
        self.assertEqual(val(r"y=sprintf('%0+11.2d',-230);"),
                         "       -230")
        self.assertEqual(val(r"y=sprintf('% 08.6i',206);"),
                         "  000206")

    def test_d19_zero_flag_without_precision_kept(self):
        self.assertEqual(val(r"y=sprintf('%05d|',42);"),
                         "00042|")
        self.assertEqual(val(r"y=sprintf('%010o',36268);"),
                         "0000106654")


class TestFprintfBytes1088(unittest.TestCase):
    def test_d16_byte_count(self):
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "uni.txt").replace("\\", "/")
            self.assertEqual(
                val(f"fid=fopen('{p}','w'); "
                    f"y=fprintf(fid,'سلام'); fclose(fid);"),
                8)
            p2 = os.path.join(td, "uni2.txt").replace("\\", "/")
            self.assertEqual(
                val(f"fid=fopen('{p2}','w'); "
                    f"y=fprintf(fid,'héllo'); fclose(fid);"),
                6)

    def test_fprintf_green_unchanged(self):
        self.assertEqual(val(r"y=fprintf(1,'hi\n');"), 3)
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "a.txt").replace("\\", "/")
            mr.run_source(f"fid=fopen('{p}','w'); "
                f"fprintf(fid,'%d %d\\n',[1 2;3 4]); "
                f"fclose(fid);")
            with open(p, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "1 3\n2 4\n")


class TestGreenRegressions1088(unittest.TestCase):
    def test_core_format_paths(self):
        self.assertEqual(val(r"y=sprintf('%d-%s-%c',5,'x',65);"),
                         "5-x-A")
        self.assertEqual(val(r"y=sprintf('Q=%.2f',707.10678);"),
                         "Q=707.11")
        self.assertEqual(val(r"y=sprintf('%-4s|','ab');"),
                         "ab  |")
        self.assertEqual(val(r"y=sprintf('%d ',[1 2;3 4]);"),
                         "1 3 2 4 ")
        self.assertEqual(val(r"y=sprintf('%2$s %1$s','a','b');"),
                         "b a")
        self.assertEqual(
            val(r"y=sprintf('%3$d %1$d %2$d',1,2,3);"), "3 1 2")
        self.assertEqual(val(r"y=sprintf('%s',pi);"),
                         "3.141593e+00")
        self.assertEqual(val(r"y=sprintf('%s',65);"), "A")
        self.assertEqual(val(r"y=sprintf('%c',[65 66 67]);"),
                         "ABC")
        self.assertEqual(val(r"y=class(sprintf('%d',5));"),
                         "char")
        self.assertEqual(val(r"y=sprintf('%f|%g|%e',Inf,NaN,-Inf);"),
                         "Inf|NaN|-Inf")

    def test_invalid_format_still_errors(self):
        with self.assertRaises(Exception):
            val(r"y=sprintf('%q',5);")
        with self.assertRaises(Exception):
            val(r"y=sprintf(5);")


if __name__ == "__main__":
    unittest.main()
