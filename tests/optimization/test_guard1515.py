#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1515 guard: particleswarm documented forms.

Before: unbounded particleswarm(fun,nvars) hard-errored demanding
finite bounds; InitialSwarmSpan/InitialPoints were rejected by
optimoptions and the solver; rng(seed) was ignored (fixed seed 0);
InertiaRange/weights/MaxStallIterations/ObjectiveLimit/MaxTime
rejected or stripped.  Witness: scout probes of step 1515 lane 2
plus the analytic optima below (sphere shifted to [3 3], f=0).
Implementation: ext/phase/ext_phase285_particleswarm.py,
ext/compat/ext_compat1124.py, ext/compat/ext_compat1152.py.
"""
import unittest

import numpy as np

import mr


def flat(src, var="y"):
    v = mr.run_source(src).env[var]
    return np.asarray(v, dtype=float).ravel()


class TestParticleswarm1515(unittest.TestCase):
    def test_unbounded_primary_syntax(self):
        y = flat("rng(1); [x,f,e]=particleswarm("
                 "@(x)sum((x-3).^2),2); y=[f e x];")
        self.assertLess(y[0], 1.0)          # was hard error
        self.assertTrue(np.allclose(y[2:], [3, 3], atol=1))

    def test_empty_and_inf_bounds_with_span(self):
        y = flat("rng(1); o=optimoptions('particleswarm',"
                 "'InitialSwarmSpan',10,'SwarmSize',20);"
                 " [x,f]=particleswarm(@(x)sum((x-3).^2),2,"
                 "[],[],o); y=f;")
        self.assertLess(y[0], 1e-2)
        y = flat("rng(1); [x,f]=particleswarm("
                 "@(x)sum((x+7).^2),1,-inf,inf,"
                 "struct('InitialSwarmSpan',4,'SwarmSize',20));"
                 " y=[f x];")
        self.assertLess(y[0], 1e-4)
        self.assertAlmostEqual(y[1], -7, delta=0.05)

    def test_one_sided_bound_clips_only_finite_side(self):
        y = flat("rng(1); [x,f]=particleswarm(@(x)sum(x.^2),2,"
                 "[0 0],[inf inf]); y=[f x];")
        self.assertLess(y[0], 1e-6)
        self.assertTrue(np.all(y[1:] >= 0))

    def test_initial_points_warm_start(self):
        # optimum itself seeded: f must be exactly 0 and the
        # funccount exact: swarm 10, 5 iterations -> 10*6
        y = flat("rng(1); o=optimoptions('particleswarm',"
                 "'InitialPoints',[3 3],'SwarmSize',10,"
                 "'MaxIterations',5); [x,f,e,ou]=particleswarm("
                 "@(x)sum((x-3).^2),2,[],[],o);"
                 " y=[f ou.funccount];")
        self.assertEqual(y[0], 0.0)
        self.assertEqual(y[1], 60)

    def test_rng_stream_drives_swarm(self):
        y = flat(
            "o=optimoptions('particleswarm','SwarmSize',10,"
            "'MaxIterations',5);"
            " rng(1); [x1,f1]=particleswarm(@(x)sum(x.^2),2,"
            "[-5 -5],[5 5],o);"
            " rng(999); [x2,f2]=particleswarm(@(x)sum(x.^2),2,"
            "[-5 -5],[5 5],o);"
            " rng(1); [x3,f3]=particleswarm(@(x)sum(x.^2),2,"
            "[-5 -5],[5 5],o); y=[f1 f2 f3];")
        self.assertNotEqual(y[0], y[1])   # rng was ignored
        self.assertEqual(y[0], y[2])      # same seed reproduces

    def test_objective_limit_exitflag(self):
        y = flat("rng(1); o=optimoptions('particleswarm',"
                 "'ObjectiveLimit',1,'SwarmSize',10);"
                 " [x,f,e]=particleswarm(@(x)sum(x.^2),2,"
                 "[-5 -5],[5 5],o); y=[f e];")
        self.assertLessEqual(y[0], 1)
        self.assertEqual(y[1], -3)

    def test_tuning_options_accepted_and_honoured(self):
        y = flat("rng(1); o=optimoptions('particleswarm',"
                 "'InertiaRange',[0.1 1.1],"
                 "'SelfAdjustmentWeight',1.49,"
                 "'SocialAdjustmentWeight',1.49,"
                 "'MaxStallIterations',5,'SwarmSize',10);"
                 " [x,f,e]=particleswarm(@(x)sum(x.^2),2,"
                 "[-5 -5],[5 5],o); y=[f e];")
        self.assertLess(y[0], 1)
        self.assertEqual(y[1], 1)         # stall exit

    def test_bad_span_and_points_error(self):
        for src in (
                "particleswarm(@(x)sum(x.^2),2,[],[],"
                "struct('InitialSwarmSpan',-1));",
                "particleswarm(@(x)sum(x.^2),2,[],[],"
                "struct('InitialPoints',[1 2 3]));",
                "optimoptions('particleswarm',"
                "'InitialSwarmSpan',0);"):
            with self.assertRaises(Exception, msg=src):
                mr.run_source(src)


if __name__ == "__main__":
    unittest.main()
