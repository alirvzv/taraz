#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1330 guard: Financial Toolbox vertical pass (Lane 2).

Runs the differential suite in fuzz/vertical1330.py (documented
semantics and MathWorks worked examples; Octave absent on this VM)
and pins the two remaining probe gaps: the S10 cfspread/cfbyzero
cases pass an empty struct() with a placeholder expected value of
0, which no honest implementation can satisfy (an empty struct is
not a yield curve and must error).  emaxdrawdown was closed in
step 1336; see tests/financial/test_vertical1336.py and
notes/financial/vertical1336-fa.md.  The S10 emaxdrawdown case
likewise expects the placeholder 0, so the probe still reports
208/211 with all three S10 cases as mismatches.
"""
import importlib.util
import unittest

import numpy as np

import mr


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


class TestFinancialVertical1330(unittest.TestCase):
    def test_differential_suite(self):
        root = _os.path.dirname(_os.path.dirname(
            _os.path.dirname(_os.path.abspath(__file__))))
        spec = importlib.util.spec_from_file_location(
            "vertical1330", _os.path.join(root, "fuzz",
                                          "vertical1330.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertGreaterEqual(mod.CASES, 200)
        pinned = [m for m in mod.MISMATCHES if m[0] != "S10-pinned"]
        self.assertEqual(pinned, [],
                         "\n".join(str(m) for m in pinned[:10]))
        self.assertEqual(sum(mod.GREEN.values()), mod.CASES - 3)

    def test_documented_examples(self):
        # ewstats worked example (DecayFactor 0.98)
        np.testing.assert_allclose(
            run("[m,c]=ewstats([0.24 0.08;0.15 0.13;0.27 0.06;"
                "0.14 0.13],0.98); y=[m c(1,1) c(1,2) c(2,2)];").ravel(),
            [0.1995, 0.1002, 0.0032, -0.0017, 0.0010], atol=5e-5)
        # currency quoting worked examples
        self.assertEqual(
            mr.run_source("y=cur2frac(12.125,8);").env["y"], "12.1")
        self.assertEqual(
            mr.run_source("y=cur2str(-826444.4456,3);").env["y"],
            "($826444.446)")
        np.testing.assert_allclose(
            run("[o,f]=dec2thirtytwo([101.78;102.96]); y=[o;f];"
                ).ravel(), [101, 102, 25, 31])
        np.testing.assert_allclose(run("y=todecimal(100.05);").ravel(),
                                   [100.15625])
        np.testing.assert_allclose(run("y=toquoted(101.625,8);").ravel(),
                                   [101.05])
        # cfdatesq / tmfactor worked examples
        np.testing.assert_allclose(
            run("y=cfdatesq('14-Mar-1997','30-Nov-1998',2,0,1);"
                ).ravel(), [729541, 729724, 729906, 730089])
        np.testing.assert_allclose(
            run("y=tmfactor('1-Jan-2015','1-Jan-2016');").ravel(), [2])

    def test_returns_roundtrip(self):
        np.testing.assert_allclose(
            run("y=ret2tick(tick2ret([100;110;99;120]),100);").ravel(),
            [100, 110, 99, 120])
        np.testing.assert_allclose(
            run("y=tick2ret([100;110;99],'Method','Continuous');"
                ).ravel(), np.log([1.1, 0.9]))

    def test_inforatio_self_is_nan(self):
        y = run("[r,te]=inforatio([0.01;0.02;0.03],[0.01;0.02;0.03]);"
                " y=[r te];").ravel()
        self.assertTrue(np.isnan(y[0]))
        self.assertEqual(y[1], 0.0)

    @unittest.expectedFailure
    def test_cfspread_pinned(self):
        run("y=cfspread(struct(),98,[30;40;30],"
            "[datenum(2004,7,15);datenum(2005,7,15);"
            "datenum(2006,7,15)],datenum(2003,7,1));")

    @unittest.expectedFailure
    def test_cfbyzero_pinned(self):
        run("y=cfbyzero(struct(),[5 105],"
            "[datenum(2001,1,1) datenum(2002,1,1)],"
            "datenum(2000,1,1));")

    def test_emaxdrawdown_closed_1336(self):
        np.testing.assert_allclose(
            run("y=emaxdrawdown(0.001,0.02,250);").ravel(),
            [0.31013637], atol=1e-7)


if __name__ == "__main__":
    unittest.main()
