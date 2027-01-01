#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 729 Parallel Computing compatibility
(Lane 1).

Addresses D1-D8 of fuzz726-fa.md in ext_compat729.py:
13 documented new names (codistributor2dbc, Composite,
getCodistributor, getLocalPart, globalIndices, findJob,
findTask, demote, promote, recreate, saveProfile,
saveAsProfile, backgroundPool; absence verified against
mr.BUILTINS at total 5786 before building) and 43
overrides (28 step-726 names re-registered on this
file's own registry, plus class, isa, isobject,
properties, methods, delete, gather, wait, diary, load,
size, numel, isempty, length, ndims delegating for
non-parallel inputs).  Contracts from official MathWorks
Parallel Computing Toolbox pages: parallel.Pool/Future/
Job/Cluster class names, delete(pool/job/task), method
syntax via handle fields, read-only properties, gather
as inverse of distributed/codistributed/Composite,
distributed arithmetic and indexing, codistributor2dbc
LabGrid/BlockSize/Orientation, getLocalPart and
globalIndices (documented [6 6 5 5] example), deferred
futures with observable 'queued' state and effective
cancel before fetch, in-place handle updates with
submit/cancel returning no output, findJob/findTask/
promote/demote/recreate, session-only saveProfile/
saveAsProfile, wait/diary/load, script-form batch,
parforOptions documented defaults (MaxNumWorkers Inf,
RangePartitionMethod 'auto'), tocBytes numWorkers-by-2.
4 pins removed from test_fuzz726 (D2, D3, D5, D6), 4
remain (D1, D4, D7, D8).  Real workers, the spmd
keyword block, dotted parallel.pool objects and a
persistent scheduler cannot exist here; remainders are
pinned expectedFailure below, never claimed closed.
"""
import os
import random
import tempfile
import unittest

import numpy as np

import mr

NEW = ("codistributor2dbc Composite getCodistributor "
       "getLocalPart globalIndices findJob findTask "
       "demote promote recreate saveProfile saveAsProfile "
       "backgroundPool").split()
OVERRIDES = ("parpool gcp parcluster parfeval "
             "parfevalOnAll fetchOutputs fetchNext cancel "
             "afterEach afterAll batch createJob "
             "createCommunicatingJob createTask submit "
             "distributed codistributed codistributor1d "
             "isdistributed iscodistributed redistribute "
             "ticBytes tocBytes parforOptions "
             "listAutoAttachedFiles addAttachedFiles "
             "updateAttachedFiles deleteAttachedFiles "
             "class isa isobject properties methods delete "
             "gather wait diary load size numel isempty "
             "length ndims").split()
# Gholam step1522: dropped from REJECTED (later built for documented use): partition
REJECTED = ("cancelAll poll DataQueue "
            "Constant PollableDataQueue FevalFuture").split()


def env(src):
    return mr.run_source(src).env


def get(e, key="s"):
    return np.asarray(e[key], dtype=float)


def lit(v):
    a = np.asarray(v, dtype=float).ravel()
    return "[" + " ".join(repr(float(x)) for x in a) + "]"


class TestCompat729(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 13)
        self.assertEqual(len(OVERRIDES), 43)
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

    def test_d1_pool_replace_delete(self):
        e = env("p=parpool(2); q=parpool(3);"
                " s=[p.Connected q.Connected q.NumWorkers];"
                " delete(q);")
        np.testing.assert_allclose(get(e).ravel(),
                                   [0, 1, 3])
        e = env("s=isempty(gcp('nocreate'));")
        np.testing.assert_allclose(get(e).ravel(), [1])

    def test_d2_class_methods_readonly(self):
        self.assertEqual(env("s=class(parpool(2));")["s"],
                         "parallel.Pool")
        self.assertEqual(
            env("s=class(parfeval(@(x)x,1,1));")["s"],
            "parallel.Future")
        self.assertEqual(
            env("s=class(createJob(parcluster));")["s"],
            "parallel.Job")
        self.assertEqual(env("s=class(parcluster);")["s"],
                         "parallel.Cluster")
        e = env("p=parpool(2);"
                " p.addAttachedFiles({'a.m','b.m'});"
                " p.deleteAttachedFiles('a.m');"
                " s=[numel(p.AttachedFiles)"
                " isa(p,'parallel.Pool') isobject(p)"
                " numel(methods(p))"
                " numel(properties(p))]; delete(p);")
        np.testing.assert_allclose(get(e).ravel(),
                                   [1, 1, 1, 5, 9])
        e = env("j=createJob(parcluster);"
                " j.createTask(@plus,1,{2,3}); j.submit();"
                " r=j.fetchOutputs(); s=r{1};")
        np.testing.assert_allclose(get(e).ravel(), [5])
        with self.assertRaises(Exception):
            env("p=parpool(2); p.NumWorkers=5; s=1;")
        with self.assertRaises(Exception):
            env("f=parfeval(@(x)x,1,1); f.State='x'; s=1;")
        e = env("p=parpool(2); p.IdleTimeout=45;"
                " s=p.IdleTimeout; delete(p);")
        np.testing.assert_allclose(get(e).ravel(), [45])

    def test_d3_distributed_gather_arith(self):
        e = env("d=distributed([1 2;3 4]);"
                " s=gather(d+1);")
        np.testing.assert_allclose(get(e), [[2, 3], [4, 5]])
        e = env("d=distributed([1 2;3 4]);"
                " s=[size(d) numel(d) length(d) ndims(d)"
                " isempty(d)];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [2, 2, 4, 2, 2, 0])
        e = env("d=distributed([10 20;30 40]);"
                " s=gather(d(2,1:2));")
        np.testing.assert_allclose(get(e).ravel(), [30, 40])
        e = env("d=codistributed([1 2;3 4],"
                "codistributor1d(2,[1,1]));"
                " s=getLocalPart(d);"
                " cd=getCodistributor(d); t=cd.Dimension;")
        np.testing.assert_allclose(get(e).ravel(), [1, 3])
        np.testing.assert_allclose(get(e, "t").ravel(), [2])
        # documented globalIndices example [6 6 5 5]
        e = env("cd=codistributor1d(2,[6,6,5,5],[2,22]);"
                " s=globalIndices(cd,2,3);")
        np.testing.assert_allclose(get(e).ravel(),
                                   [13, 14, 15, 16, 17])
        e = env("[a,b]=globalIndices("
                "codistributor1d(2,[6,6,5,5],[2,22]),2,2);"
                " s=[a b];")
        np.testing.assert_allclose(get(e).ravel(), [7, 12])
        e = env("cd=codistributor2dbc([2 2],2);"
                " d=codistributed(magic(4),cd);"
                " s=getLocalPart(d); t=class(cd);")
        np.testing.assert_allclose(get(e), [[16, 2], [5, 11]])
        self.assertEqual(e["t"], "codistributor2dbc")
        e = env("d=distributed([1 2;3 4]);"
                " s=gather(d');")
        np.testing.assert_allclose(get(e), [[1, 3], [2, 4]])

    def test_d5_deferred_future(self):
        e = env("f=parfeval(@(x)x+1,1,3); s=f.State;")
        self.assertEqual(e["s"], "queued")
        e = env("f=parfeval(@(x)x+1,1,3); cancel(f);"
                " s=f.State;")
        self.assertEqual(e["s"], "cancelled")
        with self.assertRaises(Exception):
            env("f=parfeval(@(x)x+1,1,3); cancel(f);"
                " s=fetchOutputs(f);")
        e = env("f=parfeval(@(x)x+1,1,3);"
                " g=afterEach(f,@(v)v*10,1);"
                " s=[fetchOutputs(g) f.Read];")
        np.testing.assert_allclose(get(e).ravel(), [40, 0])
        e = env("f=parfeval(@(x)x+1,1,3); wait(f);"
                " s=f.State; t=fetchOutputs(f);")
        self.assertEqual(e["s"], "finished")
        np.testing.assert_allclose(get(e, "t").ravel(),
                                   [4])
        e = env("f=parfeval(@(x)error('boom729'),1,3);"
                " s=f.State;")
        self.assertEqual(e["s"], "queued")
        with self.assertRaises(Exception):
            env("f=parfeval(@(x)error('boom729'),1,3);"
                " s=fetchOutputs(f);")

    def test_d6_inplace_no_output(self):
        e = env("j=createJob(parcluster);"
                " createTask(j,@plus,1,{2,3}); submit(j);"
                " s=j.State;")
        self.assertEqual(e["s"], "finished")
        e = env("j=createJob(parcluster);"
                " t=createTask(j,@plus,1,{2,3});"
                " s=numel(j.Tasks);")
        np.testing.assert_allclose(get(e).ravel(), [1])
        e = env("p=parpool(2);"
                " addAttachedFiles(p,'a.m');"
                " s=numel(p.AttachedFiles); delete(p);")
        np.testing.assert_allclose(get(e).ravel(), [1])
        e = env("f1=parfeval(@(x)x+1,1,10);"
                " [i,v]=fetchNext(f1); s=[i v f1.Read];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [1, 11, 1])

    def test_d7_background_composite(self):
        e = env("p=backgroundPool;"
                " s=p.NumWorkers>0; t=class(p);")
        self.assertEqual(get(e).ravel()[0], 1)
        self.assertEqual(e["t"], "parallel.BackgroundPool")
        e = env("c=Composite(3); s=numel(gather(c));"
                " t=class(c);")
        np.testing.assert_allclose(get(e).ravel(), [3])
        self.assertEqual(e["t"], "Composite")
        e = env("p=parpool(2); f=parfeval(p,@(x)x*2,1,4);"
                " s=fetchOutputs(f); delete(p);")
        np.testing.assert_allclose(get(e).ravel(), [8])

    def test_d8_jobs_profiles_options_batch(self):
        e = env("c=parcluster;"
                " j1=createJob(c,'Name','a729');"
                " j2=createJob(c,'Name','b729');"
                " j3=createJob(c,'Name','c729');"
                " demote(j1); jobs=findJob(c);"
                " s=numel(jobs);")
        names = [d["Name"] for d in e["jobs"].data[0]]
        self.assertEqual(names[-3:],
                         ["b729", "a729", "c729"])
        e = env("c=parcluster; j=createJob(c);"
                " createTask(j,@plus,1,{2,3});"
                " createTask(j,@times,1,{2,3});"
                " s=numel(findTask(j));"
                " [p,r,done]=findTask(j);"
                " t=numel(p); submit(j);"
                " [p2,r2,done2]=findTask(j);"
                " u=numel(done2);")
        np.testing.assert_allclose(
            [get(e).ravel()[0], get(e, "t").ravel()[0],
             get(e, "u").ravel()[0]], [2, 2, 2])
        e = env("j=createJob(parcluster);"
                " createTask(j,@plus,1,{2,3}); submit(j);"
                " j2=recreate(j); s=j2.State;"
                " submit(j2); r=fetchOutputs(j2); t=r{1};")
        self.assertEqual(e["s"], "pending")
        np.testing.assert_allclose(get(e, "t").ravel(), [5])
        e = env("c=parcluster; c.NumWorkers=2;"
                " saveAsProfile(c,'taraz729prof');"
                " c2=parcluster('taraz729prof');"
                " s=c2.NumWorkers;")
        np.testing.assert_allclose(get(e).ravel(), [2])
        e = env("o=parforOptions(parcluster);"
                " s=[o.MaxNumWorkers"
                " numel(o.AttachedFiles)];"
                " t=o.RangePartitionMethod;")
        self.assertTrue(np.isinf(get(e).ravel()[0]))
        self.assertEqual(e["t"], "auto")
        with self.assertRaises(Exception):
            env("o=parforOptions(parcluster,"
                "'RangePartitionMethod','fixed'); s=1;")
        e = env("p=parpool(3); st=ticBytes(p);"
                " b=tocBytes(p,st); s=size(b); delete(p);")
        np.testing.assert_allclose(get(e).ravel(), [3, 2])
        # script-form batch + wait + load + diary
        with tempfile.TemporaryDirectory() as td:
            with open(os.path.join(td, "script729.m"),
                      "w", encoding="utf-8") as fh:
                fh.write("x729 = 41 + 1;\n")
            old = os.getcwd()
            os.chdir(td)
            try:
                e = env("j=batch('script729'); wait(j);"
                        " diary(j); load(j); s=x729;")
            finally:
                os.chdir(old)
        np.testing.assert_allclose(get(e).ravel(), [42])

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0

        def check(got, want):
            nonlocal elements, mismatches
            g = np.asarray(got, dtype=float)
            w = np.asarray(want, dtype=float)
            elements += w.size
            if g.shape != w.shape or not np.allclose(
                    g, w, rtol=1e-9, atol=1e-9):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", g.shape, w.shape,
                          g.ravel()[:4], w.ravel()[:4])

        for seed in (729, 1729, 2729):
            rng = random.Random(seed)
            for case in range(60):
                n = rng.randint(1, 4)
                m = rng.randint(2, 6)
                x = np.array([rng.uniform(-3, 3)
                              for _ in range(m)])
                a = rng.uniform(-5, 5)
                part = [m // 2, m - m // 2]
                src = (
                    f"p=parpool({n}); x={lit(x)};"
                    f" d=distributed(x);"
                    f" y=gather(d+({a!r}));"
                    f" cd=codistributed(x,"
                    f"codistributor1d(2,[{part[0]},"
                    f"{part[1]}]));"
                    " lp=getLocalPart(cd);"
                    " gi=globalIndices(cd,2,2);"
                    f" f=parfeval(@(v) v.^2,1,x);"
                    " st0=f.State;"
                    " g=afterEach(f,@max,1);"
                    " mx=fetchOutputs(g);"
                    " j=createJob(parcluster);"
                    f" createTask(j,@plus,1,"
                    f"{{{a!r},{a!r}}});"
                    " submit(j); jr=fetchOutputs(j);"
                    " o=parforOptions(parcluster);"
                    " b=tocBytes(p);"
                    f" c=Composite({n});"
                    " s=1; delete(p);")
                e = env(src)
                check(e["y"], (x + a).reshape(1, -1))
                check(e["lp"], x[:part[0]].reshape(1, -1))
                check(e["gi"], [list(range(part[0] + 1,
                                           m + 1))])
                check([[1 if e["st0"] == "queued" else 0]],
                      [[1]])
                check(e["mx"], [[np.max(x ** 2)]])
                check(e["jr"].data[0][0], [[2 * a]])
                check([[1 if e["j"].data[0][0]["State"]
                        == "finished" else 0]], [[1]])
                check(e["o"].data[0][0]["MaxNumWorkers"],
                      [[np.inf]])
                check(e["b"], np.zeros((n, 2)))
                check([[len(e["c"].data[0][0]["Values"]
                             .data)]], [[n]])
                cases += 1
        print(f"compat729 cases={cases} "
              f"elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 150)

    # ---- remainders (documented ideal, currently failing) ----
    @unittest.expectedFailure
    def test_r_d1_real_workers(self):
        e = env("p=parpool(2);"
                " f=parfevalOnAll(@() feature('getpid'),1);"
                " c=fetchOutputs(f);"
                " s=double(c{1}~=c{2}); delete(p);")
        np.testing.assert_allclose(get(e).ravel(), [1])

    @unittest.expectedFailure
    def test_r_d4_spmd_block(self):
        e = env("spmd, s=spmdIndex; end")
        np.testing.assert_allclose(get(e).ravel(), [1])

    @unittest.expectedFailure
    def test_r_d7_dotted_dataqueue(self):
        e = env("q=parallel.pool.DataQueue; s=class(q);")
        self.assertEqual(e["s"], "parallel.pool.DataQueue")

    @unittest.expectedFailure
    def test_r_d8_arbitrary_profile_scheduler(self):
        e = env("c=parcluster('MyClusterProfile');"
                " j=createJob(c); submit(j);"
                " c2=parcluster('MyClusterProfile');"
                " s=numel(c2.Jobs);")
        self.assertGreater(get(e).ravel()[0], 0)

    @unittest.expectedFailure
    def test_r_d5_running_state(self):
        # background execution: running observable, pause
        # does not block the client at creation
        e = env("f=parfeval(@() pause(1),0); s=f.State;")
        self.assertEqual(e["s"], "running")

    @unittest.expectedFailure
    def test_r_d6_alias_snapshot(self):
        # a second snapshot object sees the shutdown
        e = env("p=parpool(2); q=gcp('nocreate');"
                " delete(p); s=q.Connected;")
        np.testing.assert_allclose(get(e).ravel(), [0])

    @unittest.expectedFailure
    def test_r_d3_colon_indexing(self):
        e = env("d=distributed([10 20;30 40]);"
                " s=gather(d(:,2));")
        np.testing.assert_allclose(get(e).ravel(),
                                   [20, 40])

    @unittest.expectedFailure
    def test_r_d8_auto_attached_analysis(self):
        e = env("p=parpool(2);"
                " s=numel(listAutoAttachedFiles(p));"
                " delete(p);")
        self.assertGreater(get(e).ravel()[0], 0)


if __name__ == "__main__":
    unittest.main()
