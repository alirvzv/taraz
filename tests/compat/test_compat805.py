#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 805 Embedded Coder compat (Lane 1).

D1-D8 from fuzz802-fa.md, half-closed honestly in
ext_compat805.py: 14 new documented MathWorks plain
names (the fourteen unbuilt documented names catalogued
in step 802, re-verified in the official MathWorks
Embedded Coder function list; absence verified against
mr.BUILTINS at total 6416 before building, moving with
parallel lanes; this file adds exactly 14)
getFunction, setFunction, removeSignal, setSignal,
setState, getDataStore, setDataStore, getInport,
getOutport, getModelParameter, getDataDefault,
getFunctionDefault, setFunctionDefault,
getDeploymentType, plus 8 overrides of the step-802
names.  The step-802 fuzz basket is preserved exactly
and only real measurable behaviour and honest fields
were added.  No success is faked: Built/Generated/
Packaged/Compiled/Linked/Rebuilt/NumLibraries/
NumFiles/NumProducts/Added/Removed/NumSignals/Known/
ValueLength/Applied/Stored are always 0, no real code
is generated, built, packaged, compiled, linked or
rebuilt, no library is built and no signal is added to
or removed from code mappings and no configuration is
read or set.
D1 half: Message plus real texts and on-disk existence;
single outputs stay structs (pinned).  D2 half: real
model-file existence; nothing built (pinned).  D3 half:
real path existence and option texts; no ZIP written
(pinned).  D4 half: real path existence and option
texts; nothing compiled or linked (pinned).  D5 half:
real model-file existence; nothing rebuilt (pinned).
D6 half: real model-file existence; no library built
(pinned).  D7 half: real port-handle kind; no signal
added or removed (pinned).  D8 half: the fourteen plain
documented names built, documented default deployment
type as real text (Automatic, no model type claimed
known); no configuration read or set (pinned);
setDeploymentType/setInport/setOutport/
setModelParameter/setDataDefault stay unbuilt.
Labelled guesses are in the ext_compat805.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("getFunction setFunction removeSignal "
       "setSignal setState getDataStore setDataStore "
       "getInport getOutport getModelParameter "
       "getDataDefault getFunctionDefault "
       "setFunctionDefault getDeploymentType").split()
GETTERS = ("getFunction getDataStore getInport "
           "getOutport getModelParameter "
           "getDataDefault getFunctionDefault").split()
SETTERS = ("setFunction setSignal setState "
           "setDataStore setFunctionDefault").split()
OVERRIDES = ("slbuild packNGo codebuild rtwrebuild "
             "rtw_precompile_libs addSignal getSignal "
             "getState").split()
# Gholam step1522: dropped from REJECTED (later built for documented use): getDataDefaults, setDeploymentType, setInport, setOutport, setModelParameter, setDataDefault
REJECTED = ("getFunctions setFunctions removeSignals "
            "setSignals setStates getDataStores "
            "setDataStores getInports getOutports "
            "getModelParameters "
            "getFunctionDefaults setFunctionDefaults "
            "getDeploymentTypes GetFunction "
            "RemoveSignal getfunction removesignal "
            ""
            "").split()
SPECS = ("StandaloneCoderTarget",
         "ModelReferenceSimTarget",
         "ModelReferenceCoderTarget", "CleanTopModel")
DOC_PROPS = ("StorageClass", "Identifier",
             "MeasurementService", "GetFunction",
             "SetFunction", "StructName", "Owner",
             "HeaderFile", "DefinitionFile",
             "MemorySection",
             "FunctionCustomizationTemplate")


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def parts(path):
    depth = path.count("/")
    leaf = path.rsplit("/", 1)[-1]
    if "." in leaf[1:]:
        base, ext = leaf.rsplit(".", 1)
    else:
        base, ext = leaf, ""
    return leaf, base, ext, depth


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat805(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 14)
        self.assertEqual(len(OVERRIDES), 8)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 17)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_d1_message_and_texts(self):
        e = env(
            "b=slbuild('model805none');"
            " g=getSignal('cm805',1,'StorageClass');"
            " f=getFunction('cm805','fn805',"
            "'Identifier');"
            " d=getDeploymentType('cm805');"
            " s=[length(b.Message)>0 b.Built"
            " b.Generated b.ModelFileExists"
            " length(g.Property) g.IsDocumentedProperty"
            " g.Known g.ValueLength"
            " length(f.Property) f.IsDocumentedProperty"
            " f.Known"
            " length(d.DocumentedDefaultDeploymentType)"
            " length(d.DeploymentType) d.Known];")
        np.testing.assert_allclose(
            val(e),
            [1, 0, 0, 0, len("StorageClass"), 1, 0, 0,
             len("Identifier"), 1, 0,
             len("Automatic"), 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_slbuild_fields(self):
        e = env(
            "b=slbuild('model805none',"
            "'ModelReferenceCoderTarget');"
            " s=[b.NumArgs b.ModelLength b.SpecLength"
            " b.IsKnownSpec b.Built b.Generated"
            " b.ModelFileExists length(b.Message)>0];")
        np.testing.assert_allclose(
            val(e),
            [2, len("model805none"),
             len("ModelReferenceCoderTarget"), 1, 0, 0,
             0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d3_packngo_fields(self):
        e = env(
            "p=packNGo('mr.py','packType',"
            "'hierarchical','fileName','zip805');"
            " q=packNGo('dir805none/build805');"
            " s=[p.Packaged p.NumFiles p.PathExists"
            " length(p.PackType) length(p.FileName)"
            " p.IsHierarchical p.HasFileName"
            " q.PathExists length(q.PackType)];")
        np.testing.assert_allclose(
            val(e),
            [0, 0, 1, len("hierarchical"), len("zip805"),
             1, 1, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d4_codebuild_fields(self):
        e = env(
            "c=codebuild('mr.py','BuildMethod','cmake',"
            "'BuildVariant','release805');"
            " s=[c.Compiled c.Linked c.NumProducts"
            " c.PathExists length(c.BuildMethod)"
            " length(c.BuildVariant) c.HasBuildMethod"
            " c.HasBuildVariant];")
        np.testing.assert_allclose(
            val(e),
            [0, 0, 0, 1, len("cmake"),
             len("release805"), 1, 1],
            rtol=1e-12, atol=1e-12)

    def test_d5_rtwrebuild_fields(self):
        e = env(
            "r=rtwrebuild('model805none');"
            " s=[r.NumArgs r.ModelLength r.Rebuilt"
            " r.Built r.ModelFileExists"
            " length(r.Message)>0];")
        np.testing.assert_allclose(
            val(e), [1, len("model805none"), 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d6_precompile_libs_fields(self):
        e = env(
            "l=rtw_precompile_libs('model805none',"
            "'spec805');"
            " s=[l.NumArgs l.ModelLength l.SpecLength"
            " l.Built l.NumLibraries l.ModelFileExists"
            " length(l.Message)>0];")
        np.testing.assert_allclose(
            val(e),
            [2, len("model805none"), len("spec805"),
             0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d7_signal_mapping_fields(self):
        e = env(
            "a=addSignal('cm805',[1 2]);"
            " a2=addSignal('cm805','port805');"
            " r=removeSignal('cm805',1);"
            " s=[a.Added a.NumSignals a.NumPorts"
            " a.IsNumericPort a.IsTextPort"
            " a2.IsNumericPort a2.IsTextPort"
            " a2.PortLength r.Removed r.NumSignals"
            " r.IsNumericPort];")
        np.testing.assert_allclose(
            val(e),
            [0, 0, 2, 1, 0, 0, 1, len("port805"),
             0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        # the fourteen documented plain names run;
        # nothing is read, set, stored or removed, and
        # set-then-read keeps no registry
        getters = "".join(
            f" g{i}={n}('cm805','elem805',"
            "'StorageClass');"
            for i, n in enumerate(GETTERS))
        setters = "".join(
            f" t{i}={n}('cm805','elem805',"
            "'StorageClass','Auto');"
            for i, n in enumerate(SETTERS))
        gfields = " ".join(
            f"g{i}.Known g{i}.ValueLength"
            for i in range(len(GETTERS)))
        tfields = " ".join(
            f"t{i}.Applied t{i}.Stored"
            for i in range(len(SETTERS)))
        e = env(
            getters + setters +
            " r=removeSignal('cm805',1);"
            " d=getDeploymentType('cm805');"
            " st=getState('cm805','model805/Int805',"
            "'MeasurementService');"
            f" s=[{gfields} {tfields} r.Removed"
            " r.NumSignals"
            " length(d.DocumentedDefaultDeploymentType)"
            " d.Known st.Known st.IsDocumentedProperty"
            " length(st.Property)];")
        want = ([0, 0] * len(GETTERS)
                + [0, 0] * len(SETTERS)
                + [0, 0, len("Automatic"), 0, 0, 1,
                   len("MeasurementService")])
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=getFunction('cm805'); s=h.Known;",
                "h=getFunction('cm805','e805',42);"
                " s=h.Known;",
                "h=setFunction('cm805','e805');"
                " s=h.Applied;",
                "h=setSignal('cm805','e805',"
                "'StorageClass'); s=h.Applied;",
                "h=setState('cm805','m805/I805',42,"
                "'Auto'); s=h.Applied;",
                "h=getDataStore('cm805'); s=h.Known;",
                "h=setDataStore('cm805','ds805',"
                "'StorageClass'); s=h.Applied;",
                "h=getInport('cm805'); s=h.Known;",
                "h=getOutport('cm805','o805',42);"
                " s=h.Known;",
                "h=getModelParameter('cm805');"
                " s=h.Known;",
                "h=getDataDefault('cm805'); s=h.Known;",
                "h=getFunctionDefault('cm805');"
                " s=h.Known;",
                "h=setFunctionDefault('cm805',"
                "'Execution'); s=h.Applied;",
                "h=removeSignal('cm805'); s=h.Removed;",
                "h=getDeploymentType(); s=h.Known;",
                "h=getDeploymentType('a805','b805');"
                " s=h.Known;",
                "h=slbuild(); s=h.Built;",
                "h=packNGo('b805','packType');"
                " s=h.Packaged;"):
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

        for seed in (805, 1805, 2805):
            rng = random.Random(seed)
            for case in range(60):
                word = "w" + "".join(
                    rng.choice("abcXYZ09")
                    for _ in range(rng.randint(1, 8)))
                model = "m" + word + "805none"
                spec = rng.choice(SPECS + ("Custom805",))
                has_spec = rng.random() < 0.5
                eff_spec = spec if has_spec else SPECS[0]
                prefix = rng.choice(
                    ["", "dir805none/", "a/b805none/"])
                folder = prefix + "build" + word + "805none"
                leaf, base, ext, depth = parts(folder)
                pack = rng.choice(
                    ["flat", "hierarchical"])
                method = rng.choice(
                    ["cmake", "CMake", "gcc805"])
                nport = rng.randint(1, 4)
                ports = " ".join(
                    str(i + 1) for i in range(nport))
                prop = rng.choice(
                    ["StorageClass", "Identifier",
                     "MeasurementService", "Custom805"])
                is_doc = prop in DOC_PROPS
                block = model + "/Int" + word
                cm = "cm" + word
                elem = "e" + word
                getter_want = [
                    3, len(cm), len(elem), 1, len(prop), 1,
                    is_doc, csum(cm + elem + prop), 0, 0]
                setter_want = [
                    4, len(cm), len(elem), 1, 1,
                    csum(cm + elem + "StorageClass"),
                    0, 0]
                # independent closed-form reference
                want = [
                    # slbuild override
                    1 + bool(has_spec), len(model),
                    len(eff_spec), eff_spec in SPECS,
                    csum(model + eff_spec), 0, 0, 0, 1,
                    # packNGo override
                    3, 1, len(folder), depth, len(leaf),
                    len(base), len(ext),
                    pack == "hierarchical", 0,
                    csum(folder), 0, 0, 0, len(pack), 0,
                    # codebuild override
                    3, 1, len(folder), depth, len(leaf),
                    1, 0, csum(folder), 0, 0, 0, 0,
                    len(method),
                    # rtwrebuild override
                    1, len(model), csum(model), 0, 0, 0,
                    # rtw_precompile_libs override
                    2, len(model), 4, 1,
                    csum(model + "spec"), 0, 0, 0,
                    # addSignal override
                    2, len(cm), 0, nport, csum(cm),
                    0, 0, 1, 0,
                    # getSignal override
                    3, len(cm), 0, 1, len(prop), 1,
                    csum(cm + prop), 0, 0, 0, is_doc,
                    # getState override
                    3, len(cm), len(block), 1,
                    len(prop), 1,
                    csum(cm + block + prop), 0, 0, 0,
                    is_doc,
                ]
                want += getter_want * len(GETTERS)
                want += setter_want * len(SETTERS)
                want += [
                    # removeSignal (new)
                    2, len(cm), 0, nport, csum(cm),
                    0, 0, 1,
                    # getDeploymentType (new)
                    1, len(cm), len("Automatic"), 0, 0,
                    csum(cm),
                ]
                spec_src = f",'{spec}'" if has_spec else ""
                getters_src = "".join(
                    f" g{i}={n}('{cm}','{elem}',"
                    f"'{prop}');"
                    for i, n in enumerate(GETTERS))
                setters_src = "".join(
                    f" t{i}={n}('{cm}','{elem}',"
                    "'StorageClass','Auto');"
                    for i, n in enumerate(SETTERS))
                gfields = " ".join(
                    f"g{i}.NumArgs g{i}.CmLength"
                    f" g{i}.ElemLength g{i}.NumElems"
                    f" g{i}.PropLength g{i}.HasProp"
                    f" g{i}.IsDocumentedProperty"
                    f" g{i}.Checksum g{i}.Known"
                    f" g{i}.ValueLength"
                    for i in range(len(GETTERS)))
                tfields = " ".join(
                    f"t{i}.NumArgs t{i}.CmLength"
                    f" t{i}.ElemLength t{i}.NumElems"
                    f" t{i}.NumOptions t{i}.Checksum"
                    f" t{i}.Applied t{i}.Stored"
                    for i in range(len(SETTERS)))
                src_code = (
                    f"b=slbuild('{model}'{spec_src});"
                    f" p=packNGo('{folder}','packType',"
                    f"'{pack}');"
                    f" c=codebuild('{folder}',"
                    f"'BuildMethod','{method}');"
                    f" r=rtwrebuild('{model}');"
                    " l=rtw_precompile_libs("
                    f"'{model}','spec');"
                    f" a=addSignal('{cm}',[{ports}]);"
                    f" g=getSignal('{cm}',1,'{prop}');"
                    f" t=getState('{cm}','{block}',"
                    f"'{prop}');"
                    + getters_src + setters_src +
                    f" rm=removeSignal('{cm}',[{ports}]);"
                    f" d=getDeploymentType('{cm}');"
                    " s=[b.NumArgs b.ModelLength"
                    " b.SpecLength b.IsKnownSpec"
                    " b.Checksum b.Built b.Generated"
                    " b.ModelFileExists"
                    " length(b.Message)>0"
                    " p.NumArgs p.NumOptions p.PathLength"
                    " p.PathDepth p.LeafLength"
                    " p.BaseLength p.ExtLength"
                    " p.IsHierarchical p.HasFileName"
                    " p.Checksum p.Packaged p.NumFiles"
                    " p.PathExists length(p.PackType)"
                    " length(p.FileName)"
                    " c.NumArgs c.NumOptions c.PathLength"
                    " c.PathDepth c.LeafLength"
                    " c.HasBuildMethod c.HasBuildVariant"
                    " c.Checksum c.Compiled c.Linked"
                    " c.NumProducts c.PathExists"
                    " length(c.BuildMethod)"
                    " r.NumArgs r.ModelLength r.Checksum"
                    " r.Rebuilt r.Built r.ModelFileExists"
                    " l.NumArgs l.ModelLength l.SpecLength"
                    " l.NumSpecFields l.Checksum l.Built"
                    " l.NumLibraries l.ModelFileExists"
                    " a.NumArgs a.CmLength a.PortLength"
                    " a.NumPorts a.Checksum a.Added"
                    " a.NumSignals a.IsNumericPort"
                    " a.IsTextPort"
                    " g.NumArgs g.CmLength g.ElemLength"
                    " g.NumElems g.PropLength g.HasProp"
                    " g.Checksum g.Known g.ValueLength"
                    " g.NumSignals"
                    " g.IsDocumentedProperty"
                    " t.NumArgs t.CmLength t.ElemLength"
                    " t.NumElems t.PropLength t.HasProp"
                    " t.Checksum t.Known t.ValueLength"
                    " t.NumStates t.IsDocumentedProperty"
                    f" {gfields} {tfields}"
                    " rm.NumArgs rm.CmLength"
                    " rm.PortLength rm.NumPorts"
                    " rm.Checksum rm.Removed"
                    " rm.NumSignals rm.IsNumericPort"
                    " d.NumArgs d.CmLength"
                    " length(d.DocumentedDefault"
                    "DeploymentType) d.Known"
                    " d.ValueLength d.Checksum];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz805 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 150)
        self.assertGreaterEqual(elements, 5000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=getSignal('cm805',1,"
                "'StorageClass'); s=h.Known;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_real_build(self):
        e = env("h=slbuild('model805'); s=h.Built;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_packngo_zip(self):
        e = env("h=packNGo('build805'); s=h.Packaged;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_codebuild_compile(self):
        e = env("h=codebuild('build805');"
                " s=h.Compiled;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_rtwrebuild(self):
        e = env("h=rtwrebuild('model805');"
                " s=h.Rebuilt;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_precompile_libs(self):
        e = env("h=rtw_precompile_libs('model805',"
                "'spec805'); s=h.NumLibraries;")
        self.assertGreater(val(e)[0], 0)

    @unittest.expectedFailure
    def test_pin_d7_signal_mapping(self):
        e = env("h=addSignal('cm805',1); s=h.Added;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_configuration_registry(self):
        e = env(
            "h=setState('cm805','model805/Int805',"
            "'StorageClass','Auto');"
            " g=getState('cm805','model805/Int805',"
            "'StorageClass'); s=g.Known;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
