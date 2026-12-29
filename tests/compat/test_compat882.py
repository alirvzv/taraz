#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 882 Simulink Report Generator compat
(Lane 1).

D1-D8 from fuzz879-fa.md, half-closed honestly in
ext_compat882.py: 8 new documented MathWorks names --
the four step-879 remainders
getExportSimulinkSubSystems,
getExportStateflowDiagrams, createElementLink,
createElementTwoWayLink plus four more documented
names of the same family on official MathWorks pages
(getExportStateflowCharts from the
slreportgen.webview.WebViewDocument /
EmbeddedWebViewDocument methods, and the three
slreportgen.utils functions in the Simulink Report
Generator function list: getSlSfHandle, isCommented,
traceSignal); absence of all eight verified against
mr.BUILTINS before building, total 6724 at the check
-- plus 8 overrides of the step-879 names; this file
adds exactly 8 names.  Sources (read 2026-12-28):
Simulink Report Generator function list
(in.mathworks.com/help/rptgenext/referencelist.html);
slreportgen.webview.EmbeddedWebViewDocument page
(www.mathworks.com/help/releases/R2022a/rptgenext/ug/
slreportgen.webview.embeddedwebviewdocument-class.html);
slreportgen.webview.WebViewDocument page
(se.mathworks.com/help/rptgenext/ug/
slreportgen.webview.webviewdocument-class.html);
slreportgen.utils.traceSignal page
(ch.mathworks.com/help/rptgenext/ug/
slreportgen.utils.tracesignal.html).
Three documented names stay in the labelled remainder,
unbuilt: getReporter, hasNext, isMATLABFunction.  The
step-879 fuzz basket is preserved exactly, including
argument counts, and only real measurable behaviour
and honest fields were added.  No success is faked:
Launched/Connected are always 0, no model is loaded,
no report or web view is generated or exported, no
report hole is filled, no diagram/model path or
handle is read, no diagram/element link is created,
no report object is returned, no Simulink/Stateflow
handle is read, no commented status is checked and
no signal is traced (HasReportGeneration is 0).  The
setters really store in this process's compat
registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (model-name/record counts).  D1 half:
Message, real Kind/Mode/Engine text and compat
counts; single outputs stay registry structs, not the
documented model/web-view document object (pinned).
D2 half: honest zero HasWebViewExport, real
NumWebViewExports echo and compat store; no web view
exported (pinned).  D3 half: honest zero
HasWebViewDocument/HasReportHole, real
NumWebViewDocuments/NumReportHoles echoes and compat
store; no report hole filled (pinned).  D4 half:
honest zero HasExportDiagram/HasExportModel, real
NumExportDiagrams/NumExportModels echoes and compat
store; no path/handle read (pinned).  D5 half:
honest zero HasDiagramLink, real NumDiagramLinks
echo and compat store; no link created (pinned).
D6 half: honest zero
HasDiagramTwoWayLink/HasReportObject, real
NumDiagramTwoWayLinks/NumReportObjects echoes and
compat store; no two-way link or report object made
(pinned).  D7 half: honest zero NumNameValuePairs
and compat store; documented model/web-view syntax
not taken (pinned).  D8 half: eight documented names
built and storing in the compat registry and
computing on data, three documented names still
absent; nothing launched, connected or generated
(pinned).  Labelled guesses are in the
ext_compat882.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("getExportSimulinkSubSystems "
       "getExportStateflowDiagrams createElementLink "
       "createElementTwoWayLink "
       "getExportStateflowCharts getSlSfHandle "
       "isCommented traceSignal").split()
OVERRIDES = ("slwebview fillslwebview fill "
             "getExportDiagrams getExportModels "
             "createDiagramLink createDiagramTwoWayLink "
             "getReportObject").split()
REMAINING = "getReporter hasNext isMATLABFunction".split()
REJECTED = ("getExportSimulinkSubSystem "
            "getExportStateflowDiagram createElementLinks "
            "createElementTwoWayLinks "
            "getExportStateflowChart getSlSfHandles "
            "isCommenteds traceSignals "
            "GetExportSimulinkSubSystems "
            "CreateElementLink IsCommented "
            "TraceSignal").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat882(unittest.TestCase):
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
            "a=fill(882101,4);"
            " b=getExportDiagrams(882101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasReportGeneration];")
        np.testing.assert_allclose(
            val(e), [1, len("fill"),
                     len("Fill"),
                     len("SIMULINKREPORTGENERATOR"),
                     0, 0, 1, 1, 2,
                     len("getExportDiagrams"),
                     len("Get"), 0,
                     2, 4, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_webview_export_fields(self):
        e = env(
            "a=slwebview(882102,3);"
            " s=[a.HasWebViewExport a.NumWebViewExports"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasReportGeneration];")
        np.testing.assert_allclose(
            val(e), [0, 882102, 0, 1, 2,
                     len("slwebview"), len("Export"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d3_fill_fields(self):
        e = env(
            "a=fillslwebview(882103,2);"
            " b=fill(882103,2);"
            " s=[a.HasWebViewDocument"
            " a.NumWebViewDocuments a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " b.HasReportHole b.NumReportHoles"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 882103, 0, 1, 2,
                     len("fillslwebview"), len("Fill"),
                     0, 882103, 0, 2, 4,
                     len("fill"), len("Fill")],
            rtol=1e-12, atol=1e-12)

    def test_d4_get_export_fields(self):
        e = env(
            "a=getExportDiagrams(882104,4);"
            " b=getExportModels(882104,4);"
            " s=[a.HasExportDiagram a.NumExportDiagrams"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasExportModel b.NumExportModels"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 882104, 0, 1, 2,
                     len("getExportDiagrams"), len("Get"),
                     0, 882104, 0, 2, 4,
                     len("getExportModels"), len("Get")],
            rtol=1e-12, atol=1e-12)

    def test_d5_diagram_link_fields(self):
        e = env(
            "a=createDiagramLink(882105,5);"
            " s=[a.HasDiagramLink a.NumDiagramLinks"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasReportGeneration];")
        np.testing.assert_allclose(
            val(e), [0, 882105, 0, 1, 2,
                     len("createDiagramLink"),
                     len("Create"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_two_way_and_report_object_fields(self):
        e = env(
            "a=createDiagramTwoWayLink(882106,5);"
            " b=getReportObject(882106,5);"
            " s=[a.HasDiagramTwoWayLink"
            " a.NumDiagramTwoWayLinks a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " b.HasReportObject b.NumReportObjects"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 882106, 0, 1, 2,
                     len("createDiagramTwoWayLink"),
                     len("Create"),
                     0, 882106, 0, 2, 4,
                     len("getReportObject"), len("Get")],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=getExportDiagrams(882108,2);"
            " b=fill(882109,2);"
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
            "a=getExportSimulinkSubSystems('mdl882a',882201);"
            "b=getExportStateflowDiagrams('mdl882bb',882202);"
            "c=createElementLink('mdl882ccc',882203);"
            "d=createElementTwoWayLink('mdl882dddd',882204);"
            "e=getExportStateflowCharts('mdl882eeeee',882205);"
            "f=getSlSfHandle('mdl882ffffff',882206);"
            "g=isCommented('mdl882ggggggg',882207);"
            "h=traceSignal('mdl882hhhhhhhh',882208);"
            " s=[a.Stored a.NumCompatSettings a.Launched a.Connected a.ModelNameLength a.NumExportSimulinkSubSystems a.HasExportSimulinkSubSystem a.ExportSimulinkSubSystemsRead length(a.Kind) b.Stored b.NumCompatSettings b.Launched b.Connected b.ModelNameLength b.NumExportStateflowDiagrams b.HasExportStateflowDiagram b.ExportStateflowDiagramsRead length(b.Kind) c.Stored c.NumCompatSettings c.Launched c.Connected c.ModelNameLength c.NumElementLinks c.HasElementLink c.ElementLinksCreated length(c.Kind) d.Stored d.NumCompatSettings d.Launched d.Connected d.ModelNameLength d.NumElementTwoWayLinks d.HasElementTwoWayLink d.ElementTwoWayLinksCreated length(d.Kind) e.Stored e.NumCompatSettings e.Launched e.Connected e.ModelNameLength e.NumExportStateflowCharts e.HasExportStateflowChart e.ExportStateflowChartsRead length(e.Kind) f.Stored f.NumCompatSettings f.Launched f.Connected f.ModelNameLength f.NumSlSfHandles f.HasSlSfHandle f.SlSfHandlesRead length(f.Kind) g.Stored g.NumCompatSettings g.Launched g.Connected g.ModelNameLength g.NumCommentedObjects g.HasCommentedObject g.CommentedObjectsChecked length(g.Kind) h.Stored h.NumCompatSettings h.Launched h.Connected h.ModelNameLength h.NumTracedSignals h.HasTracedSignal h.SignalsTraced length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 7, 882201, 0, 0,
             len("getExportSimulinkSubSystems"),
             1, 1, 0, 0, 8, 882202, 0, 0,
             len("getExportStateflowDiagrams"),
             1, 1, 0, 0, 9, 882203, 0, 0,
             len("createElementLink"),
             1, 1, 0, 0, 10, 882204, 0, 0,
             len("createElementTwoWayLink"),
             1, 1, 0, 0, 11, 882205, 0, 0,
             len("getExportStateflowCharts"),
             1, 1, 0, 0, 12, 882206, 0, 0,
             len("getSlSfHandle"),
             1, 1, 0, 0, 13, 882207, 0, 0,
             len("isCommented"),
             1, 1, 0, 0, 14, 882208, 0, 0,
             len("traceSignal")],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=getExportSimulinkSubSystems(123,3); s=h.ModelNameLength;",
                "h=getExportSimulinkSubSystems('',3); s=h.ModelNameLength;",
                "h=getExportSimulinkSubSystems('a',-1); s=h.NumExportSimulinkSubSystems;",
                "h=getExportStateflowDiagrams('a',-1); s=h.NumExportStateflowDiagrams;",
                "h=createElementLink('a',-1); s=h.NumElementLinks;",
                "h=createElementTwoWayLink('a',-1); s=h.NumElementTwoWayLinks;",
                "h=getExportStateflowCharts('a',-1); s=h.NumExportStateflowCharts;",
                "h=getSlSfHandle('a',-1); s=h.NumSlSfHandles;",
                "h=isCommented('a',-1); s=h.NumCommentedObjects;",
                "h=traceSignal('a',-1); s=h.NumTracedSignals;",
                "h=getExportStateflowDiagrams('',2); s=h.NumExportStateflowDiagrams;",
                "h=getExportStateflowDiagrams('a',1.5); s=h.NumExportStateflowDiagrams;",
                "h=createElementLink(123,1); s=h.NumElementLinks;",
                "h=getSlSfHandle('a'); s=h.NumSlSfHandles;",
                "h=getSlSfHandle('a',2,3); s=h.NumSlSfHandles;",
                "h=slwebview(0,4); s=h.Stored;",
                "h=fill(2,-1); s=h.Stored;",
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
            # step-879 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("SIMULINKREPORTGENERATOR"),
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
                    len("SIMULINKREPORTGENERATOR"),
                    1] + specific

        # distinct name lengths isolate each new name's
        # compat-registry dimension pair
        models = ["mdl882a", "mdl882bb", "mdl882ccc",
                  "mdl882dddd", "mdl882eeeee",
                  "mdl882ffffff", "mdl882ggggggg",
                  "mdl882hhhhhhhh"]
        new_names = ["getExportSimulinkSubSystems",
                     "getExportStateflowDiagrams",
                     "createElementLink",
                     "createElementTwoWayLink",
                     "getExportStateflowCharts",
                     "getSlSfHandle",
                     "isCommented",
                     "traceSignal"]

        for si, seed in enumerate((882, 1882, 2882)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 982000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [682000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = (
                    basket(1, m, p, 1, "slwebview",
                           "Export", [0, m]) +
                    basket(2, m, p, 2, "fillslwebview",
                           "Fill", [0, m]) +
                    basket(3, m, p, 3, "fill",
                           "Fill", [0, m]) +
                    basket(4, m, p, 4, "getExportDiagrams",
                           "Get", [0, m]) +
                    basket(5, m, p, 5, "getExportModels",
                           "Get", [0, m]) +
                    basket(6, m, p, 6, "createDiagramLink",
                           "Create", [0, m]) +
                    basket(7, m, p, 7,
                           "createDiagramTwoWayLink",
                           "Create", [0, m]) +
                    basket(8, m, p, 8, "getReportObject",
                           "Get", [0, m]))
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
                      " {v}.HasReportGeneration"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasWebViewExport a.NumWebViewExports",
                    "b.HasWebViewDocument b.NumWebViewDocuments",
                    "c.HasReportHole c.NumReportHoles",
                    "d.HasExportDiagram d.NumExportDiagrams",
                    "e.HasExportModel e.NumExportModels",
                    "f.HasDiagramLink f.NumDiagramLinks",
                    "g.HasDiagramTwoWayLink g.NumDiagramTwoWayLinks",
                    "h.HasReportObject h.NumReportObjects",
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
                      " {v}.HasReportGeneration"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.ModelNameLength i.NumExportSimulinkSubSystems"
                    " i.HasExportSimulinkSubSystem"
                    " i.ExportSimulinkSubSystemsRead",
                    "j.ModelNameLength j.NumExportStateflowDiagrams"
                    " j.HasExportStateflowDiagram"
                    " j.ExportStateflowDiagramsRead",
                    "k.ModelNameLength k.NumElementLinks"
                    " k.HasElementLink"
                    " k.ElementLinksCreated",
                    "l.ModelNameLength l.NumElementTwoWayLinks"
                    " l.HasElementTwoWayLink"
                    " l.ElementTwoWayLinksCreated",
                    "m.ModelNameLength m.NumExportStateflowCharts"
                    " m.HasExportStateflowChart"
                    " m.ExportStateflowChartsRead",
                    "n.ModelNameLength n.NumSlSfHandles"
                    " n.HasSlSfHandle"
                    " n.SlSfHandlesRead",
                    "o.ModelNameLength o.NumCommentedObjects"
                    " o.HasCommentedObject"
                    " o.CommentedObjectsChecked",
                    "q.ModelNameLength q.NumTracedSignals"
                    " q.HasTracedSignal"
                    " q.SignalsTraced",
                ]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnoq",
                                       new_specifics))
                src_code = (
                    f" a=slwebview({m},{p});"
                    f" b=fillslwebview({m},{p});"
                    f" c=fill({m},{p});"
                    f" d=getExportDiagrams({m},{p});"
                    f" e=getExportModels({m},{p});"
                    f" f=createDiagramLink({m},{p});"
                    f" g=createDiagramTwoWayLink({m},{p});"
                    f" h=getReportObject({m},{p});"
                    f" i=getExportSimulinkSubSystems"
                    f"('{models[0]}',{counts[0]});"
                    f" j=getExportStateflowDiagrams"
                    f"('{models[1]}',{counts[1]});"
                    f" k=createElementLink"
                    f"('{models[2]}',{counts[2]});"
                    f" l=createElementTwoWayLink"
                    f"('{models[3]}',{counts[3]});"
                    f" m=getExportStateflowCharts"
                    f"('{models[4]}',{counts[4]});"
                    f" n=getSlSfHandle"
                    f"('{models[5]}',{counts[5]});"
                    f" o=isCommented"
                    f"('{models[6]}',{counts[6]});"
                    f" q=traceSignal"
                    f"('{models[7]}',{counts[7]});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz882 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=slwebview(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_slwebview_export(self):
        e = env("h=slwebview(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_fill(self):
        e = env("h=fillslwebview(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_get_export(self):
        e = env("h=getExportDiagrams(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_diagram_link(self):
        e = env("h=createDiagramLink(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_two_way_and_report_object(self):
        e = env("h=createDiagramTwoWayLink(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_model_syntax(self):
        e = env("h=getExportModels(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=traceSignal('mdl882z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
