#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1521 guard: documented MATLAB cusum control chart.

Oracles independent of the implementation path: the tabular
recursion U=max(0,U+x-tmean-mshift*tdev/2),
L=min(0,L+x-tmean+mshift*tdev/2) worked by hand on small
sequences, the first-25 default estimate on a head whose mean
is 0 and sample std is exactly 1 by construction, and the
documented violation condition U>climit*tdev / L<-climit*tdev.
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def arr(env, name):
    return np.asarray(env[name], dtype=float)


class Test1521(unittest.TestCase):
    def test_upper_hand_recursion(self):
        # Gholam: k=0.5؛ U دستی: 0 0 0 1.5 3 4.5 6 و حد 5
        env = run("[iu,il,us,ls]=cusum([0 0 0 2 2 2 2],5,1,0,1)")
        self.assertTrue(np.allclose(arr(env, "us"),
                                    [[0, 0, 0, 1.5, 3, 4.5, 6]]))
        self.assertTrue(np.allclose(arr(env, "ls"),
                                    np.zeros((1, 7))))
        self.assertEqual(arr(env, "iu").tolist(), [[7.0]])
        self.assertEqual(arr(env, "il").size, 0)

    def test_lower_hand_recursion(self):
        # Gholam: L دستی: 0 0 -1.5 -3 -4.5 و حد -2، نخستین نقض 4
        env = run("[iu,il,us,ls]=cusum([0 0 -2 -2 -2],2,1,0,1)")
        self.assertTrue(np.allclose(
            arr(env, "ls"), [[0, 0, -1.5, -3, -4.5]]))
        self.assertEqual(arr(env, "il").tolist(), [[4.0]])
        self.assertEqual(arr(env, "iu").size, 0)

    def test_defaults_from_first_25(self):
        # Gholam: سر ۲۵تایی میانگین 0 و std نمونه‌ای دقیقاً 1
        # دارد (۱۲ جفت -1/+1 و یک صفر)؛ پس پیش‌فرض‌ها همان
        # climit=5 و mshift=1 و tmean=0 و tdev=1 است و چهار 2
        # پیاپی U را 1.5 و 3 و 4.5 و 6 می‌کند: نقض در 29.
        env = run("x=[repmat([-1 1],1,12) 0 2 2 2 2];"
                  "[iu,il,us,ls]=cusum(x)")
        self.assertEqual(arr(env, "iu").tolist(), [[29.0]])
        self.assertEqual(arr(env, "il").size, 0)
        self.assertAlmostEqual(arr(env, "us").ravel()[-1], 6.0)
        # Gholam: فقط climit داده شود، بقیه پیش‌فرض می‌مانند:
        # U از 2 در دومین 2 (نمونهٔ 27) می‌گذرد.
        env = run("x=[repmat([-1 1],1,12) 0 2 2 2 2];"
                  "[iu,il]=cusum(x,2)")
        self.assertEqual(arr(env, "iu").tolist(), [[27.0]])

    def test_all_flag_and_empty_placeholder(self):
        # Gholam: U برابر 1.5 و 3 و 4.5 و 6، هر چهار از حد 1
        # گذشته‌اند؛ بی "all" فقط نخستین برمی‌گردد.
        env = run("[iu,il]=cusum([2 2 2 2],1,1,0,1,\"all\")")
        self.assertTrue(np.allclose(arr(env, "iu"),
                                    [[1], [2], [3], [4]]))
        env = run("[iu,il]=cusum([2 2 2 2],1,1,0,1)")
        self.assertEqual(arr(env, "iu").tolist(), [[1.0]])
        # Gholam: [] یعنی پیش‌فرض؛ U برابر 1.5 و 3 زیر حد 5 است.
        env = run("[iu,il,us,ls]=cusum([2 2],[],[],0,1)")
        self.assertEqual(arr(env, "iu").size, 0)
        self.assertTrue(np.allclose(arr(env, "us"), [[1.5, 3]]))

    def test_mshift_scales_reference_and_orientation(self):
        # Gholam: mshift=2 یعنی k=1 و U برابر 1 و 2 و 3؛
        # mshift=0 یعنی k=0 و U برابر 2 و 4 و 6 و نقض در 3.
        env = run("[iu,il,us,ls]=cusum([2;2;2],5,2,0,1)")
        self.assertTrue(np.allclose(arr(env, "us"),
                                    [[1], [2], [3]]))
        env = run("[iu,il,us,ls]=cusum([2 2 2],5,0,0,1)")
        self.assertEqual(arr(env, "iu").tolist(), [[3.0]])
        # Gholam: tdev مقیاس را می‌سازد: k=1 و حد 10 با
        # x چهارتایی U را 3 و 6 و 9 و 12 می‌کند، نقض در 4.
        env = run("[iu,il,us,ls]=cusum([4 4 4 4],5,1,0,2)")
        self.assertTrue(np.allclose(arr(env, "us"),
                                    [[3, 6, 9, 12]]))
        self.assertEqual(arr(env, "iu").tolist(), [[4.0]])

    def test_errors(self):
        for src in ("[iu,il]=cusum([1 2;3 4])",
                    "[iu,il]=cusum([1 2],-1)",
                    "[iu,il]=cusum([1 2],5,-1,0,1)",
                    "[iu,il]=cusum([1 2],5,1,0,-1)",
                    "[iu,il]=cusum([1 2],'bogus')",
                    "[iu,il]=cusum([1 2],5,1,0,1,9)",
                    "[iu,il]=cusum([])"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
