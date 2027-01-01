#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 785 MATLAB Report Generator
compatibility (Lane 1).

Addresses D1-D8 of fuzz782-fa.md in ext_compat785.py:
5 documented new names (normalizeString,
makeSingleLineText, capitalizeFirstChar,
normalizeLinkID, findFile -- the mlreportgen.utils.*
utilities whose official MathWorks examples use the
plain name after import mlreportgen.utils.*; absence
of all 5 verified against mr.BUILTINS before building,
total 6349 at the check, moving with parallel lanes)
and 7 overrides (every step-782 name).  The step-782
fuzz basket is preserved exactly (270 cases, 22950
elements, 0 mismatches on re-run); only real measurable
behaviour and honest fields were added: docview returns
the documented [status, message] shape with status 0,
rptconvert carries a planned OutputPath, a two-column
List cell and validated -view/-quiet/-verbose flags,
report/setedit/rptview/pptview/docview/rpt2api measure
real on-disk file existence and size, rptview/pptview
name the viewer and the planned PDF path, docview
records its operations cell and the real platform and
soffice availability, rpt2api carries an in-memory
skeleton program text, report carries FormatCode 0
(unknown) with SetupRead 0, and the five utils really
work (normalizeString collapses whitespace,
makeSingleLineText joins lines/cells, capitalizeFirstChar
upper-cases the first character, normalizeLinkID is
mw_ plus the MD5 of the input, findFile resolves a real
path in the current folder).  1 pin removed from
test_fuzz782 (D7 FormatCode field), 7 remain there
(D1-D6, D8); the remainders (rptconvert single-output
path/cell shape, real Explorer/generation, real
viewers, complete template/stylesheet registry, Word
operations, written .m file, setup-file reading,
dotted mlreportgen.* API) are pinned expectedFailure
below, never claimed closed.  Generated, Viewed,
Converted, Opened, Status and Written stay 0 and no
success is faked.
"""
import hashlib
import os
import random
import unittest

import numpy as np

import mr

NEW = ("normalizeString makeSingleLineText "
       "capitalizeFirstChar normalizeLinkID "
       "findFile").split()
OVERRIDES = ("report setedit rptview pptview rptconvert "
             "docview rpt2api").split()
REJECTED = ("normalizeSTRING makeSinglelineText "
            "capitalizefirstchar normalizeLinkId findfile "
            "rptViewer").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


class TestCompat785(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 5)
        self.assertEqual(len(OVERRIDES), 7)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 6)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_d1_return_shapes(self):
        e = env(
            "[st,msg]=docview('demo785.docx',"
            "'updatefields');"
            " dv=docview('demo785.docx','updatefields',"
            "'closeapp');"
            " rc=rptconvert('-domformatlist');"
            " rc2=rptconvert('demo785.xml','pdf');"
            " s=[st length(msg)>0 dv.Status"
            " length(dv.Operations) length(dv.Message)>0"
            " rc.ListCount rc.ListComplete"
            " strcmp(rc.List{1,1},'html')"
            " strcmp(rc.List{4,1},'pdf')"
            " length(rc2.OutputPath) rc2.OutputExists"
            " rc2.Converted];")
        np.testing.assert_allclose(
            val(e), [0, 1, 0, 2, 1, 4, 0, 1, 1, 11, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_setup_existence(self):
        e = env(
            "r0=report();"
            " r1=report('demo785none.rpt');"
            " se=setedit('demo785none.rpt');"
            " r2=report('ext/compat/ext_compat785.py');"  # Gholam step1525: ext moved root->ext/compat/
            " s=[r0.Explorer r0.Generated r0.ExplorerOpen"
            " r1.SetupExists r1.SetupBytes r1.Generated"
            " se.SetupExists se.Opened se.ExplorerOpen"
            " r2.SetupExists r2.SetupBytes>0];")
        np.testing.assert_allclose(
            val(e), [1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1],
            rtol=1e-12, atol=1e-12)

    def test_d3_viewer_fields(self):
        e = env(
            "rv=rptview('demo785.docx','pdf');"
            " rv2=rptview('demo785.html');"
            " pv=pptview('demo785.pptx');"
            " s=[rv.Viewed rv.Convert rv.FileExists"
            " strcmp(rv.ViewerName,'PDF viewer')"
            " length(rv.PlannedPdfPath) rv.PdfExists"
            " strcmp(rv2.ViewerName,'browser')"
            " length(rv2.PlannedPdfPath)"
            " pv.Viewed pv.Convert"
            " strcmp(pv.ViewerName,'PowerPoint')"
            " length(pv.PlannedPdfPath)];")
        np.testing.assert_allclose(
            val(e),
            [0, 1, 0, 1, 11, 0, 1, 0, 0, 0, 1, 11],
            rtol=1e-12, atol=1e-12)

    def test_d4_lists_and_options(self):
        e = env(
            "a=rptconvert('-formatlist');"
            " b=rptconvert('-templatelist','pdf');"
            " c=rptconvert('-stylesheetlist','html');"
            " d=rptconvert('demo785.xml','docx','tmpl785',"
            "'-verbose');"
            " s=[a.ListCount strcmp(a.List{1,1},'rtf')"
            " strcmp(a.List{2,1},'db') a.ListComplete"
            " b.ListCount b.RegistryQueried c.ListCount"
            " d.Verbose d.View d.FormatKnown"
            " d.TemplateKnown length(d.OutputPath)"
            " d.Converted];")
        np.testing.assert_allclose(
            val(e),
            [2, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 12, 0],
            rtol=1e-12, atol=1e-12)

    def test_d5_docview_operations(self):
        e = env(
            "dv=docview('demo785.docx','updatefields',"
            "'convertdocxtopdf','closeapp');"
            " s=[dv.Status dv.ExecutedOps dv.NumOps"
            " length(dv.Operations)"
            " strcmp(dv.Operations{1},'updatefields')"
            " length(dv.Platform)>0"
            " dv.SofficeAvailable>=0 dv.FileExists];")
        np.testing.assert_allclose(
            val(e), [0, 0, 3, 3, 1, 1, 1, 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_rpt2api_skeleton(self):
        e = env(
            "ra=rpt2api('demo785.rpt','out785.m',"
            "'OpenScript',1);"
            " s=[ra.Converted ra.Written ra.Skeleton"
            " ra.ComponentsConverted ra.ProgramLines"
            " ra.ProgramLength>0 ra.SourceExists"
            " ra.TargetExists ra.OpenScript];")
        np.testing.assert_allclose(
            val(e), [0, 0, 1, 0, 3, 1, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d7_format_unknown_and_findfile(self):
        e = env(
            "h=report('demo785.rpt');"
            " p=findFile('ext/compat/ext_compat785',"
            "'FileExtensions',{'py'});"
            " q=findFile('demo785none','FileMustExist',0);"
            " s=[h.FormatCode length(h.Format) h.SetupRead"
            " length(h.OutputPath) length(p)>0"
            " length(q)>0];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 0, 1, 1],
            rtol=1e-12, atol=1e-12)
        self.assertTrue(
            e["p"].endswith("ext_compat785.py"))

    def test_d8_utils_work(self):
        link = "mw_" + hashlib.md5(b"home").hexdigest()
        e = env(
            "a=normalizeString('  a sample string ');"
            " b=makeSingleLineText({'Thomas785',"
            "'Developer'},' ');"
            " c=capitalizeFirstChar('abc785');"
            f" d=normalizeLinkID('home');"
            " s=[strcmp(a,'a sample string')"
            " strcmp(b,'Thomas785 Developer')"
            " strcmp(c,'Abc785')"
            f" strcmp(d,'{link}') length(d)];")
        np.testing.assert_allclose(
            val(e), [1, 1, 1, 1, 35],
            rtol=1e-12, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "t=normalizeString(); s=length(t);",
                "t=capitalizeFirstChar(42); s=length(t);",
                "t=normalizeLinkID(); s=length(t);",
                "t=findFile('demo785none'); s=length(t);",
                "t=findFile('x785','Bogus785',1);"
                " s=length(t);",
                "t=findFile('x785','FileMustExist',2);"
                " s=length(t);",
                "t=makeSingleLineText('a785','-','x');"
                " s=length(t);",
                "h=rptconvert('demo785.xml','pdf','t785',"
                "'-bogus785'); s=h.Converted;",
                "h=pptview('demo785.pptx','pdf');"
                " s=h.Viewed;",
                "h=docview('demo785.docx','bogusop');"
                " s=h.Status;"):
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

        ops_pool = ["updatefields", "updatedocxfields",
                    "convertdocxtopdf", "showdocxaspdf",
                    "unlinkdocxsubdoc", "printdoc",
                    "savedoc", "closedoc", "closeapp"]
        viewer_len = {"html": 7, "html-file": 7,
                      "docx": 4, "pdf": 10}
        for seed in (785, 1785, 2785):
            rng = random.Random(seed)
            for case in range(60):
                word = "w" + "".join(
                    rng.choice("abcXYZ09")
                    for _ in range(rng.randint(1, 8)))
                fmt = rng.choice(
                    ["html", "html-file", "docx", "pdf"])
                mode = rng.choice(
                    ["-domformatlist", "-templatelist",
                     "-formatlist", "-stylesheetlist"])
                list_count = {"-domformatlist": 4,
                              "-formatlist": 2}.get(mode, 0)
                opt = rng.choice(
                    ["-view", "-quiet", "-verbose"])
                ops = rng.sample(ops_pool,
                                 rng.randint(0, 4))
                setup = word + ".rpt"
                doc = word + ".docx"
                xml = word + ".xml"
                # independent closed-form reference
                out_ext = {"html": "html",
                           "html-file": "html",
                           "docx": "docx",
                           "pdf": "pdf"}[fmt]
                norm = word + " x785"
                single = word + "-y785"
                cap = word[:1].upper() + word[1:]
                link = "mw_" + hashlib.md5(
                    word.encode()).hexdigest()
                found_len = len(os.path.abspath(word))
                want = [
                    # report / setedit
                    0, 0, 0, 0, len(setup),
                    0, 0,
                    # rptview(doc, fmt)
                    0, int(fmt == "pdf"), viewer_len[fmt],
                    len(word) + 4 if fmt == "pdf" else 0,
                    # pptview
                    0, 0, len(word) + 4,
                    # rptconvert list + conversion
                    list_count, 0,
                    len(word) + 1 + len(out_ext),
                    int(opt == "-view"),
                    int(opt == "-quiet"),
                    int(opt == "-verbose"), 0,
                    # docview
                    0, len(ops), 0,
                    # rpt2api
                    0, 0, 3, len(word) + 2,
                    # utils
                    len(norm), 1, len(single), 1,
                    len(cap), 1, 35, 1, found_len,
                ]
                ops_src = "".join(f",'{o}'" for o in ops)
                src = (
                    f"r1=report('{setup}');"
                    f" se=setedit('{setup}');"
                    f" rv=rptview('{doc}','{fmt}');"
                    f" pv=pptview('{word}.pptx');"
                    f" rc1=rptconvert('{mode}');"
                    f" rc2=rptconvert('{xml}','{fmt}',"
                    f"'tmpl785','{opt}');"
                    f" [st,msg]=docview('{doc}'{ops_src});"
                    f" dv=docview('{doc}'{ops_src});"
                    f" ra=rpt2api('{setup}');"
                    f" a=normalizeString('  {word}   x785 ');"
                    f" b=makeSingleLineText("
                    f"{{'{word}','y785'}},'-');"
                    f" c=capitalizeFirstChar('{word}');"
                    f" d=normalizeLinkID('{word}');"
                    f" p=findFile('{word}',"
                    f"'FileMustExist',0);"
                    " s=[r1.Generated r1.SetupExists"
                    " r1.FormatCode r1.SetupRead"
                    " r1.SetupLength se.Opened"
                    " se.ExplorerOpen"
                    " rv.Viewed rv.Convert"
                    " length(rv.ViewerName)"
                    " length(rv.PlannedPdfPath)"
                    " pv.Viewed pv.Convert"
                    " length(pv.PlannedPdfPath)"
                    " rc1.ListCount rc1.ListComplete"
                    " length(rc2.OutputPath)"
                    " rc2.View rc2.Quiet rc2.Verbose"
                    " rc2.Converted"
                    " st dv.NumOps dv.ExecutedOps"
                    " ra.Converted ra.Written"
                    " ra.ProgramLines ra.TargetLength"
                    " length(a) strcmp(a,'" + norm + "')"
                    " length(b) strcmp(b,'" + single + "')"
                    " length(c) strcmp(c,'" + cap + "')"
                    " length(d) strcmp(d,'" + link + "')"
                    " length(p)];")
                e = env(src)
                check(val(e), want)
                cases += 1
        print(f"fuzz785 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 3000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_rptconvert_output_shape(self):
        # documented rptconvert returns a path character
        # vector (or a list cell matrix); here a struct
        # with OutputPath/List fields (D1)
        e = env("h=rptconvert('demo785.xml','pdf');"
                " s=strcmp(class(h),'char');")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_real_generation(self):
        # documented report(setup) generates a report and
        # setedit opens the Report Explorer; nothing runs
        # (D2)
        e = env("h=report('demo785.rpt'); s=h.Generated;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_real_viewers(self):
        # documented rptview/pptview display in a real
        # viewer and convert docx/pptx to PDF; Viewed is
        # 0 (D3)
        e = env("h=rptview('demo785.docx','pdf');"
                " s=h.Viewed;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_complete_registry_lists(self):
        # documented -templatelist/-stylesheetlist return
        # the real template/stylesheet registry; here an
        # empty honest list (D4)
        e = env("h=rptconvert('-templatelist','pdf');"
                " s=h.ListCount;")
        self.assertGreater(val(e)[0], 0)

    @unittest.expectedFailure
    def test_pin_word_operations(self):
        # documented docview operations run in Word
        # (Windows) / soffice; Status stays 0 (D5)
        e = env("h=docview('demo785.docx',"
                "'convertdocxtopdf','closeapp');"
                " s=h.Status;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_rpt2api_file(self):
        # documented rpt2api writes a .m program file;
        # here an in-memory skeleton only (D6)
        e = env("h=rpt2api('demo785.rpt'); s=h.Written;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_setup_file_read(self):
        # documented report reads generation options
        # (format, location) from the setup file itself;
        # FormatCode stays 0 unknown (D7)
        e = env("h=report('demo785.rpt');"
                " s=h.FormatCode;")
        self.assertGreater(val(e)[0], 0)

    @unittest.expectedFailure
    def test_pin_dotted_api(self):
        # documented mlreportgen.report.Report /
        # mlreportgen.dom.Document / mlreportgen.ppt.*
        # / mlreportgen.utils.* remain absent (D8)
        e = env("s=mlreportgen.report.Report"
                "('demo785','pdf');")
        self.assertIn("s", e)


if __name__ == "__main__":
    unittest.main()
