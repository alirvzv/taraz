#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1502 guard: line name-value pairs in the core plot parser.

Witness: corpus48 butterworth project.m line 88
semilogx(w, abs(H), "LineWidth", 2, "Color", [0 0 1]) died with
a raw "string is not a number" leak; the char form died as an
invalid line style. plot's ext layer stripped pairs, but
semilogx/semilogy/loglog share core _plot_series, which did not.
"""
import unittest

import mr
from mr import EvalError


def run(src):
    return mr.run_source(src)


class Test1502(unittest.TestCase):
    def test_semilogx_string_pairs(self):
        # Gholam: دقیقاً الگوی butterworth.
        run('semilogx([1 10 100],[1 2 3],"LineWidth",2,'
            '"Color",[0 0 1]);')

    def test_semilogx_char_pairs_and_style(self):
        run("semilogx([1 10 100],[1 2 3],'r--','LineWidth',2,"
            "'MarkerSize',7);")
        run("loglog([1 10],[1 2],'DisplayName','a');")
        run("semilogy([1 2],[10 100],'LineStyle','--');")

    def test_string_style(self):
        run('plot([1 2],[3 4],"r--");')

    def test_bad_values_error(self):
        with self.assertRaises(Exception):
            run("semilogx([1 10],[1 2],'LineWidth',-1);")
        with self.assertRaises(EvalError):
            run("semilogx([1 10],[1 2],'Color',[2 0 0]);")
        with self.assertRaises(EvalError):
            run("semilogx([1 10],[1 2],'LineWidth');")

    def test_plain_plot_unchanged(self):
        run("plot([1 2],[3 4],'r--'); plot([1 2],[3 4]);"
            "plot([1 2;3 4]);")


if __name__ == "__main__":
    unittest.main()
