#!/usr/bin/env python3
"""Guard for Lane-2 distribution fuzz defects (2026-12-23).

Witness: scipy.stats.f.ppf (independent reference), values pinned
below. finv upper tail with small d2 saturates in mr.py
_fdist_builtin: z=betaincinv(d1/2,d2/2,p), x=d2*z/(d1*(1-z)) loses
(1-z) as z->1. Verified-exact complement form for p>0.5:
w=betaincinv(d2/2,d1/2,1-p), x=d2*(1-w)/(d1*w).

RED until the core (mr.py) fix lands; Lane 2 was barred from
editing mr.py in the run that found this.
"""
import unittest

import mr


def val(src):
    return float(mr.run_source(src).env["y"][0, 0])


class TestFinvUpperTail(unittest.TestCase):
    def test_finv_small_d2_extreme_p(self):
        # scipy.stats.f.ppf(0.999, 5, 0.3) = 1.9943e19 (pinned);
        # pre-fix Taraz returned 5.40432e14.
        got = val("y=finv(0.999,5,0.3);")
        self.assertAlmostEqual(got / 1.9943e19, 1.0, delta=1e-3)

    def test_finv_small_d2_moderate_p(self):
        # scipy.stats.f.ppf(0.99, 5, 0.3) = 4.29659e12 (pinned);
        # pre-fix Taraz returned 4.28914e12 (0.17% low).
        got = val("y=finv(0.99,5,0.3);")
        self.assertAlmostEqual(got / 4.29659e12, 1.0, delta=1e-6)

    def test_finv_ordinary_still_exact(self):
        # scipy.stats.f.ppf(0.95, 5, 10) = 3.3258345304130104
        got = val("y=finv(0.95,5,10);")
        self.assertAlmostEqual(got, 3.3258345304130104, delta=1e-9)


if __name__ == "__main__":
    unittest.main()
