#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 878 Simulink Coder compat (Lane 1).

D1-D8 from fuzz875-fa.md, half-closed honestly in
ext_compat878.py: 8 new documented MathWorks names --
the seven step-875 remainders setModelParameter,
setDeploymentType, getModelVariantVariable,
model_initialize, model_reset, model_step,
model_terminate plus the documented
coder.codedescriptor.CodeDescriptor method
getReferencedModelCodeDescriptor; absence of all eight
verified against mr.BUILTINS before building, total
6708 at the check -- plus 8 overrides of the step-875
names; this file adds exactly 8 names.  Sources (read
2026-12-28): Simulink Coder function list
(ch.mathworks.com/help/rtw/referencelist.html);
coder.mapping.api.CodeMapping page (in.mathworks.com/
help/rtw/ref/coder.mapping.api.codemapping.html);
getReferencedModelCodeDescriptor page
(kr.mathworks.com/help/rtw/ref/
coder.codedescriptor.codedescriptor.
getreferencedmodelcodedescriptor.html).
Three documented names stay in the labelled remainder,
unbuilt: getCodeDescriptor, getReferencedModelNames,
addPublishedModelArtifact.  The step-875 fuzz basket
is preserved exactly, including argument counts, and
only real measurable behaviour and honest fields were
added.  No success is faked: Launched/Connected are
always 0, no model is loaded or compiled, no code is
generated, no system target file is switched, no code
mapping is written or read, no root-level port is
configured, no model parameter structure is read or
written, no VariantControl/VariantVariable object is
configured or read, no generated entry-point function
is run and no code descriptor is returned (HasCodegen
is 0).  The setters really store in this process's
compat registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (model-name/record counts).  D1 half:
Message, real Kind/Mode/Engine text and compat
counts; single outputs stay registry structs, not the
documented model/code-mappings object (pinned).  D2
half: honest zero HasTargetFile, real NumTargetFiles
echo and compat store; no target file switched
(pinned).  D3 half: honest zero HasDataDefault, real
NumDataDefaults echo and compat store; no code
mapping written (pinned).  D4 half: honest zero
HasInport/HasOutport, real NumInports/NumOutports
echoes and compat store; no root port configured
(pinned).  D5 half: honest zero HasRtpStructure, real
NumRtpStructures echo and compat store; no parameter
structure read (pinned).  D6 half: honest zero
HasRtpParameter, real NumRtpParameters echo and
compat store; no rtP parameter written (pinned).  D7
half: honest zero NumNameValuePairs and compat store;
documented model/code-mappings syntax not taken
(pinned).  D8 half: eight documented names built and
storing in the compat registry and computing on data,
three documented names still absent; nothing launched,
connected or generated (pinned).  Labelled guesses are
in the ext_compat878.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("setModelParameter setDeploymentType "
       "getModelVariantVariable model_initialize "
       "model_reset model_step model_terminate "
       "getReferencedModelCodeDescriptor").split()
OVERRIDES = ("switchTarget setDataDefault setInport "
             "setOutport rsimgetrtp rsimsetrtpparam "
             "getModelVariantControl "
             "setModelVariantControl").split()
REMAINING = ("getCodeDescriptor "
             "getReferencedModelNames "
             "addPublishedModelArtifact").split()
REJECTED = ("setModelParameters setDeploymentTypes "
            "getModelVariantVariables "
            "model_initializes model_resets "
            "model_steps model_terminates "
            "getReferencedModelCodeDescriptors "
            "SetModelParameter SetDeploymentType "
            "GetModelVariantVariable Model_step").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat878(unittest.TestCase):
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
            "a=setInport(878101,4);"
            " b=rsimgetrtp(878101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasCodegen];")
        np.testing.assert_allclose(
            val(e), [1, len("setInport"),
                     len("Set"), len("SIMULINKCODER"),
                     0, 0, 1, 1, 2,
                     len("rsimgetrtp"), len("Get"), 0,
                     2, 4, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_target_file_fields(self):
        e = env(
            "a=switchTarget(878102,3);"
            " s=[a.HasTargetFile a.NumTargetFiles"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasCodegen];")
        np.testing.assert_allclose(
            val(e), [0, 878102, 0, 1, 2,
                     len("switchTarget"), len("Switch"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d3_data_default_fields(self):
        e = env(
            "a=setDataDefault(878103,2);"
            " s=[a.HasDataDefault a.NumDataDefaults"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasCodegen];")
        np.testing.assert_allclose(
            val(e), [0, 878103, 0, 1, 2,
                     len("setDataDefault"), len("Set"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d4_inport_outport_fields(self):
        e = env(
            "a=setInport(878104,4);"
            " b=setOutport(878104,4);"
            " s=[a.HasInport a.NumInports a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " b.HasOutport b.NumOutports"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 878104, 0, 1, 2,
                     len("setInport"), len("Set"),
                     0, 878104, 0, 2, 4,
                     len("setOutport"), len("Set")],
            rtol=1e-12, atol=1e-12)

    def test_d5_rsim_getrtp_fields(self):
        e = env(
            "a=rsimgetrtp(878105,5);"
            " s=[a.HasRtpStructure a.NumRtpStructures"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasCodegen];")
        np.testing.assert_allclose(
            val(e), [0, 878105, 0, 1, 2,
                     len("rsimgetrtp"), len("Get"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_rsim_setrtpparam_fields(self):
        e = env(
            "a=rsimsetrtpparam(878106,5);"
            " s=[a.HasRtpParameter a.NumRtpParameters"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasCodegen];")
        np.testing.assert_allclose(
            val(e), [0, 878106, 0, 1, 2,
                     len("rsimsetrtpparam"), len("Set"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=rsimgetrtp(878108,2);"
            " b=setInport(878109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 3)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=setModelParameter('mdl878a',878201);"
            "b=setDeploymentType('mdl878bb',878202);"
            "c=getModelVariantVariable('mdl878ccc',878203);"
            "d=model_initialize('mdl878dddd',878204);"
            "e=model_reset('mdl878eeeee',878205);"
            "f=model_step('mdl878ffffff',878206);"
            "g=model_terminate('mdl878ggggggg',878207);"
            "h=getReferencedModelCodeDescriptor('mdl878hhhhhhhh',878208);"
            " s=[a.Stored a.NumCompatSettings a.Launched a.Connected a.ModelNameLength a.NumModelParameters a.HasModelParameter a.ModelParametersWritten length(a.Kind) b.Stored b.NumCompatSettings b.Launched b.Connected b.ModelNameLength b.NumDeploymentTypes b.HasDeploymentType b.DeploymentTypesWritten length(b.Kind) c.Stored c.NumCompatSettings c.Launched c.Connected c.ModelNameLength c.NumModelVariantVariables c.HasModelVariantVariable c.ModelVariantVariablesRead length(c.Kind) d.Stored d.NumCompatSettings d.Launched d.Connected d.ModelNameLength d.NumModelInitializations d.HasModelInitialize d.ModelInitializationsRun length(d.Kind) e.Stored e.NumCompatSettings e.Launched e.Connected e.ModelNameLength e.NumModelResets e.HasModelReset e.ModelResetsRun length(e.Kind) f.Stored f.NumCompatSettings f.Launched f.Connected f.ModelNameLength f.NumModelSteps f.HasModelStep f.ModelStepsRun length(f.Kind) g.Stored g.NumCompatSettings g.Launched g.Connected g.ModelNameLength g.NumModelTerminations g.HasModelTerminate g.ModelTerminationsRun length(g.Kind) h.Stored h.NumCompatSettings h.Launched h.Connected h.ModelNameLength h.NumReferencedModelCodeDescriptors h.HasReferencedModelCodeDescriptor h.ReferencedModelCodeDescriptorsRead length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 7, 878201, 0, 0,
             len("setModelParameter"),
             1, 1, 0, 0, 8, 878202, 0, 0,
             len("setDeploymentType"),
             1, 1, 0, 0, 9, 878203, 0, 0,
             len("getModelVariantVariable"),
             1, 1, 0, 0, 10, 878204, 0, 0,
             len("model_initialize"),
             1, 1, 0, 0, 11, 878205, 0, 0,
             len("model_reset"),
             1, 1, 0, 0, 12, 878206, 0, 0,
             len("model_step"),
             1, 1, 0, 0, 13, 878207, 0, 0,
             len("model_terminate"),
             1, 1, 0, 0, 14, 878208, 0, 0,
             len("getReferencedModelCodeDescriptor")],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=setModelParameter(123,3); s=h.ModelNameLength;",
                "h=setModelParameter('',3); s=h.ModelNameLength;",
                "h=setModelParameter('a',-1); s=h.NumModelParameters;",
                "h=setDeploymentType('a',-1); s=h.NumDeploymentTypes;",
                "h=getModelVariantVariable('a',-1); s=h.NumModelVariantVariables;",
                "h=model_initialize('a',-1); s=h.NumModelInitializations;",
                "h=model_reset('a',-1); s=h.NumModelResets;",
                "h=model_step('a',-1); s=h.NumModelSteps;",
                "h=model_terminate('a',-1); s=h.NumModelTerminations;",
                "h=getReferencedModelCodeDescriptor('a',-1); s=h.NumReferencedModelCodeDescriptors;",
                "h=setDeploymentType('',2); s=h.NumDeploymentTypes;",
                "h=setDeploymentType('a',1.5); s=h.NumDeploymentTypes;",
                "h=getModelVariantVariable(123,1); s=h.NumModelVariantVariables;",
                "h=model_step('a'); s=h.NumModelSteps;",
                "h=model_step('a',2,3); s=h.NumModelSteps;",
                "h=switchTarget(0,4); s=h.Stored;",
                "h=setInport(2,-1); s=h.Stored;",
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
            # step-875 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("SIMULINKCODER"),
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
                    len("SIMULINKCODER"),
                    1] + specific

        # distinct name lengths isolate each new name's
        # compat-registry dimension pair
        models = ["mdl878a", "mdl878bb", "mdl878ccc",
                  "mdl878dddd", "mdl878eeeee",
                  "mdl878ffffff", "mdl878ggggggg",
                  "mdl878hhhhhhhh"]
        new_names = ["setModelParameter",
                     "setDeploymentType",
                     "getModelVariantVariable",
                     "model_initialize",
                     "model_reset", "model_step",
                     "model_terminate",
                     "getReferencedModelCodeDescriptor"]

        for si, seed in enumerate((878, 1878, 2878)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 978000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [638000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = (
                    basket(1, m, p, 1, "switchTarget",
                           "Switch", [0, m]) +
                    basket(2, m, p, 2, "setDataDefault",
                           "Set", [0, m]) +
                    basket(3, m, p, 3, "setInport",
                           "Set", [0, m]) +
                    basket(4, m, p, 4, "setOutport",
                           "Set", [0, m]) +
                    basket(5, m, p, 5, "rsimgetrtp",
                           "Get", [0, m]) +
                    basket(6, m, p, 6, "rsimsetrtpparam",
                           "Set", [0, m]) +
                    basket(7, m, p, 7, "getModelVariantControl",
                           "Get", [0, m]) +
                    basket(8, m, p, 8, "setModelVariantControl",
                           "Set", [0, m]))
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
                      " {v}.HasCodegen"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasTargetFile a.NumTargetFiles",
                    "b.HasDataDefault b.NumDataDefaults",
                    "c.HasInport c.NumInports",
                    "d.HasOutport d.NumOutports",
                    "e.HasRtpStructure e.NumRtpStructures",
                    "f.HasRtpParameter f.NumRtpParameters",
                    "g.HasVariantControl g.NumVariantControls",
                    "h.HasVariantControlSetting h.NumVariantControlSettings",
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
                      " {v}.HasCodegen"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.ModelNameLength i.NumModelParameters"
                    " i.HasModelParameter"
                    " i.ModelParametersWritten",
                    "j.ModelNameLength j.NumDeploymentTypes"
                    " j.HasDeploymentType"
                    " j.DeploymentTypesWritten",
                    "k.ModelNameLength k.NumModelVariantVariables"
                    " k.HasModelVariantVariable"
                    " k.ModelVariantVariablesRead",
                    "l.ModelNameLength l.NumModelInitializations"
                    " l.HasModelInitialize"
                    " l.ModelInitializationsRun",
                    "m.ModelNameLength m.NumModelResets"
                    " m.HasModelReset"
                    " m.ModelResetsRun",
                    "n.ModelNameLength n.NumModelSteps"
                    " n.HasModelStep"
                    " n.ModelStepsRun",
                    "o.ModelNameLength o.NumModelTerminations"
                    " o.HasModelTerminate"
                    " o.ModelTerminationsRun",
                    "q.ModelNameLength q.NumReferencedModelCodeDescriptors"
                    " q.HasReferencedModelCodeDescriptor"
                    " q.ReferencedModelCodeDescriptorsRead",
                ]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnoq",
                                       new_specifics))
                src_code = (
                    f" a=switchTarget({m},{p});"
                    f" b=setDataDefault({m},{p});"
                    f" c=setInport({m},{p});"
                    f" d=setOutport({m},{p});"
                    f" e=rsimgetrtp({m},{p});"
                    f" f=rsimsetrtpparam({m},{p});"
                    f" g=getModelVariantControl({m},{p});"
                    f" h=setModelVariantControl({m},{p});"
                    f" i=setModelParameter"
                    f"('{models[0]}',{counts[0]});"
                    f" j=setDeploymentType"
                    f"('{models[1]}',{counts[1]});"
                    f" k=getModelVariantVariable"
                    f"('{models[2]}',{counts[2]});"
                    f" l=model_initialize"
                    f"('{models[3]}',{counts[3]});"
                    f" m=model_reset"
                    f"('{models[4]}',{counts[4]});"
                    f" n=model_step"
                    f"('{models[5]}',{counts[5]});"
                    f" o=model_terminate"
                    f"('{models[6]}',{counts[6]});"
                    f" q=getReferencedModelCodeDescriptor"
                    f"('{models[7]}',{counts[7]});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz878 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=switchTarget(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_switch_target(self):
        e = env("h=switchTarget(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_data_default(self):
        e = env("h=setDataDefault(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_inport_outport(self):
        e = env("h=setInport(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_rsim_getrtp(self):
        e = env("h=rsimgetrtp(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_rsim_setrtpparam(self):
        e = env("h=rsimsetrtpparam(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_model_syntax(self):
        e = env("h=setOutport(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=model_step('mdl878z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
