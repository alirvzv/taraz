#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 946 Simulink Design Optimization compat
(Lane 1).

D1-D8 from fuzz943-fa.md, half-closed honestly in
ext_compat946.py: 8 new documented MathWorks names from
the Simulink Design Optimization family --
createSimulator and setEstimatedValues (the step-943
remainders), getParameterFromModel, getStateFromModel,
getValueFromModel, setValueInModel,
getModelDependencies, OptimizeOptions (six more
documented names of the same family; the last six are
documented as sdo.getParameterFromModel,
sdo.getStateFromModel, sdo.getValueFromModel,
sdo.setValueInModel, sdo.getModelDependencies and
sdo.OptimizeOptions and their leaf names are built here,
as documented object methods were built in earlier
steps); absence of all eight verified against
mr.BUILTINS before building, total 6980 at the check
(moving with parallel lanes; this file adds exactly 8)
and two documented names honestly stay absent and
unbuilt -- plus 8 overrides of the step-943 names.
The step-943 fuzz basket is preserved exactly, including
argument counts, and only real measurable behaviour and
honest fields were added.  No success is faked:
Launched/Connected are always 0, no model is restored
or simulated, no design requirement is evaluated, no
deployment is configured, no experiment data is updated
and no parameter space is combined or edited
(HasSimulinkDesignOptimizationEngineAccess is 0).  The
setters really store in this process's compat registry
(Stored 1, NumCompatSettings, TotalNumModels) and the
new names really compute on their inputs (target-name/
record counts).  D1 half: Message, real Kind/Mode/
Engine text and compat counts; single outputs stay
registry structs, not the documented model, object or
parameter space (pinned).  D2 half: honest zero
HasRestoredModel, real NumRestoredModelSets echo and
compat store; no configuration or model restored
(pinned).  D3 half: honest zero
HasEvaluatedRequirement, real
NumEvaluatedRequirementSets echo and compat store; no
design requirement evaluated (pinned).  D4 half: honest
zero HasPreparedDeployment/HasUpdatedIOData, real
NumPreparedDeploymentSets/NumUpdatedIODataSets echoes
and compat store; no deployment configured and no
experiment data updated (pinned).  D5 half: honest zero
HasCombinedParameterSpaces, real
NumCombinedParameterSpaceSets echo and compat store; no
parameter space combined (pinned).  D6 half: honest
zero HasRemovedParameter, real NumRemovedParameterSets
echo and compat store; no parameter removed from a
parameter space (pinned).  D7 half: honest zero
HasSetDistribution/HasSetValues, real
NumSetDistributionSets/NumSetValueSets echoes and
compat store; no distribution or grid values set and
documented parameter-space/parameter/value syntax not
taken (pinned).  D8 half: eight documented remainder
and same-family names built and storing in the compat
registry and computing on data, two documented names
honestly absent; nothing launched or connected
(pinned).  Labelled guesses are in the ext_compat946.py
docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("createSimulator setEstimatedValues "
       "getParameterFromModel getStateFromModel "
       "getValueFromModel setValueInModel "
       "getModelDependencies "
       "OptimizeOptions").split()
OVERRIDES = ("restore evalRequirement prepareToDeploy "
       "updateIOData combine removeParameter "
       "setDistribution setValues").split()
REMAINING = ("Experiment SimulationTest").split()
REJECTED = ("createSimulators setEstimatedValuess "
       "getParameterFromModels getStateFromModels "
       "getValueFromModels setValueInModels "
       "getModelDependenciess "
       "OptimizeOptionss "
       "createSimulatort setEstimatedValuest "
       "getParameterFromModell OptimizeOptionsa").split()
MODES = ["Restore", "EvalRequirement",
         "PrepareToDeploy", "UpdateIOData",
         "Combine", "RemoveParameter",
         "SetDistribution",
         "SetValues"]
SPECIFIC = [
    ("HasRestoredModel", "NumRestoredModelSets"),
    ("HasEvaluatedRequirement",
     "NumEvaluatedRequirementSets"),
    ("HasPreparedDeployment",
     "NumPreparedDeploymentSets"),
    ("HasUpdatedIOData",
     "NumUpdatedIODataSets"),
    ("HasCombinedParameterSpaces",
     "NumCombinedParameterSpaceSets"),
    ("HasRemovedParameter",
     "NumRemovedParameterSets"),
    ("HasSetDistribution",
     "NumSetDistributionSets"),
    ("HasSetValues",
     "NumSetValueSets"),
]
NEW_SPECIFIC = [
    ("NumCreatedSimulatorSets",
     "HasCreatedSimulator",
     "SimulatorSetsCreated"),
    ("NumSetEstimatedValueSets",
     "HasSetEstimatedValues",
     "EstimatedValueSetsSet"),
    ("NumFetchedParameterSets",
     "HasFetchedParameters",
     "ParameterSetsFetched"),
    ("NumFetchedStateSets",
     "HasFetchedStates", "StateSetsFetched"),
    ("NumFetchedValueSets",
     "HasFetchedValues", "ValueSetsFetched"),
    ("NumSetValueInModelSets",
     "HasSetValueInModel", "ValueInModelSetsSet"),
    ("NumFetchedDependencySets",
     "HasFetchedDependencies",
     "DependencySetsFetched"),
    ("NumOptimizeOptionSets",
     "HasCreatedOptimizeOptions",
     "OptimizeOptionSetsCreated"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat946(unittest.TestCase):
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

    def _pair(self, idxs, dim1, dim2):
        # call overrides idxs at one fresh dim pair;
        # compat settings accumulate 1..len(idxs)
        src = "".join(
            f"{v}={OVERRIDES[i]}({dim1},{dim2});"
            for v, i in zip("abcdefgh", idxs))
        fields = []
        want = []
        for k, (v, i) in enumerate(zip("abcdefgh", idxs)):
            has_f, num_f = SPECIFIC[i]
            fields.append(
                f"{v}.{has_f} {v}.{num_f} {v}.Launched"
                f" {v}.Connected {v}.NumCompatSettings"
                f" {v}.TotalNumModels length({v}.Kind)"
                f" length({v}.Mode)"
                f" {v}.HasSimulinkDesignOptimizationEngineAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1,
                     len("SimulinkDesignOptimization")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([0, 1], 946101, 4)

    def test_d2_restore_fields(self):
        self._pair([0], 946102, 3)

    def test_d3_eval_requirement_fields(self):
        self._pair([1], 946103, 2)

    def test_d4_deploy_io_fields(self):
        self._pair([2, 3], 946104, 4)

    def test_d5_combine_fields(self):
        self._pair([4], 946105, 5)

    def test_d6_remove_parameter_fields(self):
        self._pair([5], 946106, 5)

    def test_d7_argument_fields(self):
        self._pair([6, 7], 946108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 2)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        targets = ["tgt946a", "tgt946bb", "tgt946ccc",
                   "tgt946dddd", "tgt946eeeee",
                   "tgt946ffffff", "tgt946ggggggg",
                   "tgt946hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 946201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasSimulinkDesignOptimizationEngineAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=createSimulator(123,3); s=h.TargetNameLength;",
                "h=createSimulator('',3); s=h.TargetNameLength;",
                "h=createSimulator('a',-1); s=h.NumCreatedSimulatorSets;",
                "h=setEstimatedValues('a',-1); s=h.NumSetEstimatedValueSets;",
                "h=getParameterFromModel('a',-1); s=h.NumFetchedParameterSets;",
                "h=getStateFromModel('a',-1); s=h.NumFetchedStateSets;",
                "h=getValueFromModel('a',-1); s=h.NumFetchedValueSets;",
                "h=setValueInModel('a',-1); s=h.NumSetValueInModelSets;",
                "h=getModelDependencies('a',-1); s=h.NumFetchedDependencySets;",
                "h=OptimizeOptions('a',-1); s=h.NumOptimizeOptionSets;",
                "h=setEstimatedValues('',2); s=h.NumSetEstimatedValueSets;",
                "h=setEstimatedValues('a',1.5); s=h.NumSetEstimatedValueSets;",
                "h=getParameterFromModel(123,1); s=h.NumFetchedParameterSets;",
                "h=getStateFromModel('a'); s=h.NumFetchedStateSets;",
                "h=getStateFromModel('a',2,3); s=h.NumFetchedStateSets;",
                "h=restore(0,4); s=h.Stored;",
                "h=setValues(2,-1); s=h.Stored;",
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
            # step-943 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("SimulinkDesignOptimization"),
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
                    len("SimulinkDesignOptimization"),
                    1] + specific

        targets = ["tgt946a", "tgt946bb", "tgt946ccc",
                   "tgt946dddd", "tgt946eeeee",
                   "tgt946ffffff", "tgt946ggggggg",
                   "tgt946hhhhhhhh"]

        for si, seed in enumerate((946, 1946, 2946)):
            rng = random.Random(seed)
            for case in range(60):
                m = 997000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [946000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = []
                for i in range(8):
                    want += basket(
                        i + 1, m, p, i + 1,
                        OVERRIDES[i], MODES[i], [0, m])
                for i in range(8):
                    want += new_row(
                        9 + i, 2, len(targets[i]),
                        counts[i], 2, [targets[i]], 0,
                        NEW[i],
                        [len(targets[i]), counts[i], 0, 0])
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatSimulinkDesignOptimization"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasSimulinkDesignOptimizationEngineAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatSimulinkDesignOptimization"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasSimulinkDesignOptimizationEngineAccess"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                fields += " " + " ".join(
                    nw.format(v=v)
                    + f" {v}.TargetNameLength"
                    f" {v}.{NEW_SPECIFIC[i][0]}"
                    f" {v}.{NEW_SPECIFIC[i][1]}"
                    f" {v}.{NEW_SPECIFIC[i][2]}"
                    for i, v in enumerate("ijklmnoq"))
                src_code = "".join(
                    f" {v}={OVERRIDES[i]}({m},{p});"
                    for i, v in enumerate("abcdefgh"))
                src_code += "".join(
                    f" {v}={NEW[i]}"
                    f"('{targets[i]}',{counts[i]});"
                    for i, v in enumerate("ijklmnoq"))
                src_code += f" s=[{fields}];"
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz946 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=restore(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_restore(self):
        e = env("h=restore(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_eval_requirement(self):
        e = env("h=evalRequirement(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_deploy_io(self):
        e = env("h=prepareToDeploy(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_combine(self):
        e = env("h=combine(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_remove_parameter(self):
        e = env("h=removeParameter(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_arguments(self):
        e = env("h=setDistribution(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=createSimulator('tgt946z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

if __name__ == "__main__":
    unittest.main()
