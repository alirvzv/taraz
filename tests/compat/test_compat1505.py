#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1505 guard: filter-analysis plots are real figure
objects (freqz magnitude+phase panels, impz, zplane), title(ax)
works, exportgraphics(gcf, 'x.png') writes a PNG, and a
';'-suppressed bare call keeps nargout == 0 under script echo.

Witness: corpus48 FIR fir_filter_design.m died at line 63
set(findall(gcf,'Type','line'),'LineWidth',2) with the
control-system set error: freqz drew loose ASCII (and under
CLI echo requested one output, so it returned h and drew
nothing), findall saw no lines, title(ax,...) and zplane and
PNG export did not exist. The script now exits 0 and writes
its six PNGs.
"""
import os
import struct
import tempfile
import unittest

import mr


class Test1505(unittest.TestCase):
    def test_freqz_panels_are_findable_lines(self):
        # echo_results=True is the CLI script path that broke
        r = mr.run_source(
            "figure('Name','x'); freqz([1 1],[1 0]);"
            "h = findall(gcf,'Type','line'); n = numel(h);"
            "set(h,'LineWidth',2); w = get(h(1),'LineWidth');"
            "ax = findall(gcf,'Type','axes'); m = numel(ax);"
            "t1 = get(get(ax(1),'Title'),'String');"
            "t2 = get(get(ax(2),'Title'),'String');",
            echo_results=True)
        self.assertEqual(float(r.env["n"][0, 0]), 2)
        self.assertEqual(float(r.env["m"][0, 0]), 2)
        self.assertEqual(float(r.env["w"][0, 0]), 2)
        self.assertIn("Magnitude", r.env["t1"])
        self.assertIn("Phase", r.env["t2"])

    def test_title_on_axes_handle(self):
        r = mr.run_source(
            "freqz([1 1],[1 0]);"
            "ax = findall(gcf,'Type','axes');"
            "title(ax(1),'Low - Magnitude');"
            "t = get(get(ax(1),'Title'),'String');")
        self.assertEqual(r.env["t"], "Low - Magnitude")

    def test_zplane_and_impz_register_series(self):
        r = mr.run_source(
            "figure; zplane([1 1],[1 0]);"
            "n1 = numel(findall(gcf,'Type','line'));"
            "figure; impz([1 1],[1 0]);"
            "n2 = numel(findall(gcf,'Type','line'));"
            "figure; zplane([-1; 1],[0; 0.5]);"
            "n3 = numel(findall(gcf,'Type','line'));")
        self.assertEqual(float(r.env["n1"][0, 0]), 3)
        self.assertEqual(float(r.env["n2"][0, 0]), 1)
        self.assertEqual(float(r.env["n3"][0, 0]), 3)

    def test_exportgraphics_png(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "fig.png")
            mr.run_source(
                "freqz([1 1],[1 0]);"
                f"exportgraphics(gcf,'{path}');")
            with open(path, "rb") as fh:
                data = fh.read()
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
        width, height = struct.unpack(">II", data[16:24])
        self.assertEqual((width, height), (800, 500))
        self.assertGreater(len(data), 1000)

    def test_suppressed_call_keeps_ans_and_zero_nargout(self):
        r = mr.run_source(
            "x = 5; sin(1); a = ans;",
            echo_results=True)
        self.assertAlmostEqual(float(r.env["a"][0, 0]),
                               0.8414709848078965, places=12)


if __name__ == "__main__":
    unittest.main()
