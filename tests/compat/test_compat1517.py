#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1517 guard: tiledlayout/nexttile (documented MATLAB
tiled chart layout, undefined before this step -- witness:
``t = tiledlayout(2,2)`` died undefined-function and bare
``nexttile`` undefined-variable).

Documented semantics covered: fixed m-by-n grid, 'flow' /
'vertical' / 'horizontal' arrangements, TileSpacing/Padding/
TileIndexing name-values with validation, nexttile advance /
nexttile(k) jump / nexttile([r c]) span, axes handle return,
layout title/xlabel/ylabel via title(t,...) etc., property
read/write on the handle, and side-by-side ASCII rendering
with empty tiles blank.  Flow column count (2) and the
fixed-grid-full error are house choices where MATLAB is
figure-size dependent / unverified live; they are pinned
here as behaviour, not claimed as MATLAB-verbatim.
"""
import math
import os
import tempfile
import unittest

import mr


def run(src):
    return mr.run_source(src)


def out(src):
    return run(src).output


def line_with(lines, *words):
    return [i for i, line in enumerate(lines)
            if all(w in line for w in words)]


class Test1517Tiledlayout(unittest.TestCase):
    def test_2x2_four_plots_side_by_side(self):
        lines = out(
            "t = tiledlayout(2,2);"
            "nexttile; plot([0 1],[0 1]); title('A');"
            "nexttile; plot([0 1],[1 0]); title('B');"
            "nexttile; plot([0 1],[0 2]); title('C');"
            "ax = nexttile; plot([0 1],[2 0]); title(ax,'D');")
        self.assertTrue(line_with(lines, "A", "B"))
        self.assertTrue(line_with(lines, "C", "D"))
        self.assertLess(line_with(lines, "A", "B")[0],
                        line_with(lines, "C", "D")[0])
        self.assertEqual(
            sum(line.count("+---") for line in lines), 4)

    def test_nexttile_jump_overwrites_and_same_handle(self):
        r = run(
            "t = tiledlayout(1,2);"
            "ax1 = nexttile; plot(1:3); title('old');"
            "ax2 = nexttile(1); plot(3:-1:1); title('new');"
            "nexttile(2); plot([2 2]); title('two');")
        text = "\n".join(r.output)
        self.assertNotIn("old", text)
        self.assertTrue(line_with(r.output, "new", "two"))
        self.assertEqual(r.env["ax1"].tolist(),
                         r.env["ax2"].tolist())

    def test_span_wide_tile(self):
        lines = out(
            "t = tiledlayout(2,2);"
            "nexttile([1 2]); plot(1:3); title('wide');"
            "nexttile; plot(3:-1:1); title('L');"
            "nexttile; plot([1 2]); title('R');")
        self.assertTrue(line_with(lines, "wide"))
        self.assertTrue(line_with(lines, "L", "R"))
        # the spanning panel's axis line is roughly twice a
        # single tile's (24 dashes), not one tile wide
        dash = [len(line) - len(line.lstrip(" +"))
                for line in lines if "+---" in line]
        self.assertTrue(any(
            line.count("-") >= 40 for line in lines
            if "+---" in line), dash)

    def test_span_tall_tile_and_at_tile(self):
        lines = out(
            "t = tiledlayout(2,2);"
            "nexttile(1, [2 1]); plot(1:3); title('tall');"
            "nexttile; plot(3:-1:1); title('top');"
            "nexttile; plot([1 2]); title('bot');")
        self.assertTrue(line_with(lines, "tall", "top"))
        self.assertTrue(line_with(lines, "bot"))
        self.assertNotIn("(empty)", "\n".join(lines))

    def test_flow_vertical_horizontal(self):
        flow = out(
            "tiledlayout('flow');"
            "nexttile; plot(1:3); title('f1');"
            "nexttile; plot(3:-1:1); title('f2');"
            "nexttile; plot([1 2]); title('f3');"
            "nexttile; plot([2 1]); title('f4');")
        self.assertTrue(line_with(flow, "f1", "f2"))
        self.assertTrue(line_with(flow, "f3", "f4"))

        vert = out(
            "tiledlayout('vertical');"
            "nexttile; plot(1:3); title('v1');"
            "nexttile; plot(3:-1:1); title('v2');")
        self.assertFalse(line_with(vert, "v1", "v2"))
        self.assertLess(line_with(vert, "v1")[0],
                        line_with(vert, "v2")[0])

        horiz = out(
            "tiledlayout('horizontal');"
            "nexttile; plot(1:3); title('h1');"
            "nexttile; plot(3:-1:1); title('h2');")
        self.assertTrue(line_with(horiz, "h1", "h2"))

    def test_nexttile_without_layout_creates_flow(self):
        lines = out(
            "nexttile; plot(1:3); title('n1');"
            "nexttile; plot(3:-1:1); title('n2');")
        self.assertTrue(line_with(lines, "n1", "n2"))

    def test_columnmajor_indexing(self):
        lines = out(
            "t = tiledlayout(2,2,'TileIndexing','columnmajor');"
            "nexttile; plot(1:3); title('T1');"
            "nexttile; plot(3:-1:1); title('T2');")
        # tile 2 sits below tile 1, not beside it
        self.assertFalse(line_with(lines, "T1", "T2"))
        self.assertLess(line_with(lines, "T1")[0],
                        line_with(lines, "T2")[0])

    def test_layout_labels_and_properties(self):
        r = run(
            "t = tiledlayout(2,2,'TileSpacing','compact',"
            "'Padding','none');"
            "nexttile; plot(1:3); nexttile; plot(3:-1:1);"
            "title(t,'All'); xlabel(t,'Xall');"
            "ylabel(t,'Yall');"
            "s = t.TileSpacing; p = t.Padding; g = t.GridSize;"
            "t.TileSpacing = 'tight'; s2 = t.TileSpacing;")
        self.assertEqual(r.output[0], "All")
        self.assertIn("Xall", r.output[-1])
        self.assertTrue(any(line.startswith("Y ")
                            for line in r.output))
        self.assertEqual(r.env["s"], "compact")
        self.assertEqual(r.env["p"], "none")
        self.assertEqual(r.env["g"].tolist(), [[2.0, 2.0]])
        self.assertEqual(r.env["s2"], "tight")

    def test_tilespacing_narrows_gutter(self):
        widths = {}
        for spacing in ("loose", "compact", "none"):
            lines = out(
                f"t = tiledlayout(1,2,'TileSpacing',"
                f"'{spacing}');"
                "nexttile; plot(1:3); title('A');"
                "nexttile; plot(3:-1:1); title('B');")
            widths[spacing] = max(len(line) for line in lines)
        self.assertGreater(widths["loose"], widths["compact"])
        self.assertGreater(widths["compact"], widths["none"])

    def test_gridsize_unbounded_modes(self):
        r = run("t = tiledlayout('flow'); g = t.GridSize;"
                "t = tiledlayout('vertical'); g2 = t.GridSize;"
                "t = tiledlayout('horizontal');"
                "g3 = t.GridSize;")
        g, g2, g3 = (r.env[k].ravel().tolist()
                     for k in ("g", "g2", "g3"))
        self.assertTrue(all(math.isnan(v) for v in g))
        self.assertTrue(math.isnan(g2[0]) and g2[1] == 1)
        self.assertTrue(g3[0] == 1 and math.isnan(g3[1]))

    def test_parent_and_layout_handle_forms(self):
        lines = out(
            "f = figure; t = tiledlayout(f,1,2);"
            "nexttile(t); plot(1:3); title('p1');"
            "nexttile(t,2); plot(3:-1:1); title('p2');")
        self.assertTrue(line_with(lines, "p1", "p2"))

    def test_1x1_layout_replot_replaces_not_flushes(self):
        lines = out(
            "t = tiledlayout(1,1); nexttile;"
            "plot(1:3); title('first');"
            "plot(3:-1:1); title('second');")
        text = "\n".join(lines)
        self.assertIn("second", text)
        self.assertNotIn("first", text)

    def test_empty_tiles_blank(self):
        lines = out(
            "t = tiledlayout(2,2);"
            "nexttile(4); plot(1:3); title('four');")
        self.assertIn("(empty)", "\n".join(lines))
        self.assertTrue(line_with(lines, "four"))

    def test_shadowing_variable_wins(self):
        r = run("tiledlayout = 5; x = tiledlayout + 1;"
                "nexttile = 7; y = nexttile * 2;")
        self.assertEqual(r.env["x"].tolist(), [[6.0]])
        self.assertEqual(r.env["y"].tolist(), [[14.0]])

    def test_exist_and_help(self):
        r = run("a = exist('tiledlayout');"
                "b = exist('nexttile');")
        self.assertEqual(r.env["a"].tolist(), [[5.0]])
        self.assertEqual(r.env["b"].tolist(), [[5.0]])
        self.assertIn("tiledlayout(m, n)",
                      "\n".join(out("help tiledlayout")))
        self.assertIn("nexttile(k)",
                      "\n".join(out("help nexttile")))

    def test_svg_span_and_layout_labels(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "f.svg")
            run("t = tiledlayout(2,2);"
                "nexttile([1 2]); plot(1:3); title('wide');"
                "nexttile; plot(3:-1:1);"
                "nexttile; plot([1 2]);"
                "title(t,'All'); xlabel(t,'Xall');"
                "ylabel(t,'Yall');"
                f"saveas(gcf,'{path}')")
            with open(path, encoding="utf-8") as fh:
                svg = fh.read()
        self.assertIn("wide", svg)
        self.assertIn("Xall", svg)
        self.assertIn("Yall", svg)
        # spanning panel is 2 tiles wide: 800, not 400
        self.assertIn('width="800"', svg)

    def test_errors(self):
        for src in (
                "t = tiledlayout(2,2,'TileSpacing','bogus')",
                "t = tiledlayout(2,2,'Padding','wide')",
                "t = tiledlayout(2,2,'TileIndexing','diagonal')",
                "t = tiledlayout(2,2,'Bogus','compact')",
                "t = tiledlayout(2,2,'TileSpacing')",
                "t = tiledlayout(0,2)",
                "t = tiledlayout(2.5,2)",
                "t = tiledlayout('sideways')",
                "t = tiledlayout(2)",
                "t = tiledlayout(1,1); nexttile; plot(1:3);"
                "nexttile",
                "t = tiledlayout(2,2); nexttile(5)",
                "t = tiledlayout(2,2); nexttile(0)",
                "t = tiledlayout(2,2); nexttile([3 1])",
                "t = tiledlayout(2,2); nexttile([1 2]);"
                "nexttile([1 2]); nexttile([1 2])",
                "t = tiledlayout('vertical'); nexttile([1 2])",
                "t = tiledlayout(2,2); t.TileSpacing='bogus'",
                "t = tiledlayout(2,2); t.GridSize=[3 3]",
                "t = tiledlayout(2,2); title(t, 3)",
        ):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
