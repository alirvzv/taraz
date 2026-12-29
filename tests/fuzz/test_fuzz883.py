#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 883 Predictive Maintenance Toolbox (Lane 2).

Deferred candidates from the fuzz867 list were checked
in order and the first six honestly rejected, none
reaching eight documented absent plain names: Apple iOS
Sensors has twelve documented plain names, all twelve
already present (Android Sensors core step 867 and
compat step 870), absent count 0; LEGO MINDSTORMS NXT
has no official MathWorks plain-function reference
(Simulink support only, RWTH is third-party), count 0;
Arduino Hardware core is already built, all thirteen
checked names present, absent count 0; ARM Cortex-A
has no plain documented name, only the two namespaced
codertarget.arm_cortex_a.runQemu/stopQemu, plain count
0; Altera SoC has one plain documented name
(alterasoclib), absent count 1; Xilinx Zynq has one
specific plain name (zynqlib), the rest generic SoC
Blockset/HDL Coder, absent count 1.  The next
candidate, Predictive Maintenance Toolbox, has zero
mentions in PHASES-fa.md/DOCS-fa.md, was never built
as a core, and met the threshold, so later zero-mention
candidates Trading Toolbox, OPC Toolbox, Simulink
Desktop Real-Time and Phased Array System Toolbox stay
deferred.  A recount of official MathWorks documented
names gave forty-four plain names, checked against
mr.BUILTINS before building (total 6732 at check time,
moving with parallel lanes; this file adds exactly 8):
twenty-two absent, twenty-two already present.  This
step builds the eight core names
simulationEnsembleDatastore, hashSimilarityModel,
pairwiseSimilarityModel, residualSimilarityModel,
exponentialDegradationModel, linearDegradationModel,
covariateSurvivalModel, predictRUL.  Fourteen more
documented plain names remain absent and unbuilt:
findSimilar, diagnosticFeatures, meanDifferenceModel,
rpmtrack, rainflow, pkurtosis, pentropy, modalfrf,
reliabilitySurvivalModel, monotonicity, prognosability,
trendability, saveRULModelForCoder,
loadRULModelForCoder.  Contracts from official
MathWorks documentation: simulationEnsembleDatastore
holds simulation ensemble data; hashSimilarityModel is
a hashed-feature similarity RUL model;
pairwiseSimilarityModel a pairwise similarity RUL
model; residualSimilarityModel a residual similarity
RUL model; exponentialDegradationModel an exponential
degradation RUL model; linearDegradationModel a linear
degradation RUL model; covariateSurvivalModel a
proportional-hazard survival RUL model; predictRUL
estimates remaining useful life of a test component.
No real engine: no ensemble data is read, no model is
fitted, no RUL is predicted; Launched/Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz883-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("simulationEnsembleDatastore hashSimilarityModel pairwiseSimilarityModel "
         "residualSimilarityModel exponentialDegradationModel "
         "linearDegradationModel covariateSurvivalModel "
         "predictRUL").split()
REJECTED = ("simulationEnsembleDatastores "
            "hashSimilarityModels pairwiseSimilarityModels "
            "residualSimilarityModels "
            "exponentialDegradationModels "
            "linearDegradationModels "
            "covariateSurvivalModels predictRULs "
            "SimulationEnsembleDatastore "
            "HashSimilarityModel PredictRUL "
            "predictRul").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


FIELDS = ("TypeCode NumArgs Dim1 Dim2 TotalParams "
          "Checksum Stored NumModels NumType Launched "
          "Connected Simulated").split()


def row(code, dim1, dim2, count):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000 + dim2 * 10
            + total,
            1, count, 1, 0, 0, 1]


class TestFuzz883(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NAMES), 8)
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NAMES:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_documented_examples(self):
        fields = " ".join(
            f"{v}.{f}" for v in "abcdefgh"
            for f in FIELDS[:-1])
        e = env(
            "a=simulationEnsembleDatastore(11,4);"
            " b=hashSimilarityModel(11,4);"
            " c=pairwiseSimilarityModel(11,4);"
            " d=residualSimilarityModel(11,4);"
            " e=exponentialDegradationModel(11,4);"
            " f=linearDegradationModel(11,4);"
            " g=covariateSurvivalModel(11,4);"
            " h=predictRUL(11,4);"
            f" s=[{fields}];")
        # total = 11*4+11+4 = 59; checksum base 11099
        np.testing.assert_allclose(
            val(e),
            [1, 2, 11, 4, 59, 111099, 1, 1, 1, 0, 0,
             2, 2, 11, 4, 59, 211099, 1, 2, 1, 0, 0,
             3, 2, 11, 4, 59, 311099, 1, 3, 1, 0, 0,
             4, 2, 11, 4, 59, 411099, 1, 4, 1, 0, 0,
             5, 2, 11, 4, 59, 511099, 1, 5, 1, 0, 0,
             6, 2, 11, 4, 59, 611099, 1, 6, 1, 0, 0,
             7, 2, 11, 4, 59, 711099, 1, 7, 1, 0, 0,
             8, 2, 11, 4, 59, 811099, 1, 8, 1, 0, 0],
            rtol=1e-12, atol=1e-12)
        for src in (
                "h=simulationEnsembleDatastore(0,4); s=h.Stored;",
                "h=simulationEnsembleDatastore(2,-1); s=h.Stored;",
                "h=hashSimilarityModel(2); s=h.Stored;",
                "h=hashSimilarityModel(2.5,4); s=h.Stored;",
                "h=pairwiseSimilarityModel(3,1.5); s=h.Stored;",
                "h=pairwiseSimilarityModel([3 3],4); s=h.Stored;",
                "h=residualSimilarityModel(0,1); s=h.Stored;",
                "h=residualSimilarityModel(3,1,2); s=h.Stored;",
                "h=exponentialDegradationModel(0,4); s=h.Stored;",
                "h=exponentialDegradationModel(2.5,4); s=h.Stored;",
                "h=linearDegradationModel(-3,4); s=h.Stored;",
                "h=linearDegradationModel(); s=h.Stored;",
                "h=covariateSurvivalModel([2 2],4); s=h.Stored;",
                "h=covariateSurvivalModel(2,4,5); s=h.Stored;",
                "h=predictRUL(0,4); s=h.Stored;",
                "h=predictRUL(2,-4); s=h.Stored;"):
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
                    print("mismatch", g, w)

        for si, seed in enumerate((883, 1883, 2883)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 1000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    f"a=simulationEnsembleDatastore({m},{p});"
                    f" b=hashSimilarityModel({m},{p});"
                    f" c=pairwiseSimilarityModel({m},{p});"
                    f" d=residualSimilarityModel({m},{p});"
                    f" e=exponentialDegradationModel({m},{p});"
                    f" f=linearDegradationModel({m},{p});"
                    f" g=covariateSurvivalModel({m},{p});"
                    f" h=predictRUL({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz883 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented functions act on real ensemble data/
        # fitted RUL models; registry Launched is 0
        e = env("h=simulationEnsembleDatastore(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_simulationEnsembleDatastore(self):
        # documented simulationEnsembleDatastore holds ensemble data;
        # Launched is 0
        e = env("h=simulationEnsembleDatastore(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_hashSimilarityModel_pairwiseSimilarityModel(self):
        # documented similarity models are fitted on ensemble data;
        # Connected is 0
        e = env("h=hashSimilarityModel(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_residual_exponential(self):
        # documented residual/exponential models are fitted;
        # Connected is 0
        e = env("h=residualSimilarityModel(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_linear_degradation(self):
        # documented linearDegradationModel is fitted on data;
        # Connected is 0
        e = env("h=linearDegradationModel(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_covariate_predict(self):
        # documented covariateSurvivalModel/predictRUL estimate
        # real RUL; Connected is 0
        e = env("h=covariateSurvivalModel(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_model_syntax(self):
        # documented functions take ensemble data/model objects,
        # not two analytic dimensions; Launched is 0
        e = env("h=residualSimilarityModel(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented findSimilar and thirteen more remain
        # unbuilt and no RUL estimation is simulated;
        # Launched is 0
        e = env("h=covariateSurvivalModel(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
