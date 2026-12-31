#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1467 guard: makedist('Triangular') vertical depth.

Before: 0/27 valid Triangular cases (step 1465 probe) and the
generic pdf('Triangular',1,0,2,3) returned NaN because the
generic form read the parameters as (a,c,b) instead of the
documented (a,b,c) = (lower, peak, upper).  Oracles are the
analytic triangular formulas, computed here independently:
mean (a+b+c)/3, variance (a^2+b^2+c^2-ab-ac-bc)/18, piecewise
pdf/cdf/icdf.  For a=0,b=2,c=3: pdf(1)=1/3, pdf(2)=2/3,
cdf(1)=1/6, cdf(2)=2/3, cdf(2.5)=11/12, median sqrt(3).
"""
import math
import unittest

import numpy as np

import mr

PD = "pd=makedist('Triangular','a',0,'b',2,'c',3); "


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


class TestTriangular1467(unittest.TestCase):
    def close(self, src, expected):
        got = run(src)
        exp = np.asarray(expected, dtype=float).reshape(got.shape)
        self.assertTrue(np.allclose(got, exp, atol=1e-10),
                        f"{src}: got {got.tolist()} want {exp.tolist()}")

    def test_construction(self):
        self.close("pd=makedist('Triangular'); y=[pd.a pd.b pd.c]",
                   [0, 0.5, 1])
        self.close(PD + "y=[pd.a pd.b pd.c]", [0, 2, 3])
        self.close("pd=makedist('triangular','a',0,'b',2,'c',3);"
                   " y=[pd.a pd.b pd.c]", [0, 2, 3])
        self.close("pd=makedist('Triangular','b',0.7);"
                   " y=[pd.a pd.b pd.c]", [0, 0.7, 1])
        self.close(PD + "y=[pd.Mean pd.Variance]", [5 / 3, 7 / 18])
        self.close("pd=makedist('Triangular'); y=[pd.Mean pd.Variance]",
                   [0.5, 1 / 24])

    def test_pdf_cdf_icdf(self):
        self.close(PD + "y=pdf(pd,[0 1 2 2.5 3 4 -1])",
                   [0, 1 / 3, 2 / 3, 1 / 3, 0, 0, 0])
        self.close(PD + "y=cdf(pd,[-1 0 1 2 2.5 3 4])",
                   [0, 0, 1 / 6, 2 / 3, 11 / 12, 1, 1])
        self.close(PD + "y=cdf(pd,2,'upper')", [1 / 3])
        self.close(PD + "y=icdf(pd,[0 1/6 2/3 11/12 1])",
                   [0, 1, 2, 2.5, 3])

    def test_generic_form_order(self):
        # غلام: صورت عمومی هم ترتیب مستند a,b,c را می‌خواند.
        self.close("y=pdf('Triangular',1,0,2,3)", [1 / 3])
        self.close("y=cdf('Triangular',2,0,2,3)", [2 / 3])
        self.close("y=icdf('Triangular',2/3,0,2,3)", [2])
        got = run("y=pdf('Triangular',1,0,3,2)")
        self.assertTrue(np.isnan(got).all())

    def test_methods(self):
        iqr = (3 - math.sqrt(0.75)) - math.sqrt(1.5)
        self.close(PD + "y=[mean(pd) var(pd) std(pd) median(pd) iqr(pd)]",
                   [5 / 3, 7 / 18, math.sqrt(7 / 18), math.sqrt(3), iqr])
        self.close("rng(42); " + PD +
                   "r=random(pd,1,200); y=[size(r) min(r)>=0 max(r)<=3]",
                   [1, 200, 1, 1])
        self.close("pd=truncate(makedist('Triangular','a',0,'b',2,'c',3),"
                   "1,2.5); y=[cdf(pd,2) pdf(pd,2)]", [2 / 3, 8 / 9])
        self.close(PD + "y=negloglik(pd,[1 2 2.5])", [math.log(27 / 2)])

    def test_invalid_parameters(self):
        for src in (
                "pd=makedist('Triangular','a',3,'b',2,'c',4); y=1",
                "pd=makedist('Triangular','a',0,'b',4,'c',3); y=1",
                "pd=makedist('Triangular','a',1,'b',1,'c',1); y=1",
                "pd=makedist('Triangular','mu',0); y=1"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main(verbosity=2)
