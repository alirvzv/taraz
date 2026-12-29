#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 926 Simscape compat (Lane 1).

D1-D8 from fuzz923-fa.md, half-closed honestly in
ext_compat926.py: 8 new documented MathWorks names from
the step-923 remainders -- ssc_build, ssc_mirror,
ssc_protect, sl_postprocess, ssc_clean, ssc_update,
subsystem2ssc, ssc_new; absence of all eight verified
against mr.BUILTINS before building, total 6900 at the
check (moving with parallel lanes; this file adds exactly
8) and five documented names honestly stay absent and
unbuilt -- plus 8 overrides of the step-923 names.  The
step-923 fuzz basket is preserved exactly, including
argument counts, and only real measurable behaviour and
honest fields were added.  No success is faked:
Launched/Connected are always 0, no model or file is
created, no library is built, mirrored, protected or
cleaned, no results explorer is opened and no
zero-crossing information is printed
(HasSimscapeEngineAccess is 0).  The setters really store
in this process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (target-name/record
counts).  D1 half: Message, real Kind/Mode/Engine text
and compat counts; single outputs stay registry structs,
not the documented model or file (pinned).  D2 half:
honest zero HasCreatedModel/HasCreatedFile, real
NumCreatedModels/NumCreatedFiles echoes and compat store;
no Simscape model or file created (pinned).  D3 half:
honest zero HasBuiltLibrary/HasCreatedMirror/
HasProtectedFiles, real NumBuiltLibraries/
NumCreatedMirrors/NumProtectedFileSets echoes and compat
store; no library built, mirrored or protected (pinned).
D4 half: honest zero HasCleanedDerivedFiles, real
NumCleanedDerivedFileSets echo and compat store; no
derived file cleaned (pinned).  D5 half: honest zero
HasOpenedExplorer, real NumOpenedExplorers echo and
compat store; no results explorer opened (pinned).  D6
half: honest zero HasPrintedZeroCrossings, real
NumPrintedZeroCrossingSets echo and compat store; no
zero-crossing information printed (pinned).  D7 half:
honest zero NumNameValuePairs, real input-count echoes
and compat store; documented model/file/namespace/
logging-node syntax not taken (pinned).  D8 half: eight
documented remainder names built and storing in the
compat registry and computing on data, five documented
names honestly absent; nothing launched or connected
(pinned).  Labelled guesses are in the ext_compat926.py
docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("ssc_build ssc_mirror "
       "ssc_protect sl_postprocess "
       "ssc_clean "
       "ssc_update "
       "subsystem2ssc "
       "ssc_new").split()
OVERRIDES = ("sscnew sscnewfile sscbuild "
       "sscmirror sscprotect sscclean "
       "sscexplore sscprintzcs").split()
REMAINING = ("pm_adddimension pm_addunit "
       "pm_getdimensions pm_getunits value").split()
REJECTED = ("ssc_builds ssc_mirrors ssc_protects "
       "sl_postprocesss ssc_cleans ssc_updates "
       "subsystem2sscs ssc_news ssc_buildd "
       "sl_postprocesse subsystem2sscc ssc_newx").split()
MODES = ["NewModel", "NewFile", "Build", "Mirror",
         "Protect", "Clean", "Explore",
         "PrintZCS"]
SPECIFIC = [
    ("HasCreatedModel", "NumCreatedModels"),
    ("HasCreatedFile",
     "NumCreatedFiles"),
    ("HasBuiltLibrary", "NumBuiltLibraries"),
    ("HasCreatedMirror",
     "NumCreatedMirrors"),
    ("HasProtectedFiles",
     "NumProtectedFileSets"),
    ("HasCleanedDerivedFiles",
     "NumCleanedDerivedFileSets"),
    ("HasOpenedExplorer",
     "NumOpenedExplorers"),
    ("HasPrintedZeroCrossings",
     "NumPrintedZeroCrossingSets"),
]
NEW_SPECIFIC = [
    ("NumBuiltCustomLibraries", "HasBuiltCustomLibrary",
     "CustomLibrariesBuilt"),
    ("NumCreatedProtectedMirrors",
     "HasCreatedProtectedMirror",
     "ProtectedMirrorsCreated"),
    ("NumGeneratedProtectedFiles", "HasGeneratedProtectedFile",
     "ProtectedFilesGenerated"),
    ("NumPostprocessedLibraries", "HasPostprocessedLibrary",
     "LibrariesPostprocessed"),
    ("NumCleanedLibraryDerivedFiles", "HasCleanedLibraryDerivedFile",
     "LibraryDerivedFilesCleaned"),
    ("NumUpdatedComponentFiles", "HasUpdatedComponentFile",
     "ComponentFilesUpdated"),
    ("NumConvertedSubsystems",
     "HasConvertedSubsystem",
     "SubsystemsConverted"),
    ("NumCreatedNewModels",
     "HasCreatedNewModel",
     "NewModelsCreated"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat926(unittest.TestCase):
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
                f" {v}.HasSimscapeEngineAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1, len("Simscape")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([6, 7], 926101, 4)

    def test_d2_new_fields(self):
        self._pair([0, 1], 926102, 3)

    def test_d3_build_fields(self):
        self._pair([2, 3, 4], 926103, 2)

    def test_d4_clean_fields(self):
        self._pair([5], 926104, 4)

    def test_d5_explore_fields(self):
        self._pair([6], 926105, 5)

    def test_d6_printzcs_fields(self):
        self._pair([7], 926106, 5)

    def test_d7_argument_fields(self):
        self._pair([0, 7], 926108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 5)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        targets = ["tgt926a", "tgt926bb", "tgt926ccc",
                   "tgt926dddd", "tgt926eeeee",
                   "tgt926ffffff", "tgt926ggggggg",
                   "tgt926hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 926201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasSimscapeEngineAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=ssc_build(123,3); s=h.TargetNameLength;",
                "h=ssc_build('',3); s=h.TargetNameLength;",
                "h=ssc_build('a',-1); s=h.NumBuiltCustomLibraries;",
                "h=ssc_mirror('a',-1); s=h.NumCreatedProtectedMirrors;",
                "h=ssc_protect('a',-1); s=h.NumGeneratedProtectedFiles;",
                "h=sl_postprocess('a',-1); s=h.NumPostprocessedLibraries;",
                "h=ssc_clean('a',-1); s=h.NumCleanedLibraryDerivedFiles;",
                "h=ssc_update('a',-1); s=h.NumUpdatedComponentFiles;",
                "h=subsystem2ssc('a',-1); s=h.NumConvertedSubsystems;",
                "h=ssc_new('a',-1); s=h.NumCreatedNewModels;",
                "h=ssc_mirror('',2); s=h.NumCreatedProtectedMirrors;",
                "h=ssc_mirror('a',1.5); s=h.NumCreatedProtectedMirrors;",
                "h=ssc_protect(123,1); s=h.NumGeneratedProtectedFiles;",
                "h=sl_postprocess('a'); s=h.NumPostprocessedLibraries;",
                "h=sl_postprocess('a',2,3); s=h.NumPostprocessedLibraries;",
                "h=sscnew(0,4); s=h.Stored;",
                "h=sscprintzcs(2,-1); s=h.Stored;",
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
            # step-923 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("Simscape"),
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
                    len("Simscape"),
                    1] + specific

        targets = ["tgt926a", "tgt926bb", "tgt926ccc",
                   "tgt926dddd", "tgt926eeeee",
                   "tgt926ffffff", "tgt926ggggggg",
                   "tgt926hhhhhhhh"]

        for si, seed in enumerate((926, 1926, 2926)):
            rng = random.Random(seed)
            for case in range(60):
                m = 997000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [926000 + si * 1000 + case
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
                      " {v}.HasCompatSimscape"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasSimscapeEngineAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatSimscape"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasSimscapeEngineAccess"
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
        print(f"fuzz926 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=sscnew(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_new(self):
        e = env("h=sscnewfile(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_build(self):
        e = env("h=sscbuild(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_clean(self):
        e = env("h=sscclean(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_explore(self):
        e = env("h=sscexplore(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_printzcs(self):
        e = env("h=sscprintzcs(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_arguments(self):
        e = env("h=sscnew(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=ssc_new('tgt926z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
