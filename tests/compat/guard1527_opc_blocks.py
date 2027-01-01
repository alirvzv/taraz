#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1527 guard (lane 1): the two red compat bugs of 1525.

Before: M.Blocks.a.Value=-3 errored as opc.ua.QualityID
read-only Value (ext_compat733 is_quality matched any struct
with Value+Name, including control realp), and
resample(opc.hda.Data, vector timestamps) errored numeric-only
(ext_compat1119 call_named handler claimed the nonuniform form
and never delegated non-numeric x to ext_compat733).

Oracles: documented genmat example (M.Blocks.a.Value=-3,
double(M)=[1 0;0 -9] for [1 a+b;0 a*b]) and the Industrial
Communication Toolbox resample contract on opc.hda.Data,
triangle wave at 0/5/10 s of the 60 s period.
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


class TestBlocksValueAssign(unittest.TestCase):
    def test_realp_value_assign(self):
        # غلام: صورت کمینهٔ باگ؛ realp نباید QualityID دیده شود.
        e = run("a=realp('a',-1); a.Value=-3; s=a.Value;")
        np.testing.assert_allclose(e["s"], [[-3.0]])

    def test_blocks_value_assign_recomputes(self):
        e = run("a=realp('a',-1); b=realp('b',3);"
                " M=genmat(a+b); M.Blocks.a.Value=-3;"
                " s=getValue(M);")
        np.testing.assert_allclose(e["s"], [[0.0]])

    def test_documented_genmat_example(self):
        e = run("a=realp('a',-1); b=realp('b',3);"
                " M=vertcat(horzcat(1,a+b),horzcat(0,a*b));"
                " M.Blocks.a.Value=-3; s=getValue(M);")
        np.testing.assert_allclose(e["s"], [[1.0, 0.0],
                                            [0.0, -9.0]])

    def test_qualityid_value_still_readonly(self):
        # غلام: گارد واقعی QualityID سر جایش ماند.
        with self.assertRaises(Exception):
            run("opcreset; ua=opcua('localhost',53530);"
                " connect(ua);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " [v,t,q]=readValue(ua,n); q.Value=1; s=1;")
        e = run("opcreset; ua=opcua('localhost',53530);"
                " connect(ua);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " [v,t,q]=readValue(ua,n); s=class(q);")
        self.assertEqual(e["s"], "opc.ua.QualityID")


class TestOpcResample(unittest.TestCase):
    def test_resample_data_vector_timestamps(self):
        e = run("opcreset; h=opchda('localhost','X');"
                " connect(h);"
                " d=readRaw(h,{'Triangle Waves.Real8'},"
                "739000,739000+10/86400);"
                " r=resample(d,739000+[0 5 10]/86400);"
                " s=r.Value'; c=class(r);")
        np.testing.assert_allclose(
            e["s"], [[-1.0, -2.0 / 3.0, -1.0 / 3.0]],
            atol=2e-6)
        self.assertEqual(e["c"], "opc.hda.Data")

    def test_resample_data_method_form(self):
        e = run("opcreset; h=opchda('localhost','X');"
                " connect(h);"
                " d=readRaw(h,{'Triangle Waves.Real8'},"
                "739000,739000+10/86400);"
                " r=d.resample(739000+[0 10]/86400);"
                " s=r.Value';")
        np.testing.assert_allclose(
            e["s"], [[-1.0, -1.0 / 3.0]], atol=2e-6)

    def test_numeric_nonuniform_resample_unchanged(self):
        # غلام: مسیر عددی ext_compat1119 دست نخورد.
        e = run("x=[0 1 0]; tx=[0 1 2];"
                " [y,ty]=resample(x,tx); s=[y ty];")
        np.testing.assert_allclose(
            e["s"], [[0.0, 1.0, 0.0, 0.0, 1.0, 2.0]])


if __name__ == "__main__":
    unittest.main()
