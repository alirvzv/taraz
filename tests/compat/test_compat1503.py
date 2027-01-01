#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1503 guard: legend string-scalar labels + name-value tail.

Witness: corpus48 butterworth project.m line 93
legend("n = 1", ..., "Cutoff frequency") died after step 1502
let it reach there; legend('a','Location','best') is the other
documented form real scripts use.
"""
import unittest

import mr
from mr import EvalError


def run(src):
    return mr.run_source(src)


P = "plot([1 2],[3 4]); hold on; plot([1 2],[4 3]);"


class Test1503(unittest.TestCase):
    def test_string_labels(self):
        run(P + 'legend("n = 1","n = 2");')

    def test_char_labels_and_off(self):
        run(P + "legend('a','b'); legend('off');")
        run(P + 'legend("off");')

    def test_name_value_tail(self):
        run(P + "legend('a','b','Location','best','FontSize',10);")
        run(P + 'legend("a","b","NumColumns",2);')

    def test_cell_and_string_array_labels(self):
        run(P + "legend({'a','b'});")
        run(P + 'legend(["a" "b"]);')

    def test_unknown_prop_errors(self):
        with self.assertRaises(EvalError):
            run(P + "legend('a','b','Location','best','Bogus',1);")


if __name__ == "__main__":
    unittest.main()
