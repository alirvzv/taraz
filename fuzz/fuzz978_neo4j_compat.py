#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 978 three-seed differential fuzzer (Lane 1):
MATLAB Interface to Neo4j compat, half-closing D1-D8
of step 975 (fuzz975-fa.md) in ext_compat978.py.  The
step-975 basket is preserved exactly (verified first
below over its full 270 cases / 25920 elements) and
only real measurable behaviour and honest fields were
added.  Eight new documented names, all documented
absent remainders of step 975: searchRelationByID,
searchGraph, addNodeLabel, removeNodeLabel,
removeNodeProperty, removeRelationProperty,
setNodeProperty, setRelationProperty; eleven further
documented plain names honestly stay absent
(updateNode, updateRelation, createNode,
createRelation, deleteNode, deleteRelation,
storeDigraph, neo4jStruct2Digraph, executeCypher,
nodeDegree, nodeRelationTypes).  No success is faked:
Launched/Connected and HasNeo4jAccess are always 0,
no Neo4j database is connected, no Neo4jConnect
object is created, no node label, relationship type
or property key is read, no node, relationship or
subgraph is searched and no label or property is
added, removed or set.
The independent reference below is pure-Python closed
form; it does not import the ext module.
"""
import random
import sys

import numpy as np

import mr

OVERRIDES = ("Neo4jConnect neo4j nodeLabels "
             "relationTypes propertyKeys searchNodeByID "
             "searchNode searchRelation").split()
NEW = ("searchRelationByID searchGraph addNodeLabel "
       "removeNodeLabel removeNodeProperty "
       "removeRelationProperty setNodeProperty "
       "setRelationProperty").split()
MODES = ["Neo4jConnect", "Neo4j", "NodeLabels",
         "RelationTypes", "PropertyKeys",
         "SearchNodeByID", "SearchNode",
         "SearchRelation"]
SPECIFIC = [
    ("HasCreatedNeo4jConnectObject",
     "NumNeo4jConnectSets"),
    ("HasConnectedNeo4jDatabase", "NumNeo4jSets"),
    ("HasReadNodeLabels", "NumNodeLabelsSets"),
    ("HasReadRelationTypes", "NumRelationTypesSets"),
    ("HasReadPropertyKeys", "NumPropertyKeysSets"),
    ("HasSearchedNodeByID", "NumSearchNodeByIDSets"),
    ("HasSearchedNode", "NumSearchNodeSets"),
    ("HasSearchedRelation", "NumSearchRelationSets"),
]
NEW_SPECIFIC = [
    ("NumSearchRelationByIDSets",
     "HasSearchedRelationByID",
     "SearchRelationByIDSetsSet"),
    ("NumSearchGraphSets", "HasSearchedGraph",
     "SearchGraphSetsSet"),
    ("NumAddNodeLabelSets", "HasAddedNodeLabel",
     "AddNodeLabelSetsSet"),
    ("NumRemoveNodeLabelSets", "HasRemovedNodeLabel",
     "RemoveNodeLabelSetsSet"),
    ("NumRemoveNodePropertySets",
     "HasRemovedNodeProperty",
     "RemoveNodePropertySetsSet"),
    ("NumRemoveRelationPropertySets",
     "HasRemovedRelationProperty",
     "RemoveRelationPropertySetsSet"),
    ("NumSetNodePropertySets", "HasSetNodeProperty",
     "SetNodePropertySetsSet"),
    ("NumSetRelationPropertySets",
     "HasSetRelationProperty",
     "SetRelationPropertySetsSet"),
]
BASKET_FIELDS = ("TypeCode NumArgs Dim1 Dim2 "
                 "TotalParams Checksum Stored NumModels "
                 "NumType Launched Connected "
                 "Simulated").split()


def csum(s):
    return sum(ord(c) for c in s)


def basket_row(code, dim1, dim2, count):
    # step-975 basket row, exactly as fuzz975_neo4j.py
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
            len("Neo4j"),
            1, count, 2 * count, 0, 0, 1] + specific


def new_row(code, nargs, dim1, dim2, total, texts,
            extra_sum, kind, specific):
    return [code, nargs, dim1, dim2, total,
            code * 100000 + dim1 * 1000
            + dim2 * 10 + total
            + sum(csum(t) for t in texts)
            + extra_sum,
            1, 1, 1, 0, 0, 0, 0, 1,
            len(kind), len("Neo4j"),
            1] + specific


def check_basket():
    # previous fuzz975 basket intact: same seeds, case
    # count, dimension pairs and fields as fuzz975
    cases = elements = mismatches = 0
    for si, seed in enumerate((975, 1975, 2975)):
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
    print(f"fuzz975-basket cases={cases} "
          f"elements={elements} "
          f"mismatches={mismatches}")
    return mismatches


def main():
    basket_mismatches = check_basket()
    cases = elements = mismatches = 0
    targets = ["tgt978a", "tgt978bb", "tgt978ccc",
               "tgt978dddd", "tgt978eeeee",
               "tgt978ffffff", "tgt978ggggggg",
               "tgt978hhhhhhhh"]
    for si, seed in enumerate((978, 1978, 2978)):
        rng = random.Random(seed)
        for case in range(60):
            m = 978000 + si * 10000 + case * 100
            p = rng.randint(0, 8)
            counts = [978000 + si * 1000 + case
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
                  " {v}.HasCompatStreaming"
                  " {v}.NumCompatSettings"
                  " {v}.TotalNumModels"
                  " {v}.NumNameValuePairs"
                  " {v}.HasNeo4jAccess"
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
                  " {v}.HasNeo4jAccess"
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
            src = "".join(
                f" {v}={OVERRIDES[i]}({m},{p});"
                for i, v in enumerate("abcdefgh"))
            src += "".join(
                f" {v}={NEW[i]}"
                f"('{targets[i]}',{counts[i]});"
                for i, v in enumerate("ijklmnoq"))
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
    print(f"fuzz978 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if (mismatches == 0
                 and basket_mismatches == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
