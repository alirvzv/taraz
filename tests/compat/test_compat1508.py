#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1508 guard: bare (no-paren) constructors, pin debt paid.

Witness: 7 expectedFailure pins across compat
521/525/545/549/553/557/589 all died the same way --
``f=rffilter`` raised undefined-variable while
``rffilter()`` already returned the documented default
(FilterOrder 3).  MATLAB calls a zero-input constructor by
bare name (house precedent: mamfis/dipole/trackingKF bare
forms pass since compat413/465/517).  The 8 constructors
are now on the bare-name allowlist in mr.py var evaluation;
the 7 pins are unpinned in the same step.  Expected values
are the documented constructor defaults already asserted
by the parenthesised forms in those suites.
"""
import unittest

import mr


def env(src):
    return mr.run_source(src).env


class Test1508(unittest.TestCase):
    def test_bare_defaults_match_paren_defaults(self):
        e = env("a=rffilter;o1=a.FilterOrder;"
                "b=regARIMA;o2=b.P;"
                "c=rigidBodyTree;o3=c.NumBodies;"
                "d=poseGraph;o4=d.NumNodes;"
                "g=lidarSLAM;o5=g.MapResolution;"
                "h=insEKF;o6=numel(h.State);"
                "k=uavScenario;o7=k.CurrentTime;"
                "p=Portfolio;o8=class(p);")
        self.assertEqual(e["o1"][0, 0], 3)      # rffilter default order
        self.assertEqual(e["o2"][0, 0], 0)      # regARIMA default P
        self.assertEqual(e["o3"][0, 0], 0.0)    # empty rigidBodyTree
        self.assertEqual(e["o4"][0, 0], 1.0)    # poseGraph starts 1 node
        self.assertEqual(e["o5"][0, 0], 20.0)   # lidarSLAM resolution
        self.assertEqual(e["o6"][0, 0], 13)     # insEKF state size
        self.assertEqual(e["o7"][0, 0], 0)      # uavScenario clock
        self.assertEqual(e["o8"], "Portfolio")

    def test_bare_equals_paren(self):
        e = env("a=rffilter;b=rffilter();"
                "x=a.FilterOrder;y=b.FilterOrder;")
        self.assertEqual(e["x"][0, 0], e["y"][0, 0])

    def test_variable_shadows_bare_constructor(self):
        e = env("rffilter=7;o=rffilter;")
        self.assertEqual(e["o"][0, 0], 7)

    def test_bare_non_constructor_still_errors(self):
        # sin needs an input; bare name must not silently call it
        with self.assertRaises(Exception):
            env("x=sin;")


if __name__ == "__main__":
    unittest.main()
