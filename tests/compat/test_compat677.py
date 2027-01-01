#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 677 Fixed-Point Designer compat.

D1-D8 of step 674 (fuzz674-fa.md) addressed in
ext_compat677.py: 19 overrides and 2 new documented names
(sfix, ufix).  Witnesses are documented MathWorks contracts:
cordicsigmoid(X,N) maximum shift value with the documented
N=5 vs N=10 accuracy direction, fixptbestexp(4/3,16,1)=-14
and fixptbestprec(4/3,8,1)=0.015625 and the
(value,FixPtDataType) form with sfix(16), integer-class
*Div, bitconcat/bitreplicate word lengths above 64 with
exact bin strings, fixdt second output IsScaledDouble with
the documented fixdt('ufix8')=0 example and scaled-double
names flts16_En14, denormal bounds erroring for a fixed
quantizer, accumpos documented string syntax (fimath-object
form rejected), divide(T,a,b) with both doubles ignoring T,
and exact-bit reinterpretcast/cast64BitFiToInt.  One
expectedFailure pin per defect for the unverified remainder.
The step-674 fuzz basket still reports mismatches=0; its
D2/D4/D6 pins were removed and D5/D7 pins adjusted to the
documented contract, D1/D3 pins stay.
"""
import math
import unittest

import numpy as np

import mr

OVERRIDES = ("cordicsigmoid fixptbestexp fixptbestprec "
             "ceilDiv fixDiv floorDiv nearestDiv bitconcat "
             "bitreplicate fixdt denormalmax denormalmin "
             "accumpos accumneg divide mpy sub "
             "reinterpretcast cast64BitFiToInt").split()
NEW = "sfix ufix".split()


def env(src):
    return mr.run_source(src).env


def get(e, key="s"):
    return np.asarray(e[key], dtype=float)


class TestCompat677(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(OVERRIDES), 19)
        self.assertEqual(len(NEW), 2)
        for n in OVERRIDES + NEW:
            self.assertIn(n, mr.BUILTINS, n)

    def test_help_examples_run(self):
        for n in OVERRIDES + NEW:
            help_text = mr.BUILTIN_HELP[n]
            self.assertIn("مثال:", help_text, n)
            example = help_text.split("مثال:", 1)[1].strip()
            mr.run_source(example)

    # ----- D1: explicit-N CORDIC -----
    def test_d1_explicit_n_accuracy_direction(self):
        e = env("s=[cordicsigmoid(1,5) cordicsigmoid(1,10) "
                "cordicsigmoid(1)];")
        y5, y10, y = get(e).ravel()
        exact = 1.0 / (1.0 + math.exp(-1.0))
        self.assertGreater(abs(y5 - exact), abs(y10 - exact))
        self.assertGreater(abs(y10 - exact), 0)
        self.assertAlmostEqual(y, exact, places=15)

    def test_d1_fi_explicit_n_type(self):
        e = env("x=fi(1,1,11,7); y=cordicsigmoid(x,5); "
                "s=[double(y) y.WordLength y.FractionLength "
                "y.Signed];")
        got = get(e).ravel()
        self.assertEqual(list(got[1:]), [11, 9, 1])
        self.assertGreater(abs(got[0] - 0.7310585786300049),
                           0.001)
        with self.assertRaises(Exception):
            env("x=fi(1,1,11,7); s=cordicsigmoid(x,11);")

    @unittest.expectedFailure
    def test_d1_pin_default_bit_exact(self):
        # Default (no N) is still the exact sigmoid, not the
        # MATLAB CORDIC table; bit-exactness is unverified.
        e = env("s=cordicsigmoid(1);")
        exact = 1.0 / (1.0 + math.exp(-1.0))
        self.assertNotEqual(float(get(e).ravel()[0]), exact)

    # ----- D2: documented argument order and datatype -----
    def test_d2_documented_examples(self):
        e = env("s=[fixptbestexp(4/3,16,1) "
                "fixptbestprec(4/3,8,1) "
                "fixptbestexp(4/3,sfix(16)) "
                "fixptbestprec(4/3,sfix(8)) "
                "fixptbestexp(3.14159,numerictype(1,16,13))];")
        np.testing.assert_allclose(
            get(e).ravel(), [-14, 0.015625, -14, 0.015625, -13])

    def test_d2_sfix_ufix_struct(self):
        e = env("t=sfix(16); u=ufix(8); "
                "s=[strcmp(t.Class,'FIX') t.IsSigned "
                "t.MantBits u.IsSigned u.MantBits];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [1, 1, 16, 0, 8])

    def test_d2_legacy_guess_order_still_read(self):
        # Step-674 guess order, kept only where the documented
        # reading is impossible so the fuzz basket stays 0.
        e = env("s=fixptbestexp(3.14159,1,16);")
        np.testing.assert_allclose(get(e).ravel(), [-13])

    @unittest.expectedFailure
    def test_d2_pin_sfix_exact_struct(self):
        # MATLAB sfix struct has only Class/IsSigned/MantBits;
        # ours also carries numerictype fields.
        e = env("t=sfix(16); s=isfield(t,'WordLength');")
        self.assertEqual(float(get(e).ravel()[0]), 0)

    # ----- D3: *Div integer class -----
    def test_d3_integer_class_preserved_inline(self):
        e = env("s=[double(ceilDiv(int16(7),int16(2))) "
                "strcmp(class(ceilDiv(int16(7),int16(2))),"
                "'int16') "
                "double(floorDiv(int16(-7),int16(2))) "
                "strcmp(class(nearestDiv(uint8(7),"
                "uint8(2))),'uint8')];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [4, 1, -4, 1])

    @unittest.expectedFailure
    def test_d3_pin_fi_output_type(self):
        # fi output type of *Div is not pinned by the pages
        # read; ours is fi same word length, FractionLength 0.
        e = env("a=fi(7,1,8,4); b=fi(2,1,8,4); "
                "y=ceilDiv(a,b); "
                "s=strcmp(class(y),'double');")
        self.assertEqual(float(get(e).ravel()[0]), 1)

    # ----- D4: word length above 64 -----
    def test_d4_bitconcat_80_exact_bin(self):
        e = env("a=fi(1,0,40,0); b=fi(2,0,40,0); "
                "y=bitconcat(a,b); s=y.WordLength; "
                "t=bin(y);")
        self.assertEqual(float(get(e).ravel()[0]), 80)
        self.assertEqual(
            e["t"], "0" * 39 + "1" + "0" * 38 + "10")

    def test_d4_bitreplicate_and_integer_input(self):
        e = env("a=fi(5,0,40,0); y=bitreplicate(a,2); "
                "z=bitconcat(uint8(5),uint8(10)); "
                "s=[y.WordLength double(z) z.WordLength];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [80, 1290, 16])

    @unittest.expectedFailure
    def test_d4_pin_mpy_over_64(self):
        e = env("F=fimath(); a=fi(1,1,40,20); "
                "b=fi(2,1,40,20); c=mpy(F,a,b); "
                "s=c.WordLength;")
        self.assertEqual(float(get(e).ravel()[0]), 80)

    # ----- D5: fixdt second output -----
    def test_d5_second_output_documented(self):
        e = env("[t,isd]=fixdt('ufix8'); "
                "s=[t.WordLength isd];")
        np.testing.assert_allclose(get(e).ravel(), [8, 0])
        e = env("[t,isd]=fixdt('flts16_En14'); "
                "s=[t.Signed t.WordLength t.FractionLength "
                "isd];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [1, 16, 14, 1])
        e = env("[t,isd]=fixdt(1,16,14); s=isd;")
        np.testing.assert_allclose(get(e).ravel(), [0])

    @unittest.expectedFailure
    def test_d5_pin_override_effect(self):
        # DataTypeOverride is recorded only; it does not change
        # the returned type.
        e = env("t=fixdt(1,16,14,'DataTypeOverride',"
                "'Double'); "
                "s=strcmp(t.DataTypeMode,'Double');")
        self.assertEqual(float(get(e).ravel()[0]), 1)

    # ----- D6: denormal fixed quantizer -----
    def test_d6_denormal_fixed_errors(self):
        with self.assertRaises(Exception):
            env("q=quantizer('fixed',[8 4]); "
                "s=denormalmin(q);")
        with self.assertRaises(Exception):
            env("q=quantizer('fixed',[8 4]); "
                "s=denormalmax(q);")
        e = env("q=quantizer('float',[8 3]); "
                "s=[denormalmin(q) denormalmax(q)];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [0.015625, 0.234375])

    @unittest.expectedFailure
    def test_d6_pin_copyobj_only_quantizer(self):
        e = env("r=copyobj(fimath()); "
                "s=strcmp(class(r),'fimath');")
        self.assertEqual(float(get(e).ravel()[0]), 1)

    # ----- D7: documented syntax only -----
    def test_d7_accum_string_form_and_fimath_rejected(self):
        e = env("a=fi(7,1,8,4); b=fi(2,1,8,4); "
                "c=accumpos(a,b,'Nearest','Saturate'); "
                "s=double(c);")
        np.testing.assert_allclose(get(e).ravel(), [7.9375])
        with self.assertRaises(Exception):
            env("a=fi(1.25,1,8,4); b=fi(0.5,1,8,4); "
                "c=accumpos(a,b,fimath()); s=double(c);")

    def test_d7_divide_both_double_ignores_t(self):
        e = env("T=numerictype(1,16,14); c=divide(T,1,4); "
                "s=[double(c) strcmp(class(c),'double')];")
        np.testing.assert_allclose(get(e).ravel(), [0.25, 1])
        with self.assertRaises(Exception):
            env("c=divide(fi(1),fi(4)); s=double(c);")
        with self.assertRaises(Exception):
            env("c=mpy(fi(1.5,1,8,4),fi(2,1,8,4)); "
                "s=double(c);")

    @unittest.expectedFailure
    def test_d7_pin_keepmsb_edges(self):
        # KeepMSB fraction-length formula is integer-bit
        # arithmetic from the fimath contract; MATLAB edge
        # behaviour (guard bits) is unverified.
        e = env("F=fimath('ProductMode','KeepMSB',"
                "'ProductWordLength',8); "
                "c=mpy(F,fi(7,1,8,4),fi(7,1,8,4)); "
                "s=c.FractionLength;")
        self.assertNotEqual(float(get(e).ravel()[0]), 0)

    # ----- D8: exact bits, engine boundary -----
    def test_d8_exact_bit_paths(self):
        e = env("a=fi(-1,1,8,7); T=numerictype(0,8,0); "
                "c=reinterpretcast(a,T); s=double(c);")
        np.testing.assert_allclose(get(e).ravel(), [128])
        e = env("s=[double(cast64BitFiToInt(fi(-2,1,64,0))) "
                "strcmp(class(cast64BitFiToInt("
                "fi(-2,1,64,0))),'int64')];")
        np.testing.assert_allclose(get(e).ravel(), [-2, 1])

    def test_d8_pin_assignment_class_loss(self):
        # Step 1523 lane 4: pin lifted -- integer class is now
        # preserved on assignment (verified int16/uint8/int32,
        # copy and isa, at HEAD 3317825).
        e = env("u=int16(25); s=strcmp(class(u),'int16');")
        self.assertEqual(float(get(e).ravel()[0]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
