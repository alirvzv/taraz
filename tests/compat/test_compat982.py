#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 982 AVEVA PI Server Access compat
(Lane 1).

D1-D8 from fuzz979-fa.md, half-closed honestly in
ext_compat982.py.  Six documented absent remainders
of step 979 are taken (findElementByName,
findElementByPath, findElementByTemplate,
findAttributeByPath, getRootElements,
listSupportedUnits); absence of all six verified
against mr.BUILTINS before building, total 7124 at
the check (moving with parallel lanes; this file
adds exactly 6).  The family has no further
documented plain absent name: the step-979 recount
gave 19 unique names (8 built then, these 6
remainders, 5 already present getChildren,
getParent, read, write, readHistory, not rebuilt)
-- plus 8 overrides of the step-979 names.  The
step-979 fuzz basket is preserved exactly, including
argument counts, and only real measurable behaviour
and honest fields were added.  No success is faked:
Launched/Connected are always 0, no AVEVA PI server
is connected, no PI Asset Framework or PI Data
Archive client is created, no database, element,
attribute, tag or unit is read or searched and no
viewer is opened (HasAvevaPIAccess is 0).  The
setters really store in this process's compat
registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (target-name/record counts).  D1 half:
Message, real Kind/Mode/Engine text and compat
counts; single outputs stay registry structs, not
the documented PI Asset Framework client (pinned).
D2 half: honest zero HasListedDatabases, real
NumListDatabasesSets echo and compat store; no AF
database listed (pinned).  D3 half: honest zero
HasSelectedDatabase, real NumSelectDatabaseSets echo
and compat store; no AF database connected (pinned).
D4 half: honest zero HasRetrievedElement, real
NumGetElementSets echo and compat store; no parent
element read (pinned).  D5 half: honest zero
HasRetrievedAttributes, real NumGetAttributesSets
echo and compat store; no AF attribute read
(pinned).  D6 half: honest zero HasCreatedPiClient,
real NumPiclientSets echo and compat store; no PI
Data Archive client created and documented
client-object syntax not taken (pinned).  D7 half:
honest zero HasListedTags, real NumTagsSets echo and
compat store; no PI tag read (pinned).  D8 half:
honest zero HasOpenedViewer, real NumViewerSets echo
and compat store, six documented names built and
storing in the compat registry and computing on
data, no documented plain absent name left in the
family; nothing launched or connected (pinned).
Labelled guesses are in the ext_compat982.py
docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("findElementByName findElementByPath "
       "findElementByTemplate findAttributeByPath "
       "getRootElements listSupportedUnits").split()
OVERRIDES = ("afclient listDatabases selectDatabase "
       "getElement getAttributes piclient tags "
       "viewer").split()
PRESENT = ("getChildren getParent read write "
       "readHistory").split()
REJECTED = ("findElementByNames findElementByPaths "
       "findElementByTemplates findAttributeByPaths "
       "getRootElementss listSupportedUnitss "
       "findElementByNamex findElementByPathx "
       "findElementByTemplatex findAttributeByPathx "
       "getRootElementsx listSupportedUnitsx").split()
MODES = ["Afclient", "ListDatabases", "SelectDatabase",
         "GetElement", "GetAttributes", "Piclient",
         "Tags", "Viewer"]
SPECIFIC = [
    ("HasCreatedAfClient", "NumAfclientSets"),
    ("HasListedDatabases", "NumListDatabasesSets"),
    ("HasSelectedDatabase", "NumSelectDatabaseSets"),
    ("HasRetrievedElement", "NumGetElementSets"),
    ("HasRetrievedAttributes", "NumGetAttributesSets"),
    ("HasCreatedPiClient", "NumPiclientSets"),
    ("HasListedTags", "NumTagsSets"),
    ("HasOpenedViewer", "NumViewerSets"),
]
NEW_SPECIFIC = [
    ("NumFindElementByNameSets",
     "HasFoundElementByName",
     "FindElementByNameSetsSet"),
    ("NumFindElementByPathSets",
     "HasFoundElementByPath",
     "FindElementByPathSetsSet"),
    ("NumFindElementByTemplateSets",
     "HasFoundElementByTemplate",
     "FindElementByTemplateSetsSet"),
    ("NumFindAttributeByPathSets",
     "HasFoundAttributeByPath",
     "FindAttributeByPathSetsSet"),
    ("NumGetRootElementsSets",
     "HasRetrievedRootElements",
     "GetRootElementsSetsSet"),
    ("NumListSupportedUnitsSets",
     "HasListedSupportedUnits",
     "ListSupportedUnitsSetsSet"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat982(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 6)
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
                f" {v}.HasAvevaPIAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1, len("AvevaPI")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([0, 1], 982101, 4)

    def test_d2_listdatabases_fields(self):
        self._pair([1], 982102, 3)

    def test_d3_selectdatabase_fields(self):
        self._pair([2], 982103, 2)

    def test_d4_getelement_fields(self):
        self._pair([3], 982104, 4)

    def test_d5_getattributes_fields(self):
        self._pair([4], 982105, 5)

    def test_d6_piclient_fields(self):
        self._pair([5], 982106, 5)

    def test_d7_tags_fields(self):
        self._pair([6, 7], 982108, 2)

    def test_d8_plain_names_work(self):
        # no documented plain absent name is left in
        # the family; the five already-present names
        # stay present and were not rebuilt
        self.assertEqual(len(PRESENT), 5)
        for n in PRESENT:
            self.assertIn(n, mr.BUILTINS)
        targets = ["tgt982a", "tgt982bb", "tgt982ccc",
                   "tgt982dddd", "tgt982eeeee",
                   "tgt982ffffff"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 982201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasAvevaPIAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=findElementByName(123,3); s=h.TargetNameLength;",
                "h=findElementByName('',3); s=h.TargetNameLength;",
                "h=findElementByName('a',-1); s=h.NumFindElementByNameSets;",
                "h=findElementByPath('a',-1); s=h.NumFindElementByPathSets;",
                "h=findElementByTemplate('a',-1); s=h.NumFindElementByTemplateSets;",
                "h=findAttributeByPath('a',-1); s=h.NumFindAttributeByPathSets;",
                "h=getRootElements('a',-1); s=h.NumGetRootElementsSets;",
                "h=listSupportedUnits('a',-1); s=h.NumListSupportedUnitsSets;",
                "h=findElementByPath('',2); s=h.NumFindElementByPathSets;",
                "h=findElementByPath('a',1.5); s=h.NumFindElementByPathSets;",
                "h=findElementByTemplate(123,1); s=h.NumFindElementByTemplateSets;",
                "h=findAttributeByPath('a'); s=h.NumFindAttributeByPathSets;",
                "h=findAttributeByPath('a',2,3); s=h.NumFindAttributeByPathSets;",
                "h=afclient(0,4); s=h.Stored;",
                "h=viewer(2,-1); s=h.Stored;",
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
            # step-979 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("AvevaPI"),
                    1, count, 2 * count, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 1,
                    len(kind), len("AvevaPI"),
                    1] + specific

        targets = ["tgt982a", "tgt982bb", "tgt982ccc",
                   "tgt982dddd", "tgt982eeeee",
                   "tgt982ffffff"]

        for si, seed in enumerate((982, 1982, 2982)):
            rng = random.Random(seed)
            for case in range(60):
                m = 982000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [982000 + si * 1000 + case
                          + i * 10000 for i in range(6)]
                want = []
                for i in range(8):
                    want += basket(
                        i + 1, m, p, i + 1,
                        OVERRIDES[i], MODES[i], [0, m])
                for i in range(6):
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
                      " {v}.HasCompatStreaming"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasAvevaPIAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatStreaming"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasAvevaPIAccess"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                fields += " " + " ".join(
                    nw.format(v=v)
                    + f" {v}.TargetNameLength"
                    f" {v}.{NEW_SPECIFIC[i][0]}"
                    f" {v}.{NEW_SPECIFIC[i][1]}"
                    f" {v}.{NEW_SPECIFIC[i][2]}"
                    for i, v in enumerate("ijklmn"))
                src_code = "".join(
                    f" {v}={OVERRIDES[i]}({m},{p});"
                    for i, v in enumerate("abcdefgh"))
                src_code += "".join(
                    f" {v}={NEW[i]}"
                    f"('{targets[i]}',{counts[i]});"
                    for i, v in enumerate("ijklmn"))
                src_code += f" s=[{fields}];"
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz982 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=afclient(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_listdatabases(self):
        e = env("h=listDatabases(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_selectdatabase(self):
        e = env("h=selectDatabase(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_getelement(self):
        e = env("h=getElement(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_getattributes(self):
        e = env("h=getAttributes(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_piclient(self):
        e = env("h=piclient(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_tags(self):
        e = env("h=tags(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=findElementByName('tgt982z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

if __name__ == "__main__":
    unittest.main()
