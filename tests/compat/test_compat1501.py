#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1501 guard: xlabel/ylabel/title name-value pairs.

Witness: corpus48 Lec_5.m line 14 xlabel('Time','FontSize',10)
died with "xlabel wants one string". Name-value text properties
are the documented MATLAB form and near-universal in real
scripts; a string-scalar label xlabel("Time") also died.
"""
import unittest

import mr
from mr import EvalError


def run(src):
    return mr.run_source(src)


P = "plot([1 2],[3 4]);"


class Test1501(unittest.TestCase):
    def test_fontsize_pairs(self):
        # Gholam: دقیقاً الگوی Lec_5.
        run(P + "xlabel('Time','FontSize',10);"
                "ylabel('Waves','FontSize',10);"
                "title('Waveview','FontSize',8);")

    def test_string_scalar_label_and_name(self):
        run(P + 'xlabel("Time","FontSize",10);')

    def test_more_props(self):
        run(P + "title('T','FontWeight','bold','Color',[1 0 0],"
                "'Interpreter','latex');")

    def test_unknown_prop_errors(self):
        with self.assertRaises(EvalError):
            run(P + "xlabel('T','Bogus',1);")

    def test_odd_pairs_error(self):
        with self.assertRaises(EvalError):
            run(P + "xlabel('T','FontSize');")

    def test_bad_fontsize_errors(self):
        with self.assertRaises(Exception):
            run(P + "xlabel('T','FontSize',-3);")


if __name__ == "__main__":
    unittest.main()
