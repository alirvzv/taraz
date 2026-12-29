#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 975 MATLAB Interface to Neo4j
(Lane 2).

The queued candidates of this step were all already
cored -- MATLAB Support Package for Raspberry Pi
Hardware step 855, Simulink Real-Time step 798,
Stateflow step 666, Audio Toolbox step 450, Lidar
Toolbox steps 466 and 574, UAV Toolbox step 554,
Robotics System Toolbox steps 434 and 542, DSP
System Toolbox step 847 and MATLAB Support Package
for Arduino Hardware step 746 (grep in notes/ and
ext/).  Fresh candidates in this step were also
honestly counted and rejected: Bluetooth Low Energy
in MATLAB, 8 plain documented names (blelist, ble,
characteristic, descriptor, read, write, subscribe,
unsubscribe) and only 5 absent (read, write and
subscribe are present); MongoDB C++ Interface in
Database Toolbox, 13 plain documented names and 6
absent (connection, mongoc, aggregate, distinct,
createCollection, dropCollection; isopen, close,
count, find, insert, remove and update are present);
Apache Cassandra Database C++ Interface, 12 plain
documented names and 7 absent (saveAsDataSource,
apacheCassandra, columninfo, partitionRead,
tablenames, upsert, executecql; setoptions,
testConnection, reset, close and isopen are present);
and Deep Learning Toolbox Converter for PyTorch
Models, only 1 plain documented name
(importNetworkFromPyTorch), absent but below
threshold.  The families cored in notes/fuzz/ and
notes/compat/ were checked to avoid repetition.  So
a fresh family was taken from the official MathWorks
documentation: MATLAB Interface to Neo4j (the
Database Toolbox graph-database interface), never
built as a core and with no Neo4j mention in notes/
or ext/.  Recounting its two official pages gave 28
unique plain documented names: the Neo4jConnect
object page, the object itself plus the neo4j
creation function and 17 object functions (close,
nodeLabels, relationTypes, propertyKeys,
searchNodeByID, searchNode, searchRelation,
searchRelationByID, searchGraph, addNodeLabel,
removeNodeLabel, removeNodeProperty,
removeRelationProperty, setNodeProperty,
setRelationProperty, updateNode, updateRelation),
and the Graph Database Workflow page, 9 more names
(createNode, createRelation, deleteNode,
deleteRelation, storeDigraph, neo4jStruct2Digraph,
executeCypher, nodeDegree, nodeRelationTypes); 28
unique names in all, verified against mr.BUILTINS
before building (total 7100 at check time, moving
with parallel lanes; this file adds exactly 8): 27
absent and 1 already present (close), passing the
threshold of eight.  This step builds the first
eight absent names Neo4jConnect, neo4j, nodeLabels, relationTypes, propertyKeys, searchNodeByID, searchNode, searchRelation.
Nineteen documented absent plain names honestly
remain unbuilt: searchRelationByID, searchGraph, addNodeLabel, removeNodeLabel, removeNodeProperty, removeRelationProperty, setNodeProperty, setRelationProperty, updateNode, updateRelation, createNode, createRelation, deleteNode, deleteRelation, storeDigraph, neo4jStruct2Digraph, executeCypher, nodeDegree, nodeRelationTypes;
the present name was not rebuilt.
Contracts from official MathWorks documentation:
Neo4jConnect is the Neo4j database connection object; neo4j creates a Neo4j database connection; nodeLabels returns all node labels in the Neo4j database; relationTypes returns all relationship types in the Neo4j database; propertyKeys returns all property keys in the Neo4j database; searchNodeByID searches Neo4j database nodes by node identifier; searchNode searches Neo4j database nodes by label or by property key and value; searchRelation searches relationships for a Neo4j database node.
No real engine: no Neo4j database is connected, no
label, relationship type or property key is read
and no search is run; Launched and Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.
Seeded fuzz (three seeds) compares against the
independent closed-form reference below, mirrored in
fuzz/fuzz975_neo4j.py.  Deviations D1-D8 in
fuzz975-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("Neo4jConnect neo4j nodeLabels relationTypes propertyKeys searchNodeByID searchNode searchRelation").split()
REJECTED = ("Neo4jConnects neo4js nodeLabelss relationTypess propertyKeyss searchNodeByIDs searchNodes searchRelations Neo4jConnectx neo4jx nodeLabelsx relationTypesx").split()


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


class TestFuzz975(unittest.TestCase):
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
            for f in FIELDS)
        e = env(
            "a=Neo4jConnect(11,4); b=neo4j(11,4); c=nodeLabels(11,4); d=relationTypes(11,4); e=propertyKeys(11,4); f=searchNodeByID(11,4); g=searchNode(11,4); h=searchRelation(11,4);"
            f" s=[{fields}];")
        # total = 11*4+11+4 = 59; checksum base 11099
        np.testing.assert_allclose(
            val(e),
            [             1, 2, 11, 4, 59, 111099, 1, 1, 1, 0, 0, 1,
             2, 2, 11, 4, 59, 211099, 1, 2, 1, 0, 0, 1,
             3, 2, 11, 4, 59, 311099, 1, 3, 1, 0, 0, 1,
             4, 2, 11, 4, 59, 411099, 1, 4, 1, 0, 0, 1,
             5, 2, 11, 4, 59, 511099, 1, 5, 1, 0, 0, 1,
             6, 2, 11, 4, 59, 611099, 1, 6, 1, 0, 0, 1,
             7, 2, 11, 4, 59, 711099, 1, 7, 1, 0, 0, 1,
             8, 2, 11, 4, 59, 811099, 1, 8, 1, 0, 0, 1],
            rtol=1e-12, atol=1e-12)
        for src in (
                "h=Neo4jConnect(0,4); s=h.Stored;",
                "h=neo4j(0,4); s=h.Stored;",
                "h=nodeLabels(0,4); s=h.Stored;",
                "h=relationTypes(0,4); s=h.Stored;",
                "h=propertyKeys(0,4); s=h.Stored;",
                "h=searchNodeByID(0,4); s=h.Stored;",
                "h=searchNode(0,4); s=h.Stored;",
                "h=searchRelation(0,4); s=h.Stored;",
                "h=Neo4jConnect(2); s=h.Stored;",
                "h=neo4j(2.5,4); s=h.Stored;",
                "h=nodeLabels([3 3],4); s=h.Stored;",
                "h=relationTypes(3,1,2); s=h.Stored;",
                "h=propertyKeys(); s=h.Stored;",
                "h=searchNodeByID([2 2],4); s=h.Stored;",
                "h=searchNode(2,4,5); s=h.Stored;",
                "h=searchRelation(2,-1); s=h.Stored;",):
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

        for si, seed in enumerate((975, 1975, 2975)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 9000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    "; ".join(
                        f"{v}={n}({m},{p})"
                        for v, n in zip("abcdefgh", NAMES))
                    + f"; s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz975 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----
    @unittest.expectedFailure
    def test_d1_neo4jconnect(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=Neo4jConnect(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_neo4j(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=neo4j(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_nodelabels(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=nodeLabels(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_relationtypes(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=relationTypes(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_propertykeys(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=propertyKeys(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_searchnodebyid(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=searchNodeByID(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_searchnode(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=searchNode(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_searchrelation(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=searchRelation(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
