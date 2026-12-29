#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 886 Predictive Maintenance Toolbox
compat (Lane 1).

D1-D8 from fuzz883-fa.md, half-closed honestly in
ext_compat886.py: 8 new documented MathWorks names
from the fourteen step-883 remainders -- findSimilar,
diagnosticFeatures, meanDifferenceModel, rpmtrack,
rainflow, pkurtosis, pentropy, modalfrf; absence of
all eight verified against mr.BUILTINS before building,
total 6740 at the check (also absent from mr.py,
PHASES-fa.md and DOCS-fa.md; in ext/ they occurred
only in the step-883 docstring remainder list) --
plus 8 overrides of the step-883 names; this file
adds exactly 8 names.  Six documented names stay in
the labelled remainder, unbuilt:
reliabilitySurvivalModel, monotonicity,
prognosability, trendability, saveRULModelForCoder,
loadRULModelForCoder.  The step-883 fuzz basket is
preserved exactly, including argument counts, and
only real measurable behaviour and honest fields were
added.  No success is faked: Launched/Connected are
always 0, no ensemble data is read, no similarity,
degradation or survival model is fitted, no remaining
useful life is estimated, no similar member is found,
no diagnostic feature is extracted, no rotational
speed is tracked, no rainflow cycle is counted and
no spectral kurtosis, spectral entropy or modal
frequency response is computed (HasRULEstimation is
0).  The setters really store in this process's
compat registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (model-name/record counts).  D1 half:
Message, real Kind/Mode/Engine text and compat
counts; single outputs stay registry structs, not
the documented datastore/RUL model object (pinned).
D2 half: honest zero HasEnsembleData, real
NumEnsembleMembers echo and compat store; no
ensemble data read (pinned).  D3 half: honest zero
HasHashSimilarityModel/HasPairwiseSimilarityModel,
real NumHashSimilarityModels/
NumPairwiseSimilarityModels echoes and compat store;
no similarity model fitted (pinned).  D4 half:
honest zero HasResidualSimilarityModel/
HasExponentialDegradationModel, real
NumResidualSimilarityModels/
NumExponentialDegradationModels echoes and compat
store; no model fitted (pinned).  D5 half: honest
zero HasLinearDegradationModel, real
NumLinearDegradationModels echo and compat store;
no degradation model fitted (pinned).  D6 half:
honest zero HasCovariateSurvivalModel/
HasRULPrediction, real NumCovariateSurvivalModels/
NumRULPredictions echoes and compat store; no RUL
estimated (pinned).  D7 half: honest zero
NumNameValuePairs and compat store; documented
ensemble-data/model syntax not taken (pinned).
D8 half: eight documented names built and storing in
the compat registry and computing on data, six
documented names still absent; nothing launched,
connected or estimated (pinned).  Labelled guesses
are in the ext_compat886.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("findSimilar diagnosticFeatures "
       "meanDifferenceModel rpmtrack rainflow "
       "pkurtosis pentropy modalfrf").split()
OVERRIDES = ("simulationEnsembleDatastore "
             "hashSimilarityModel "
             "pairwiseSimilarityModel "
             "residualSimilarityModel "
             "exponentialDegradationModel "
             "linearDegradationModel "
             "covariateSurvivalModel predictRUL").split()
REMAINING = ("reliabilitySurvivalModel monotonicity "
             "prognosability trendability "
             "saveRULModelForCoder "
             "loadRULModelForCoder").split()
REJECTED = ("findSimilars diagnosticFeature "
            "meanDifferenceModels rpmtracks rainflows "
            "pkurtosises pentropies modalfrfs "
            "FindSimilar DiagnosticFeatures Rainflow "
            "Modalfrf").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat886(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 8)
        self.assertEqual(len(OVERRIDES), 8)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_d1_message_and_kind(self):
        e = env(
            "a=linearDegradationModel(886101,4);"
            " b=predictRUL(886101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasRULEstimation];")
        np.testing.assert_allclose(
            val(e), [1, len("linearDegradationModel"),
                     len("Degradation"),
                     len("PREDICTIVEMAINTENANCE"),
                     0, 0, 1, 1, 2,
                     len("predictRUL"),
                     len("Predict"), 0,
                     2, 4, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_ensemble_datastore_fields(self):
        e = env(
            "a=simulationEnsembleDatastore(886102,3);"
            " s=[a.HasEnsembleData a.NumEnsembleMembers"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasRULEstimation];")
        np.testing.assert_allclose(
            val(e), [0, 886102, 0, 1, 2,
                     len("simulationEnsembleDatastore"),
                     len("Datastore"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d3_similarity_fields(self):
        e = env(
            "a=hashSimilarityModel(886103,2);"
            " b=pairwiseSimilarityModel(886103,2);"
            " s=[a.HasHashSimilarityModel"
            " a.NumHashSimilarityModels a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " b.HasPairwiseSimilarityModel"
            " b.NumPairwiseSimilarityModels"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 886103, 0, 1, 2,
                     len("hashSimilarityModel"),
                     len("Similarity"),
                     0, 886103, 0, 2, 4,
                     len("pairwiseSimilarityModel"),
                     len("Similarity")],
            rtol=1e-12, atol=1e-12)

    def test_d4_residual_exponential_fields(self):
        e = env(
            "a=residualSimilarityModel(886104,4);"
            " b=exponentialDegradationModel(886104,4);"
            " s=[a.HasResidualSimilarityModel"
            " a.NumResidualSimilarityModels"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasExponentialDegradationModel"
            " b.NumExponentialDegradationModels"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 886104, 0, 1, 2,
                     len("residualSimilarityModel"),
                     len("Similarity"),
                     0, 886104, 0, 2, 4,
                     len("exponentialDegradationModel"),
                     len("Degradation")],
            rtol=1e-12, atol=1e-12)

    def test_d5_linear_degradation_fields(self):
        e = env(
            "a=linearDegradationModel(886105,5);"
            " s=[a.HasLinearDegradationModel"
            " a.NumLinearDegradationModels"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasRULEstimation];")
        np.testing.assert_allclose(
            val(e), [0, 886105, 0, 1, 2,
                     len("linearDegradationModel"),
                     len("Degradation"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_covariate_predict_fields(self):
        e = env(
            "a=covariateSurvivalModel(886106,5);"
            " b=predictRUL(886106,5);"
            " s=[a.HasCovariateSurvivalModel"
            " a.NumCovariateSurvivalModels"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasRULPrediction b.NumRULPredictions"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 886106, 0, 1, 2,
                     len("covariateSurvivalModel"),
                     len("Survival"),
                     0, 886106, 0, 2, 4,
                     len("predictRUL"),
                     len("Predict")],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=exponentialDegradationModel(886108,2);"
            " b=linearDegradationModel(886109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 6)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=findSimilar('mdl886a',886201);"
            "b=diagnosticFeatures('mdl886bb',886202);"
            "c=meanDifferenceModel('mdl886ccc',886203);"
            "d=rpmtrack('mdl886dddd',886204);"
            "e=rainflow('mdl886eeeee',886205);"
            "f=pkurtosis('mdl886ffffff',886206);"
            "g=pentropy('mdl886ggggggg',886207);"
            "h=modalfrf('mdl886hhhhhhhh',886208);"
            " s=[a.Stored a.NumCompatSettings a.Launched a.Connected a.ModelNameLength a.NumSimilarMembers a.HasSimilarMember a.SimilarMembersFound length(a.Kind) b.Stored b.NumCompatSettings b.Launched b.Connected b.ModelNameLength b.NumDiagnosticFeatures b.HasDiagnosticFeature b.DiagnosticFeaturesExtracted length(b.Kind) c.Stored c.NumCompatSettings c.Launched c.Connected c.ModelNameLength c.NumMeanDifferenceModels c.HasMeanDifferenceModel c.MeanDifferenceModelsFitted length(c.Kind) d.Stored d.NumCompatSettings d.Launched d.Connected d.ModelNameLength d.NumRpmTracks d.HasRpmTrack d.RpmTracksComputed length(d.Kind) e.Stored e.NumCompatSettings e.Launched e.Connected e.ModelNameLength e.NumRainflowCycles e.HasRainflowCycle e.RainflowCyclesCounted length(e.Kind) f.Stored f.NumCompatSettings f.Launched f.Connected f.ModelNameLength f.NumPkurtosisValues f.HasPkurtosisValue f.PkurtosisValuesComputed length(f.Kind) g.Stored g.NumCompatSettings g.Launched g.Connected g.ModelNameLength g.NumPentropyValues g.HasPentropyValue g.PentropyValuesComputed length(g.Kind) h.Stored h.NumCompatSettings h.Launched h.Connected h.ModelNameLength h.NumModalFrfs h.HasModalFrf h.ModalFrfsComputed length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 7, 886201, 0, 0,
             len("findSimilar"),
             1, 1, 0, 0, 8, 886202, 0, 0,
             len("diagnosticFeatures"),
             1, 1, 0, 0, 9, 886203, 0, 0,
             len("meanDifferenceModel"),
             1, 1, 0, 0, 10, 886204, 0, 0,
             len("rpmtrack"),
             1, 1, 0, 0, 11, 886205, 0, 0,
             len("rainflow"),
             1, 1, 0, 0, 12, 886206, 0, 0,
             len("pkurtosis"),
             1, 1, 0, 0, 13, 886207, 0, 0,
             len("pentropy"),
             1, 1, 0, 0, 14, 886208, 0, 0,
             len("modalfrf")],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=findSimilar(123,3); s=h.ModelNameLength;",
                "h=findSimilar('',3); s=h.ModelNameLength;",
                "h=findSimilar('a',-1); s=h.NumSimilarMembers;",
                "h=diagnosticFeatures('a',-1); s=h.NumDiagnosticFeatures;",
                "h=meanDifferenceModel('a',-1); s=h.NumMeanDifferenceModels;",
                "h=rpmtrack('a',-1); s=h.NumRpmTracks;",
                "h=rainflow('a',-1); s=h.NumRainflowCycles;",
                "h=pkurtosis('a',-1); s=h.NumPkurtosisValues;",
                "h=pentropy('a',-1); s=h.NumPentropyValues;",
                "h=modalfrf('a',-1); s=h.NumModalFrfs;",
                "h=diagnosticFeatures('',2); s=h.NumDiagnosticFeatures;",
                "h=diagnosticFeatures('a',1.5); s=h.NumDiagnosticFeatures;",
                "h=meanDifferenceModel(123,1); s=h.NumMeanDifferenceModels;",
                "h=rpmtrack('a'); s=h.NumRpmTracks;",
                "h=rpmtrack('a',2,3); s=h.NumRpmTracks;",
                "h=simulationEnsembleDatastore(0,4); s=h.Stored;",
                "h=predictRUL(2,-1); s=h.Stored;",
                ):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0

        def check(got, want, tol=1e-9):
            nonlocal elements, mismatches
            g = np.asarray(got, dtype=float).ravel()
            w = np.asarray(want, dtype=float).ravel()
            elements += w.size
            if g.shape != w.shape or not np.allclose(
                    g, w, rtol=tol, atol=1e-10):
                mismatches += 1
                if mismatches <= 3:
                    bad = [i for i in range(w.size)
                           if not np.isclose(
                               g[i], w[i], rtol=tol,
                               atol=1e-10)]
                    print("mismatch idx", bad,
                          [(float(g[i]), float(w[i]))
                           for i in bad])

        def basket(code, dim1, dim2, count,
                   kind, mode, specific):
            # step-883 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("PREDICTIVEMAINTENANCE"),
                    1, count, 2 * count, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 1,
                    len(kind),
                    len("PREDICTIVEMAINTENANCE"),
                    1] + specific

        # distinct name lengths isolate each new name's
        # compat-registry dimension pair
        models = ["mdl886a", "mdl886bb", "mdl886ccc",
                  "mdl886dddd", "mdl886eeeee",
                  "mdl886ffffff", "mdl886ggggggg",
                  "mdl886hhhhhhhh"]
        new_names = ["findSimilar",
                     "diagnosticFeatures",
                     "meanDifferenceModel",
                     "rpmtrack",
                     "rainflow",
                     "pkurtosis",
                     "pentropy",
                     "modalfrf"]

        for si, seed in enumerate((886, 1886, 2886)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 986000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [686000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = (
                    basket(1, m, p, 1,
                           "simulationEnsembleDatastore",
                           "Datastore", [0, m]) +
                    basket(2, m, p, 2,
                           "hashSimilarityModel",
                           "Similarity", [0, m]) +
                    basket(3, m, p, 3,
                           "pairwiseSimilarityModel",
                           "Similarity", [0, m]) +
                    basket(4, m, p, 4,
                           "residualSimilarityModel",
                           "Similarity", [0, m]) +
                    basket(5, m, p, 5,
                           "exponentialDegradationModel",
                           "Degradation", [0, m]) +
                    basket(6, m, p, 6,
                           "linearDegradationModel",
                           "Degradation", [0, m]) +
                    basket(7, m, p, 7,
                           "covariateSurvivalModel",
                           "Survival", [0, m]) +
                    basket(8, m, p, 8, "predictRUL",
                           "Predict", [0, m]))
                for i in range(8):
                    want += new_row(
                        9 + i, 2, len(models[i]),
                        counts[i], 2, [models[i]], 0,
                        new_names[i],
                        [len(models[i]), counts[i], 0, 0])
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasRULEstimation"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasEnsembleData a.NumEnsembleMembers",
                    "b.HasHashSimilarityModel b.NumHashSimilarityModels",
                    "c.HasPairwiseSimilarityModel c.NumPairwiseSimilarityModels",
                    "d.HasResidualSimilarityModel d.NumResidualSimilarityModels",
                    "e.HasExponentialDegradationModel e.NumExponentialDegradationModels",
                    "f.HasLinearDegradationModel f.NumLinearDegradationModels",
                    "g.HasCovariateSurvivalModel g.NumCovariateSurvivalModels",
                    "h.HasRULPrediction h.NumRULPredictions",
                ]
                fields = " ".join(
                    ov.format(v=v) + " " + spec
                    for v, spec in zip("abcdefgh",
                                       specifics))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasRULEstimation"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.ModelNameLength i.NumSimilarMembers"
                    " i.HasSimilarMember"
                    " i.SimilarMembersFound",
                    "j.ModelNameLength j.NumDiagnosticFeatures"
                    " j.HasDiagnosticFeature"
                    " j.DiagnosticFeaturesExtracted",
                    "k.ModelNameLength k.NumMeanDifferenceModels"
                    " k.HasMeanDifferenceModel"
                    " k.MeanDifferenceModelsFitted",
                    "l.ModelNameLength l.NumRpmTracks"
                    " l.HasRpmTrack"
                    " l.RpmTracksComputed",
                    "m.ModelNameLength m.NumRainflowCycles"
                    " m.HasRainflowCycle"
                    " m.RainflowCyclesCounted",
                    "n.ModelNameLength n.NumPkurtosisValues"
                    " n.HasPkurtosisValue"
                    " n.PkurtosisValuesComputed",
                    "o.ModelNameLength o.NumPentropyValues"
                    " o.HasPentropyValue"
                    " o.PentropyValuesComputed",
                    "q.ModelNameLength q.NumModalFrfs"
                    " q.HasModalFrf"
                    " q.ModalFrfsComputed",
                ]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnoq",
                                       new_specifics))
                src_code = (
                    f" a=simulationEnsembleDatastore({m},{p});"
                    f" b=hashSimilarityModel({m},{p});"
                    f" c=pairwiseSimilarityModel({m},{p});"
                    f" d=residualSimilarityModel({m},{p});"
                    f" e=exponentialDegradationModel({m},{p});"
                    f" f=linearDegradationModel({m},{p});"
                    f" g=covariateSurvivalModel({m},{p});"
                    f" h=predictRUL({m},{p});"
                    f" i=findSimilar"
                    f"('{models[0]}',{counts[0]});"
                    f" j=diagnosticFeatures"
                    f"('{models[1]}',{counts[1]});"
                    f" k=meanDifferenceModel"
                    f"('{models[2]}',{counts[2]});"
                    f" l=rpmtrack"
                    f"('{models[3]}',{counts[3]});"
                    f" m=rainflow"
                    f"('{models[4]}',{counts[4]});"
                    f" n=pkurtosis"
                    f"('{models[5]}',{counts[5]});"
                    f" o=pentropy"
                    f"('{models[6]}',{counts[6]});"
                    f" q=modalfrf"
                    f"('{models[7]}',{counts[7]});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz886 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=simulationEnsembleDatastore(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_ensemble_datastore(self):
        e = env("h=simulationEnsembleDatastore(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_similarity(self):
        e = env("h=hashSimilarityModel(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_residual_exponential(self):
        e = env("h=residualSimilarityModel(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_linear_degradation(self):
        e = env("h=linearDegradationModel(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_covariate_predict(self):
        e = env("h=covariateSurvivalModel(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_model_syntax(self):
        e = env("h=linearDegradationModel(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=modalfrf('mdl886z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
