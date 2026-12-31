#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 358 guard: table/categorical family.

Witness: fuzz358_scratch.py -- seeds 358358/2718/42 vs independent
Python arithmetic and the documented MathWorks contract; 5342
mismatches / 21617 elements before ext_fuzz358, 2678 / 21617 after
(4 missing documented names added there, 2664 elements).  Remaining
mismatches are the catalogued core defects D1..D9 in fuzz358-fa.md,
pinned below as expectedFailure.

Step 361 update: ext_compat361 closed D1..D9 (fuzz witness
2678/21617 -> 42/21617); the expectedFailure pins below are now
plain tests.  One pin changed substance: D5 used
grouptransform(T,'G','mean','X'), but 'mean' is not a documented
grouptransform method (it is a groupsummary method; documented
grouptransform methods are 'zscore','norm','meancenter','rescale',
'meanfill','linearfill' or a function handle) -- that claim was
rejected with evidence, the pin now uses @mean and asserts 'mean'
raises.  The 42 residual fuzz elements are exactly that rejected
case (14 elements x 3 seeds).
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def val(src, var="x"):
    return np.asarray(env(src)[var], dtype=float)


class TestTableCatGreen358(unittest.TestCase):
    def test_cell2table(self):
        t = env("x=cell2table({1,'a',true;2,'b',false},"
                "'VariableNames',{'A','C','L'});")["x"]
        self.assertEqual(t.names, ["A", "C", "L"])
        self.assertEqual(t.cols[0].ravel().tolist(), [1.0, 2.0])
        self.assertEqual(t.cols[1].data, [["a"], ["b"]])
        self.assertEqual(t.cols[2].ravel().tolist(), [True, False])
        t = env("x=cell2table({1,'a';2,'b'},"
                "'RowNames',{'r1','r2'});")["x"]
        self.assertEqual(t.names, ["Var1", "Var2"])
        self.assertEqual(t.rownames, ["r1", "r2"])
        with self.assertRaises(mr.EvalError):
            env("x=cell2table([1 2;3 4]);")
        with self.assertRaises(mr.EvalError):
            env("x=cell2table({1,2;3,4},'VariableNames',{'A','A'});")

    def test_table2cell(self):
        c = env("T=table([1;2],{'a';'b'},[true;false],"
                "'VariableNames',{'A','C','L'});"
                "x=table2cell(T);")["x"]
        self.assertEqual(c.shape, (2, 3))
        self.assertEqual(c.data[0][0].ravel().tolist(), [1.0])
        self.assertEqual(c.data[1][1], "b")
        self.assertEqual(c.data[0][2].ravel().tolist(), [True])
        c = env("T=table(categorical({'b';'a'}),[1;2]);"
                "x=table2cell(T);")["x"]
        self.assertEqual(c.data[0][0].data, [["b"]])
        self.assertEqual(c.data[0][0].cats, ("a", "b"))
        with self.assertRaises(mr.EvalError):
            env("x=table2cell([1 2;3 4]);")

    def test_iscategory_isprotected(self):
        e = env("c=categorical({'b';'a'});"
                "x=iscategory(c,{'a','z'});y=isprotected(c);")
        self.assertEqual(np.asarray(e["x"]).ravel().tolist(),
                         [True, False])
        self.assertFalse(np.asarray(e["y"]).ravel()[0])
        e = env("c=categorical({'b';'a'},'Ordinal',true);"
                "x=isprotected(c);")
        self.assertTrue(np.asarray(e["x"]).ravel()[0])
        with self.assertRaises(mr.EvalError):
            env("x=iscategory([1;2],'a');")
        with self.assertRaises(mr.EvalError):
            env("x=isprotected([1;2]);")

    def test_existing_family_spot(self):
        t = env("T=table([1;1;2],[10;20;30],'VariableNames',"
                "{'G','X'});x=groupsummary(T,'G','mean','X');")["x"]
        self.assertEqual(t.cols[2].ravel().tolist(), [15.0, 30.0])
        self.assertEqual(
            val("c=categorical({'b';'a';'b'});x=countcats(c);")
            .ravel().tolist(), [1.0, 2.0])
        t = env("A=table([1;2],[10;20],'VariableNames',{'K','X'});"
                "B=table([2;1],[30;40],'VariableNames',{'K','Y'});"
                "[x,ib]=join(A,B);")["x"]
        self.assertEqual(t.cols[2].ravel().tolist(), [40.0, 30.0])


class TestTableCatDefects358(unittest.TestCase):
    def test_d1_constructor_contract(self):
        with self.assertRaises(mr.EvalError):
            env("x=table([1;2],[3;4],'VariableNames',{'A','A'});")
        with self.assertRaises(mr.EvalError):
            env("x=table([1;2],3);")
        t = env("x=array2table([1 2;3 4],'VariableNames',"
                "{'A','B'},'RowNames',{'r1','r2'});")["x"]
        self.assertEqual(t.rownames, ["r1", "r2"])

    def test_d2_height_width_properties(self):
        self.assertEqual(val("x=height([1 2;3 4]);")[0, 0], 2)
        self.assertEqual(val("x=width('abc');")[0, 0], 3)
        e = env("T=table([1;2]);x=T.Properties.VariableUnits;")
        self.assertEqual(e["x"].data, [])

    def test_d3_summary(self):
        self.assertEqual(
            val("T=table([3;1;2]);s=summary(T);x=s.Var1.Min;")[0, 0],
            1)
        e = env("c=categorical({'b';'a';'b'});s=summary(c);"
                "x=s.Counts;")
        self.assertEqual(np.asarray(e["x"]).ravel().tolist(),
                         [1.0, 2.0])

    def test_d4_joins(self):
        t = env("A=table([1;2;3],[10;20;30],'VariableNames',"
                "{'K','X'});B=table([2;3;4],[200;300;400],"
                "'VariableNames',{'K','Y'});x=outerjoin(A,B);")["x"]
        self.assertEqual(t.names,
                         ["K_Tleft", "X", "K_Tright", "Y"])
        t = env("A=table([1;2],[10;20],'VariableNames',{'K','X'});"
                "B=table([2;3],[30;40],'VariableNames',{'K','Y'});"
                "x=outerjoin(A,B,'Type','left','MergeKeys',true);"
                )["x"]
        self.assertEqual(t.height, 2)

    def test_d5_group_gaps(self):
        # step 361: 'mean' is not a documented grouptransform
        # method (rejected claim); @mean is the documented form
        t = env("T=table([1;1;2],[10;20;30],'VariableNames',"
                "{'G','X'});x=grouptransform(T,'G',@mean,'X');"
                )["x"]
        self.assertEqual(t.cols[1].ravel().tolist(),
                         [15.0, 15.0, 30.0])
        with self.assertRaises(mr.EvalError):
            env("T=table([1;1;2],[10;20;30],'VariableNames',"
                "{'G','X'});x=grouptransform(T,'G','mean','X');")
        self.assertEqual(
            val("c=categorical({'b';'a';'b'});x=findgroups(c);")
            .ravel().tolist(), [2.0, 1.0, 2.0])

    def test_d6_categorical_construction(self):
        e = env("c=categorical([10;20;10],[10 20 30]);"
                "x=categories(c);")
        self.assertEqual([r[0] for r in e["x"].data],
                         ["10", "20", "30"])
        e = env("c=categorical({'b';'a'},'Protected',true);"
                "x=isprotected(c);")
        self.assertTrue(np.asarray(e["x"]).ravel()[0])

    def test_d7_categorical_ops(self):
        self.assertEqual(
            val("c=categorical({'b','a';'a','b'});x=countcats(c);")
            .tolist(), [[1.0, 1.0], [1.0, 1.0]])
        e = env("c=categorical({'b';'a';'c'});"
                "d=addcats(c,'z','Before','b');x=categories(d);")
        self.assertEqual([r[0] for r in e["x"].data],
                         ["a", "z", "b", "c"])

    def test_d8_type_fidelity(self):
        e = env("x=table2array(table([true;false],[true;true]));")
        self.assertEqual(e["x"].dtype, bool)
        e = env("T=table([1;2],{'a';'b'},'VariableNames',"
                "{'A','C'});s=table2struct(T);x=s(1).C;")
        self.assertEqual(e["x"], "a")

    def test_d9_horzcat_duplicate(self):
        with self.assertRaises(mr.EvalError):
            env("T=table([1;2],[3;4],'VariableNames',{'A','B'});"
                "U=table([5;6],'VariableNames',{'A'});V=[T U];")


if __name__ == "__main__":
    unittest.main()
