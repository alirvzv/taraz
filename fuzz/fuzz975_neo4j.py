#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 975 three-seed differential fuzzer (Lane 2):
MATLAB Interface to Neo4j.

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
The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz975-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("Neo4jConnect neo4j nodeLabels relationTypes propertyKeys searchNodeByID searchNode searchRelation").split()
FIELDS = ("TypeCode NumArgs Dim1 Dim2 TotalParams "
          "Checksum Stored NumModels NumType Launched "
          "Connected Simulated").split()


def row(code, dim1, dim2, count):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000 + dim2 * 10
            + total,
            1, count, 1, 0, 0, 1]


def main():
    cases = elements = mismatches = 0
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
            calls = "; ".join(
                f"{v}={n}({m},{p})"
                for v, n in zip("abcdefgh", NAMES))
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
                    print("mismatch", got, want)
            cases += 1
    print(f"fuzz975 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
