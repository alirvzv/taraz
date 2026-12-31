#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1324 guard: computational geometry vertical pass (Lane 2).

Runs the differential suite in fuzz/vertical1324.py (documented
MATLAB semantics + analytic/scipy oracles; Octave absent on this
boot) and pins the five fuzz1314 defect classes it closed:
polybuffer 'points'/'lines' forms, JointType/MiterLimit,
edgeAttachments(TR,startID,endID), custom 'Distance' handles in
knnsearch/rangesearch/createns, and voronoin Qhull options.
See notes/geometry/vertical1324-fa.md.
"""
import importlib.util
import unittest

import numpy as np

import mr


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


class TestGeometryVertical1324(unittest.TestCase):
    def test_differential_suite(self):
        root = _os.path.dirname(_os.path.dirname(
            _os.path.dirname(_os.path.abspath(__file__))))
        spec = importlib.util.spec_from_file_location(
            "vertical1324", _os.path.join(root, "fuzz",
                                          "vertical1324.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertGreaterEqual(mod.CASES, 300)
        self.assertEqual(mod.MISMATCHES, [],
                         "\n".join(str(m)
                                   for m in mod.MISMATCHES[:10]))
        self.assertEqual(sum(mod.GREEN.values()), mod.CASES)

    def test_polybuffer_points_and_lines(self):
        np.testing.assert_allclose(
            run("pg=polybuffer([0 0],'points',1);"
                " y=[area(pg) numregions(pg)];").ravel(),
            [np.pi, 1], rtol=2e-3)
        np.testing.assert_allclose(
            run("pg=polybuffer([0 0;1 0],'lines',0.5);"
                " y=area(pg);").ravel(),
            [1 + np.pi / 4], rtol=3e-3)
        # overlapping disks merge into one region
        np.testing.assert_allclose(
            run("pg=polybuffer([0 0;1 0],'points',1);"
                " y=numregions(pg);").ravel(), [1])

    def test_polybuffer_joint_type(self):
        rect = "polyshape([0 2 2 0],[0 0 1 1])"
        for jt in ("miter", "square"):
            np.testing.assert_allclose(
                run(f"pg=polybuffer({rect},0.5,"
                    f"'JointType','{jt}'); y=area(pg);").ravel(),
                [6.0], atol=1e-9)
        np.testing.assert_allclose(
            run(f"pg=polybuffer({rect},0.5,'JointType','round');"
                " y=area(pg);").ravel(),
            [6 - (4 - np.pi) * 0.25], rtol=3e-3)

    def test_edge_attachments_start_end(self):
        got = run("dt=delaunayTriangulation("
                  "[0 0;1 0;0 1;1 1;0.5 0.5]);"
                  " e=edgeAttachments(dt,1,5);"
                  " y=[numel(e) numel(e{1})];")
        np.testing.assert_allclose(got.ravel(), [1, 2])

    def test_custom_distance_handle(self):
        handle = "@(XI,XJ) sum(abs(XJ-XI),2)"
        np.testing.assert_allclose(
            run(f"[idx,dd]=knnsearch([0 0;1 0;0 1],[0.1 0.1],"
                f"'Distance',{handle}); y=[idx dd];").ravel(),
            [1, 0.2], atol=1e-12)
        np.testing.assert_allclose(
            run(f"ns=createns([0 0;1 0;0 1],'Distance',{handle});"
                " [idx,dd]=knnsearch(ns,[0.1 0.1]);"
                " y=[idx dd];").ravel(),
            [1, 0.2], atol=1e-12)

    def test_voronoin_options(self):
        np.testing.assert_allclose(
            run("[V,C]=voronoin([0 0;1 0;0 1;1 1;0.5 0.5],"
                "{'Qbb','Qc','Qz'}); y=[size(V,1) numel(C)];"
                ).ravel(),
            [5, 5])


if __name__ == "__main__":
    unittest.main()
