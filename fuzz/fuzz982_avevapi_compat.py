#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 982 three-seed differential fuzzer (Lane 1):
AVEVA PI Server Access compat, half-closing D1-D8
of step 979 (fuzz979-fa.md) in ext_compat982.py.  The
step-979 basket is preserved exactly (verified first
below over its full 270 cases / 25920 elements) and
only real measurable behaviour and honest fields were
added.  Six new documented names, all documented
absent remainders of step 979: findElementByName,
findElementByPath, findElementByTemplate,
findAttributeByPath, getRootElements,
listSupportedUnits; the family has no further
documented plain absent name (step-979 recount: 19
unique names = 8 built then + 6 remainders taken
here + 5 already present getChildren, getParent,
read, write, readHistory, which were not rebuilt).
No success is faked: Launched/Connected and
HasAvevaPIAccess are always 0, no AVEVA PI server is
connected, no PI Asset Framework or PI Data Archive
client is created, no database, element, attribute,
tag or unit is read or searched and no viewer is
opened.
The independent reference below is pure-Python closed
form; it does not import the ext module.
"""
import random
import sys

import numpy as np

import mr

OVERRIDES = ("afclient listDatabases selectDatabase "
             "getElement getAttributes piclient tags "
             "viewer").split()
NEW = ("findElementByName findElementByPath "
       "findElementByTemplate findAttributeByPath "
       "getRootElements listSupportedUnits").split()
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
BASKET_FIELDS = ("TypeCode NumArgs Dim1 Dim2 "
                 "TotalParams Checksum Stored NumModels "
                 "NumType Launched Connected "
                 "Simulated").split()


def csum(s):
    return sum(ord(c) for c in s)


def basket_row(code, dim1, dim2, count):
    # step-979 basket row, exactly as fuzz979_avevapi.py
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000 + dim2 * 10
            + total,
            1, count, 1, 0, 0, 1]


def basket(code, dim1, dim2, count, kind, mode,
           specific):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000
            + dim2 * 10 + total,
            1, count, 1, 0, 0, 1,
            len(kind), len(mode),
            len("AvevaPI"),
            1, count, 2 * count, 0, 0, 1] + specific


def new_row(code, nargs, dim1, dim2, total, texts,
            extra_sum, kind, specific):
    return [code, nargs, dim1, dim2, total,
            code * 100000 + dim1 * 1000
            + dim2 * 10 + total
            + sum(csum(t) for t in texts)
            + extra_sum,
            1, 1, 1, 0, 0, 0, 0, 1,
            len(kind), len("AvevaPI"),
            1] + specific


def check_basket():
    # previous fuzz979 basket intact: same seeds, case
    # count, dimension pairs and fields as fuzz979
    cases = elements = mismatches = 0
    for si, seed in enumerate((979, 1979, 2979)):
        rng = random.Random(seed)
        for case in range(90):
            m = 9000 + si * 1000 + case
            p = rng.randint(0, 8)
            want = []
            for code in range(1, 9):
                want += basket_row(code, m, p, code)
            fields = " ".join(
                f"{v}.{f}" for v in "abcdefgh"
                for f in BASKET_FIELDS)
            calls = "; ".join(
                f"{v}={n}({m},{p})"
                for v, n in zip("abcdefgh", OVERRIDES))
            src = f"{calls}; s=[{fields}];"
            got = np.asarray(
                mr.run_source(src).env["s"],
                dtype=float).ravel()
            want = np.asarray(want, dtype=float)
            elements += want.size
            if got.shape != want.shape or not np.allclose(
                    got, want, rtol=1e-9, atol=1e-10):
                mismatches += 1
                if mismatches <= 3:
                    print("basket mismatch", got, want)
            cases += 1
    print(f"fuzz979-basket cases={cases} "
          f"elements={elements} "
          f"mismatches={mismatches}")
    return mismatches


def main():
    basket_mismatches = check_basket()
    cases = elements = mismatches = 0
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
            src = "".join(
                f" {v}={OVERRIDES[i]}({m},{p});"
                for i, v in enumerate("abcdefgh"))
            src += "".join(
                f" {v}={NEW[i]}"
                f"('{targets[i]}',{counts[i]});"
                for i, v in enumerate("ijklmn"))
            src += f" s=[{fields}];"
            got = np.asarray(
                mr.run_source(src).env["s"],
                dtype=float).ravel()
            want = np.asarray(want, dtype=float)
            elements += want.size
            if got.shape != want.shape or not np.allclose(
                    got, want, rtol=1e-9, atol=1e-10):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", got, want)
            cases += 1
    print(f"fuzz982 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if (mismatches == 0
                 and basket_mismatches == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
