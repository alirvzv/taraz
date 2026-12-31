#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 361 guard: table/categorical defects D1..D9 (fuzz358-fa.md).

Witness: fuzz358_scratch.py (seeds 358358/2718/42, independent
Python arithmetic + documented MathWorks contract):
2678/21617 mismatched elements before ext_compat361, 42/21617
after.  The residue is one rejected catalogue claim:
grouptransform(T,'G','mean','X') -- 'mean' is not a documented
grouptransform method (documented: 'zscore','norm','meancenter',
'rescale','meanfill','linearfill' or a function handle; 'mean'
belongs to groupsummary).  14 elements x 3 seeds = 42.  The
documented form @mean is pinned below instead.

Expected values here are recomputed in plain Python, not copied
from the implementation.
"""
import math
import os
import statistics
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def col(src, var="x"):
    return np.asarray(env(src)[var], dtype=float).ravel().tolist()


class TestD1Constructor(unittest.TestCase):
    def test_duplicate_names_error(self):
        with self.assertRaises(mr.EvalError):
            env("x=table([1;2],[3;4],'VariableNames',{'A','A'});")
        with self.assertRaises(mr.EvalError):
            env("x=array2table([1 2],'VariableNames',{'A','A'});")
        with self.assertRaises(mr.EvalError):
            env("T=table([1;2]);T.Properties.VariableNames={'A'};"
                "U=addvars(T,[3;4],'NewVariableNames',{'A'});")

    def test_scalar_beside_vector_errors(self):
        with self.assertRaises(mr.EvalError):
            env("x=table(5,[1;2]);")
        with self.assertRaises(mr.EvalError):
            env("x=table([1;2],3);")
        # all-scalar and equal-height still build
        t = env("x=table(5,6);")["x"]
        self.assertEqual((t.height, t.width), (1, 2))

    def test_verbatim_names(self):
        e = env("T=table([1;2],[3;4],'VariableNames',"
                "{'A B','2nd'});x=T.('A B');y=T.('2nd');"
                "n=T.Properties.VariableNames;")
        self.assertEqual(e["x"].ravel().tolist(), [1.0, 2.0])
        self.assertEqual(e["y"].ravel().tolist(), [3.0, 4.0])
        self.assertEqual(e["n"].data, [["A B", "2nd"]])

    def test_array2table_rownames_dimnames(self):
        t = env("x=array2table([1 2;3 4],'RowNames',{'r1','r2'},"
                "'DimensionNames',{'Obs','Vars'});")["x"]
        self.assertEqual(t.rownames, ["r1", "r2"])
        e = env("T=array2table([1 2],'DimensionNames',"
                "{'Obs','Vars'});x=T.Properties.DimensionNames;")
        self.assertEqual(e["x"].data, [["Obs", "Vars"]])

    def test_struct2table_asarray_rownames(self):
        t = env("s=struct('A',[1;2],'B',[3;4]);"
                "x=struct2table(s,'AsArray',true);")["x"]
        self.assertEqual(t.height, 1)
        self.assertEqual(t.cols[0].ravel().tolist(), [1.0, 2.0])
        self.assertEqual(t.cols[0].shape, (2, 1))
        t = env("s=struct('A',{1;2});"
                "x=struct2table(s,'RowNames',{'r1','r2'});")["x"]
        self.assertEqual(t.rownames, ["r1", "r2"])
        with self.assertRaises(mr.EvalError):
            env("s=struct('A',{1;2});"
                "x=struct2table(s,'AsArray',true);")


class TestD2HeightWidthProperties(unittest.TestCase):
    def test_height_width_any_array(self):
        self.assertEqual(col("x=height([1 2;3 4]);"), [2.0])
        self.assertEqual(col("x=width([1 2;3 4]);"), [2.0])
        self.assertEqual(col("x=width('abc');"), [3.0])
        self.assertEqual(col("x=height({'a';'b';'c'});"), [3.0])

    def test_properties_fields(self):
        e = env("T=table([1;2],[3;4],'RowNames',{'a','b'});"
                "p=T.Properties;")
        p = e["p"].data[0][0]
        self.assertEqual(p["Description"], "")
        self.assertEqual(p["VariableDescriptions"].data, [])
        self.assertEqual(p["VariableUnits"].data, [])
        self.assertEqual(p["RowNames"].data, [["a"], ["b"]])
        self.assertEqual(p["DimensionNames"].data,
                         [["Row", "Variables"]])

    def test_properties_write(self):
        e = env("T=table([1;2]);"
                "T.Properties.VariableDescriptions={'metres'};"
                "T.Properties.Description='demo';"
                "x=T.Properties.VariableDescriptions;"
                "y=T.Properties.Description;")
        self.assertEqual(e["x"].data, [["metres"]])
        self.assertEqual(e["y"], "demo")

    def test_head_tail_k_validated(self):
        with self.assertRaises(mr.EvalError):
            env("T=table([1;2]);x=tail(T,1.5);")
        with self.assertRaises(mr.EvalError):
            env("T=table([1;2]);x=head(T,-1);")
        t = env("T=table([1;2;3]);x=tail(T,2);")["x"]
        self.assertEqual(t.cols[0].ravel().tolist(), [2.0, 3.0])


class TestD3Summary(unittest.TestCase):
    def test_table_numeric_stats(self):
        vals = [3.0, 1.0, 2.0, float("nan")]
        e = env("T=table([3;1;2;NaN],'VariableNames',{'A'});"
                "s=summary(T);x=s.A;")
        s = e["x"].data[0][0]
        clean = [v for v in vals if not math.isnan(v)]
        self.assertEqual(s["Min"].item(), min(clean))
        self.assertEqual(s["Max"].item(), max(clean))
        self.assertEqual(s["Median"].item(),
                         statistics.median(clean))
        self.assertAlmostEqual(s["Mean"].item(),
                               statistics.mean(clean))
        self.assertAlmostEqual(s["Std"].item(),
                               statistics.stdev(clean))
        self.assertEqual(s["NumMissing"].item(), 1.0)

    def test_table_categorical_stats(self):
        e = env("T=table(categorical({'b';'a';'b'}),"
                "'VariableNames',{'C'});s=summary(T);x=s.C;")
        s = e["x"].data[0][0]
        self.assertEqual([r[0] for r in s["Categories"].data],
                         ["a", "b"])
        self.assertEqual(np.asarray(s["Counts"]).ravel().tolist(),
                         [1.0, 2.0])

    def test_array_summary(self):
        e = env("s=summary([3;1;2]);")
        s = e["s"].data[0][0]
        self.assertEqual(s["Min"].item(), 1.0)
        self.assertEqual(s["Median"].item(), 2.0)
        self.assertEqual(s["Max"].item(), 3.0)
        e = env("c=categorical({'b';'a';'b'});s=summary(c);")
        s = e["s"].data[0][0]
        self.assertEqual(np.asarray(s["Counts"]).ravel().tolist(),
                         [1.0, 2.0])


class TestD4Joins(unittest.TestCase):
    L = ("L=table([2;1;3],[20;10;30],'VariableNames',{'K','X'});"
         "R=table([3;2;4],[300;200;400],'VariableNames',"
         "{'K','Y'});")

    def test_innerjoin_sorted_and_indices(self):
        e = env(self.L + "[T,il,ir]=innerjoin(L,R);")
        t = e["T"]
        self.assertEqual(t.names, ["K", "X", "Y"])
        # keys 2,3 sorted; left rows 1,3; right rows 2,1
        self.assertEqual(t.cols[0].ravel().tolist(), [2.0, 3.0])
        self.assertEqual(t.cols[1].ravel().tolist(), [20.0, 30.0])
        self.assertEqual(t.cols[2].ravel().tolist(),
                         [200.0, 300.0])
        self.assertEqual(e["il"].ravel().tolist(), [1.0, 3.0])
        self.assertEqual(e["ir"].ravel().tolist(), [2.0, 1.0])

    def test_outerjoin_default_separate_keys(self):
        e = env(self.L + "[T,il,ir]=outerjoin(L,R);")
        t = e["T"]
        self.assertEqual(t.names,
                         ["K_Tleft", "X", "K_Tright", "Y"])
        kl = t.cols[0].ravel().tolist()
        kr = t.cols[2].ravel().tolist()
        self.assertEqual(kl[:3], [1.0, 2.0, 3.0])
        self.assertTrue(math.isnan(kl[3]))
        self.assertTrue(math.isnan(kr[0]))
        self.assertEqual(kr[1:], [2.0, 3.0, 4.0])
        self.assertEqual(e["il"].ravel().tolist(),
                         [2.0, 1.0, 3.0, 0.0])
        self.assertEqual(e["ir"].ravel().tolist(),
                         [0.0, 2.0, 1.0, 3.0])

    def test_outerjoin_type_mergekeys(self):
        t = env(self.L + "T=outerjoin(L,R,'Type','left',"
                "'MergeKeys',true);")["T"]
        self.assertEqual(t.names, ["K", "X", "Y"])
        self.assertEqual(t.cols[0].ravel().tolist(),
                         [1.0, 2.0, 3.0])
        y = t.cols[2].ravel().tolist()
        self.assertTrue(math.isnan(y[0]))
        self.assertEqual(y[1:], [200.0, 300.0])

    def test_left_right_keys_and_clash_suffix(self):
        t = env("L=table([1;2],[10;20],'VariableNames',"
                "{'A','X'});R=table([2;3],[30;40],"
                "'VariableNames',{'B','X'});"
                "T=innerjoin(L,R,'LeftKeys','A','RightKeys','B');"
                )["T"]
        self.assertEqual(t.names,
                         ["A", "X_Tleft", "X_Tright"])
        self.assertEqual(t.cols[0].ravel().tolist(), [2.0])


class TestD5Group(unittest.TestCase):
    def test_grouptransform_table_methods(self):
        t = env("T=table(categorical({'a';'a';'b'}),[1;3;10],"
                "'VariableNames',{'G','X'});"
                "U=grouptransform(T,'G','meancenter','X');")["U"]
        self.assertEqual(t.cols[1].ravel().tolist(),
                         [-1.0, 1.0, 0.0])
        t = env("T=table([1;1;2],[10;20;30],'VariableNames',"
                "{'G','X'});U=grouptransform(T,'G',@mean,'X');"
                )["U"]
        self.assertEqual(t.cols[1].ravel().tolist(),
                         [15.0, 15.0, 30.0])

    def test_grouptransform_mean_rejected(self):
        # documented methods only; 'mean' is groupsummary's
        with self.assertRaises(mr.EvalError):
            env("T=table([1;1;2],[10;20;30],'VariableNames',"
                "{'G','X'});U=grouptransform(T,'G','mean','X');")

    def test_findgroups_categorical_and_table(self):
        e = env("[G,ID]=findgroups(categorical({'b';'a';'b'}));")
        self.assertEqual(e["G"].ravel().tolist(), [2.0, 1.0, 2.0])
        self.assertEqual(e["ID"].data, [["a"], ["b"]])
        e = env("T=table([2;1;2],[5;6;5],'VariableNames',"
                "{'A','B'});[G,TID]=findgroups(T);")
        self.assertEqual(e["G"].ravel().tolist(), [2.0, 1.0, 2.0])
        self.assertEqual(e["TID"].cols[0].ravel().tolist(),
                         [1.0, 2.0])
        self.assertEqual(e["TID"].cols[1].ravel().tolist(),
                         [6.0, 5.0])


class TestD6CategoricalConstruction(unittest.TestCase):
    def test_numeric_valueset_names(self):
        e = env("c=categorical([10;20;10],[10 20 30]);"
                "x=categories(c);y=countcats(c);")
        self.assertEqual([r[0] for r in e["x"].data],
                         ["10", "20", "30"])
        self.assertEqual(e["y"].ravel().tolist(), [2.0, 1.0, 0.0])

    def test_duplicate_catnames_merge(self):
        e = env("c=categorical([1;2;3],[1 2 3],{'x','x','y'});"
                "x=categories(c);y=countcats(c);")
        self.assertEqual([r[0] for r in e["x"].data], ["x", "y"])
        self.assertEqual(e["y"].ravel().tolist(), [2.0, 1.0])

    def test_text_trimmed_and_datetime(self):
        e = env("c=categorical({' a ';'b '});x=categories(c);")
        self.assertEqual([r[0] for r in e["x"].data], ["a", "b"])
        e = env("c=categorical([datetime(2023,1,1);"
                "datetime(2023,1,2);datetime(2023,1,2)]);"
                "x=categories(c);y=countcats(c);")
        self.assertEqual([r[0] for r in e["x"].data],
                         ["01-Jan-2023", "02-Jan-2023"])
        self.assertEqual(e["y"].ravel().tolist(), [1.0, 2.0])

    def test_protected(self):
        e = env("c=categorical({'a';'b'},'Protected',true);"
                "x=isprotected(c);")
        self.assertTrue(np.asarray(e["x"]).ravel()[0])
        with self.assertRaises(mr.EvalError):
            env("c=categorical({'a';'b'},'Protected',true);"
                "c(1)='z';")
        e = env("c=categorical({'a';'b'});c(1)='z';"
                "x=categories(c);")
        self.assertEqual([r[0] for r in e["x"].data],
                         ["a", "b", "z"])
        with self.assertRaises(mr.EvalError):
            env("c=categorical({'a';'b'},'Ordinal',true,"
                "'Protected',false);")


class TestD7CategoricalOps(unittest.TestCase):
    def test_countcats_matrix(self):
        e = env("c=categorical({'a','b';'b','a'});"
                "x=countcats(c);y=countcats(c,2);")
        self.assertEqual(np.asarray(e["x"]).tolist(),
                         [[1.0, 1.0], [1.0, 1.0]])
        self.assertEqual(np.asarray(e["y"]).tolist(),
                         [[1.0, 1.0], [1.0, 1.0]])

    def test_reordercats_forms(self):
        e = env("c=categorical({'b';'a';'c'});"
                "c=reordercats(c);x=categories(c);")
        self.assertEqual([r[0] for r in e["x"].data],
                         ["a", "b", "c"])
        e = env("c=categorical({'a';'b';'c'});"
                "c=reordercats(c,[3 1 2]);x=categories(c);")
        self.assertEqual([r[0] for r in e["x"].data],
                         ["c", "a", "b"])

    def test_renamecats_two_arg_and_unknown(self):
        e = env("c=categorical({'a';'b'});"
                "c=renamecats(c,{'z','y'});x=categories(c);"
                "y=string(c);")
        self.assertEqual([r[0] for r in e["x"].data], ["z", "y"])
        self.assertEqual([r[0] for r in e["y"].data], ["z", "y"])
        with self.assertRaises(mr.EvalError):
            env("c=categorical({'a';'b'});"
                "c=renamecats(c,'zz','y');")
        with self.assertRaises(mr.EvalError):
            env("c=categorical({'a';'b'});"
                "c=removecats(c,'zz');")

    def test_addcats_before_after_ordinal(self):
        e = env("c=categorical({'a';'c'});"
                "c=addcats(c,{'b'},'Before','c');x=categories(c);")
        self.assertEqual([r[0] for r in e["x"].data],
                         ["a", "b", "c"])
        with self.assertRaises(mr.EvalError):
            env("c=categorical({'a';'b'},'Ordinal',true);"
                "c=addcats(c,{'c'});")

    def test_mergecats_ordinal_consecutive(self):
        with self.assertRaises(mr.EvalError):
            env("c=categorical({'a';'b';'c'},'Ordinal',true);"
                "c=mergecats(c,{'a','c'});")
        e = env("c=categorical({'a';'b';'c'},'Ordinal',true);"
                "c=mergecats(c,{'a','b'});x=categories(c);")
        self.assertEqual([r[0] for r in e["x"].data], ["a", "c"])


class TestD8Conversions(unittest.TestCase):
    def test_table2array_logical(self):
        e = env("T=table([true;false],[true;true],"
                "'VariableNames',{'A','B'});x=table2array(T);")
        self.assertEqual(e["x"].dtype, bool)
        self.assertEqual(e["x"].tolist(),
                         [[True, True], [False, True]])

    def test_table2struct_cell_content(self):
        e = env("T=table({'a';'b'},[1;2],'VariableNames',"
                "{'C','X'});s=table2struct(T);x=s(1).C;y=s(2).X;")
        self.assertEqual(e["x"], "a")
        self.assertEqual(np.asarray(e["y"]).item(), 2.0)


class TestD9Horzcat(unittest.TestCase):
    def test_duplicate_variable_error(self):
        with self.assertRaises(mr.EvalError):
            env("T=table([1;2],'VariableNames',{'A'});U=[T T];")
        t = env("T=table([1;2],'VariableNames',{'A'});"
                "U=table([3;4],'VariableNames',{'B'});"
                "V=[T U];")["V"]
        self.assertEqual(t.names, ["A", "B"])


if __name__ == "__main__":
    unittest.main()
