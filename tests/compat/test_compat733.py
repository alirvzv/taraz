#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 733 OPC compatibility (Lane 1).

Addresses D1-D8 of fuzz730-fa.md in ext_compat733.py:
3 documented new names (removenode, cleareventlog,
flatnamespace; absence verified against mr.BUILTINS at
total 5854 before building) and 60 overrides (36
step-730 names wrapped on a side registry keyed by the
step-730 IDs, plus connect, disconnect, read, write,
delete, class, isa, isobject, properties, methods,
refresh, start, stop, invoke, resample, double, addnode,
copyobj, obj2mfile, isvalid, propinfo, get, set and
opchelp, delegating for non-OPC inputs).  Contracts from
official MathWorks Industrial Communication Toolbox
pages: subscribe dataChangeFcn/PublishInterval with
(subscription, notification) callback, addnode/
removenode, opcda/opchda initial Status 'disconnected',
opcua initial Status 'Disconnected' with ServerState
'<Not connected>', DA read struct with textual Quality
and date-vector TimeStamp, write with no output, Active
'on'/'off', opc.hda.AggregateTypes/ItemAttributes class
names, QualityID quality objects, resample/double on
historical data, invoke on method nodes, copyobj/
obj2mfile/propinfo/get/set/isvalid/cleareventlog/
flatnamespace.  isBad/isUncertain/isCalculated/
unsubscribe/cancelSubscription/callMethod were not found
in the official pages and were not built.  5 pins removed
from test_fuzz730 (D1, D2, D5, D6, D8), 3 remain (D3,
D4, D7).  Real network/DCOM/UA protocol, dotted package
constructors and a real namespace cannot exist here;
remainders are pinned expectedFailure below, never
claimed closed.
"""
import random
import unittest

import numpy as np

import mr

NEW = "removenode cleareventlog flatnamespace".split()
OVERRIDES = (
    "opcda addgroup additem clonegroup serveritems "
    "serveritemprops getnamespace browsenamespace opcfind "
    "opcreset opcregister opchda readRaw readModified "
    "readAtTime readProcessed readItemAttributes "
    "getNameSpace browseNameSpace opcua opcuanode "
    "getNamespace browseNamespace getServerStatus "
    "isConnected readValue writeValue readHistory "
    "findNodeByName findNodeById getAllChildren subscribe "
    "setSecurityModel isGood isRaw isInterpolated "
    "connect disconnect read write delete class isa "
    "isobject properties methods refresh start stop invoke "
    "resample double addnode copyobj obj2mfile isvalid "
    "propinfo get set opchelp").split()
REJECTED = ("isBad isUncertain isCalculated unsubscribe "
            "cancelSubscription callMethod").split()


def env(src):
    return mr.run_source(src).env


def get(e, key="s"):
    return np.asarray(e[key], dtype=float)


class TestCompat733(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 3)
        self.assertEqual(len(OVERRIDES), 60)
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

    def test_d1_connect_read_write(self):
        e = env("opcreset; ua=opcua('localhost',53530);"
                " s0=ua.Status; s1=ua.ServerState;"
                " connect(ua); s=isConnected(ua);"
                " s2=ua.Status; disconnect(ua);"
                " s3=isConnected(ua);")
        self.assertEqual(e["s0"], "Disconnected")
        self.assertEqual(e["s1"], "<Not connected>")
        np.testing.assert_allclose(get(e).ravel(), [1])
        self.assertEqual(e["s2"], "Connected")
        np.testing.assert_allclose(get(e, "s3").ravel(), [0])
        e = env("opcreset; da=opcda('localhost',"
                "'Matrikon.OPC.Simulation.1'); s0=da.Status;"
                " connect(da); g=addgroup(da);"
                " i=additem(g,'Bucket Brigade.Real8');"
                " write(i,10.34); r=read(i); s=r.Value;"
                " q=r.Quality; n=numel(r.TimeStamp);"
                " disconnect(da); s2=da.Status;")
        self.assertEqual(e["s0"], "disconnected")
        np.testing.assert_allclose(get(e).ravel(), [10.34])
        self.assertEqual(e["q"], "Good: Non-specific")
        np.testing.assert_allclose(get(e, "n").ravel(), [6])
        self.assertEqual(e["s2"], "disconnected")
        # explicit disconnect blocks operations
        with self.assertRaises(Exception):
            env("ua=opcua('localhost',53530); connect(ua);"
                " disconnect(ua);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " v=readValue(ua,n); s=1;")
        # non-local host cannot connect (no real server)
        with self.assertRaises(Exception):
            env("ua=opcua('some-other-host',4840);"
                " connect(ua); s=1;")

    def test_d2_class_methods_delete(self):
        cases = [
            ("da=opcda('localhost','X'); s=class(da);",
             "opcda"),
            ("da=opcda('localhost','X'); g=addgroup(da);"
             " s=class(g);", "dagroup"),
            ("da=opcda('localhost','X'); g=addgroup(da);"
             " i=additem(g,'Random.Real8'); s=class(i);",
             "daitem"),
            ("h=opchda('localhost','X'); s=class(h);",
             "opchda"),
            ("h=opchda('localhost','X');"
             " s=class(h.Aggregates);",
             "opc.hda.AggregateTypes"),
            ("h=opchda('localhost','X');"
             " s=class(h.ItemAttributes);",
             "opc.hda.ItemAttributes"),
            ("ua=opcua('localhost',53530); s=class(ua);",
             "opc.ua.Client"),
            ("n=opcuanode(0,2268); s=class(n);",
             "opc.ua.Node"),
        ]
        for src, want in cases:
            self.assertEqual(env(src)["s"], want, src)
        e = env("opcreset; da=opcda('localhost','X');"
                " g=da.addgroup('G');"
                " i=g.additem('Bucket Brigade.Real8');"
                " i.write(2.5); r=i.read(); s=r.Value;"
                " s2=i.Value; s3=i.Active;"
                " g.Active='off'; s4=g.Active;"
                " s5=isa(da,'opcda'); s6=isobject(da);")
        np.testing.assert_allclose(get(e).ravel(), [2.5])
        np.testing.assert_allclose(get(e, "s2").ravel(),
                                   [2.5])
        self.assertEqual(e["s3"], "on")
        self.assertEqual(e["s4"], "off")
        np.testing.assert_allclose(get(e, "s5").ravel(), [1])
        np.testing.assert_allclose(get(e, "s6").ravel(), [1])
        e = env("opcreset; da=opcda('localhost','X');"
                " g=addgroup(da); delete(g);"
                " s=numel(da.Group); s2=isvalid(g);"
                " delete(da); s3=isvalid(da);")
        np.testing.assert_allclose(get(e).ravel(), [0])
        np.testing.assert_allclose(get(e, "s2").ravel(), [0])
        np.testing.assert_allclose(get(e, "s3").ravel(), [0])
        with self.assertRaises(Exception):
            env("da=opcda('localhost','X');"
                " da.Status='connected'; s=1;")

    def test_d3_flatnamespace_cleareventlog(self):
        e = env("opcreset; da=opcda('localhost',"
                "'Matrikon.OPC.Simulation.1'); connect(da);"
                " s=numel(flatnamespace(getnamespace(da)));"
                " s2=numel(flatnamespace(da));"
                " cleareventlog(da); s3=numel(da.EventLog);"
                " ua=opcua('localhost',53530); connect(ua);"
                " s4=numel(flatnamespace(ua.Namespace));")
        np.testing.assert_allclose(get(e).ravel(), [12])
        np.testing.assert_allclose(get(e, "s2").ravel(), [12])
        np.testing.assert_allclose(get(e, "s3").ravel(), [0])
        np.testing.assert_allclose(get(e, "s4").ravel(), [12])

    # step1525: RED on purpose -- real code bug, not a stale pin.
    # resample on opc.hda.Data is documented Industrial
    # Communication Toolbox behaviour; it currently errors
    # "resample: x ..." (numeric-only) and also breaks
    # test_fuzz_three_seeds. See
    # notes/compat/step1525-redtests-fa.md. Do not weaken.
    def test_d5_quality_resample_double(self):
        e = env("opcreset; ua=opcua('localhost',53530);"
                " connect(ua);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " writeValue(ua,n,3.25);"
                " [v,t,q]=readValue(ua,n); s=class(q);"
                " s2=[v isGood(q) isRaw(q)"
                " isInterpolated(q)]; s3=q.Name;")
        self.assertEqual(e["s"], "opc.ua.QualityID")
        np.testing.assert_allclose(get(e, "s2").ravel(),
                                   [3.25, 1, 1, 0])
        self.assertEqual(e["s3"], "Good")
        e = env("opcreset; h=opchda('localhost','X');"
                " connect(h);"
                " d=readRaw(h,{'Triangle Waves.Real8'},"
                "739000,739000+10/86400);"
                " m=double(d); s=size(m);"
                " r=resample(d,739000+[0 5 10]/86400);"
                " s2=r.Value'; c=class(d);"
                " d2=readProcessed(h,"
                "{'Triangle Waves.Real8'},'Average',"
                "seconds(10),datetime(2024,1,1),"
                "datetime(2024,1,1,0,1,0));"
                " s3=numel(d2.Value);")
        np.testing.assert_allclose(get(e).ravel(), [11, 1])
        # triangle wave at 0/5/10 s of the 60 s period
        np.testing.assert_allclose(
            get(e, "s2").ravel(), [-1.0, -2.0 / 3.0,
                                   -1.0 / 3.0], atol=2e-6)
        self.assertEqual(e["c"], "opc.hda.Data")
        np.testing.assert_allclose(get(e, "s3").ravel(), [6])

    def test_d6_inplace_no_output(self):
        e = env("opcreset; da=opcda('localhost','X');"
                " g=addgroup(da); s=numel(da.Group);"
                " i=additem(g,'Bucket Brigade.Real8');"
                " s2=numel(g.Item); write(i,7);"
                " s3=i.Value; refresh(g); s4=i.Value;")
        np.testing.assert_allclose(get(e).ravel(), [1])
        np.testing.assert_allclose(get(e, "s2").ravel(), [1])
        np.testing.assert_allclose(get(e, "s3").ravel(), [7])
        np.testing.assert_allclose(get(e, "s4").ravel(), [7])
        # no-output functions return empty (arity 0);
        # alias sees in-place updates
        e = env("opcreset; ua=opcua('localhost',53530);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " s=isempty(writeValue(ua,n,1));"
                " da=opcda('localhost','X'); b=da;"
                " g=addgroup(da); s2=numel(b.Group);")
        np.testing.assert_allclose(get(e).ravel(), [1])
        np.testing.assert_allclose(get(e, "s2").ravel(), [1])

    def test_d7_aggregates_methods(self):
        e = env("opcreset; h=opchda('localhost','X');"
                " s=h.Aggregates.getIDFromName('TIMEAVERAGE');"
                " s2=numel(h.Aggregates.getNameList());"
                " s3=numel(h.ItemAttributes.getIDList());"
                " d=h.Aggregates.getDescription(4);")
        np.testing.assert_allclose(get(e).ravel(), [4])
        np.testing.assert_allclose(get(e, "s2").ravel(), [6])
        np.testing.assert_allclose(get(e, "s3").ravel(), [4])
        self.assertIn("time weighted average", e["d"])

    def test_d8_subscribe_callback(self):
        e = env("opcreset; ua=opcua('localhost',53530);"
                " connect(ua);"
                " n1=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " n2=findNodeByName(ua.Namespace,"
                "'Int16DataItem','-once');"
                " sub=subscribe(ua,n1,@(s,e) 1);"
                " s=class(sub); s2=sub.PublishInterval;"
                " writeValue(ua,n1,1);"
                " s3=sub.DataChangeCount;"
                " addnode(sub,n2); s4=numel(sub.Nodes);"
                " writeValue(ua,n2,42);"
                " s5=sub.DataChangeCount;"
                " removenode(sub,n2);"
                " writeValue(ua,n2,43);"
                " s6=sub.DataChangeCount;"
                " delete(sub); writeValue(ua,n1,2);"
                " s7=sub.DataChangeCount;"
                " s8=isvalid(sub);")
        self.assertEqual(e["s"], "opc.ua.Subscription")
        np.testing.assert_allclose(get(e, "s2").ravel(), [1])
        np.testing.assert_allclose(get(e, "s3").ravel(), [1])
        np.testing.assert_allclose(get(e, "s4").ravel(), [2])
        np.testing.assert_allclose(get(e, "s5").ravel(), [2])
        np.testing.assert_allclose(get(e, "s6").ravel(), [2])
        np.testing.assert_allclose(get(e, "s7").ravel(), [2])
        np.testing.assert_allclose(get(e, "s8").ravel(), [0])
        with self.assertRaises(Exception):
            env("ua=opcua('localhost',53530); connect(ua);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " invoke(ua,n); s=1;")

    def test_get_set_propinfo_copyobj(self):
        e = env("opcreset; da=opcda('localhost','X',"
                "'Timeout',5); s=da.Timeout;"
                " da.Timeout=9; s2=get(da,'Timeout');"
                " set(da,'Timeout',3); s3=da.Timeout;"
                " p=properties(da); s4=numel(p);"
                " mm=methods(da); s5=numel(mm);"
                " info=propinfo(da,'Timeout');"
                " s6=info.ReadOnly;")
        np.testing.assert_allclose(get(e).ravel(), [5])
        np.testing.assert_allclose(get(e, "s2").ravel(), [9])
        np.testing.assert_allclose(get(e, "s3").ravel(), [3])
        np.testing.assert_allclose(get(e, "s4").ravel(), [8])
        np.testing.assert_allclose(get(e, "s5").ravel(), [16])
        np.testing.assert_allclose(get(e, "s6").ravel(), [0])
        e = env("opcreset; da=opcda('localhost',"
                "'Dummy.Server'); g=addgroup(da,'G');"
                " additem(g,'Random.Real8');"
                " c=copyobj(da); s=numel(c.Group);"
                " code=obj2mfile(da); s2=numel(code)>0;"
                " start(g); s3=g.Logging; stop(g);"
                " s4=g.Logging;")
        np.testing.assert_allclose(get(e).ravel(), [1])
        np.testing.assert_allclose(get(e, "s2").ravel(), [1])
        self.assertEqual(e["s3"], "on")
        self.assertEqual(e["s4"], "off")

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0

        def check(got, want, tol=2e-6):
            nonlocal elements, mismatches
            g = np.asarray(got, dtype=float)
            w = np.asarray(want, dtype=float)
            elements += w.size
            if g.shape != w.shape or not np.allclose(
                    g, w, rtol=tol, atol=tol):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", g.ravel()[:4],
                          w.ravel()[:4])

        for seed in (733, 1733, 2733):
            rng = random.Random(seed)
            for case in range(60):
                a = rng.uniform(-100, 100)
                b = rng.uniform(-40000, 40000)
                c = rng.uniform(-10, 10)
                qcodes = [rng.randint(0, 2 ** 21)
                          for _ in range(6)]
                base = 739000.0 + rng.randint(0, 10000)
                offs = sorted(rng.uniform(0, 60)
                              for _ in range(5))
                src = (
                    "opcreset;"
                    " da=opcda('localhost',"
                    "'Matrikon.OPC.Simulation.1');"
                    " connect(da); g=addgroup(da,'G');"
                    " i1=additem(g,'Bucket Brigade.Real8');"
                    " i2=additem(g,'Bucket Brigade.Int2');"
                    f" write(i1,{a!r}); write(i2,{b!r});"
                    " r=read(g); rv=[r(1).Value r(2).Value];"
                    " ua=opcua('localhost',53530);"
                    " connect(ua);"
                    " dn=findNodeByName(ua.Namespace,"
                    "'DoubleDataItem','-once');"
                    " sub=subscribe(ua,dn,@(s,e) 1);"
                    f" writeValue(ua,dn,{c!r});"
                    " [v,t,q]=readValue(ua,dn);"
                    " cnt=sub.DataChangeCount;"
                    " h=opchda('localhost','X'); connect(h);"
                    f" d=readRaw(h,"
                    f"{{'Triangle Waves.Real8'}},"
                    f"{base!r},{base + 60 / 86400.0!r});"
                    f" rs=resample(d,{base!r}+["
                    + " ".join(repr(o) for o in offs)
                    + "]/86400);"
                    " m=double(d);"
                    f" qc=[{' '.join(str(x) for x in qcodes)}];"
                    " qg=isGood(qc); qr=isRaw(qc);"
                    " qi=isInterpolated(qc);"
                    " ng=numel(da.Group); ni=numel(g.Item);"
                    " disconnect(ua); dc=isConnected(ua);"
                    " connect(ua); cc=isConnected(ua);"
                    " s=1;")
                e = env(src)
                check(e["rv"],
                      [[a, min(32767, max(-32768,
                                          round(b)))]])
                check(e["v"], [[c]])
                check(e["cnt"], [[1]])
                # resample linear against analytic triangle
                def tri(t):
                    p = (t * 86400.0 / 60.0) % 1.0
                    return 1.0 - 4.0 * abs(p - 0.5)
                ts = base + np.arange(61) / 86400.0
                want = np.interp(base + np.array(offs)
                                 / 86400.0, ts,
                                 [tri(t) for t in ts])
                check(np.asarray(
                    e["rs"].data[0][0]["Value"],
                    float).ravel(), want, tol=2e-6)
                check(np.asarray(e["m"], float).ravel(),
                      [tri(t) for t in ts], tol=2e-6)
                check(e["qg"], [[((x >> 6) & 3) == 3
                                  for x in qcodes]])
                check(e["qr"], [[bool(x & 0x40000)
                                  for x in qcodes]])
                check(e["qi"], [[bool(x & 0x20000)
                                  for x in qcodes]])
                check(e["ng"], [[1]])
                check(e["ni"], [[2]])
                check(e["dc"], [[0]])
                check(e["cc"], [[1]])
                cases += 1
        print(f"compat733 cases={cases} "
              f"elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 150)
        self.assertGreaterEqual(elements, 3000)

    # ---- remainder pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_fresh_client_needs_connect(self):
        # documented: readValue before connect errors;
        # Taraz auto-connects a fresh client (labelled)
        with self.assertRaises(Exception):
            env("ua=opcua('localhost',53530);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " v=readValue(ua,n); s=1;")

    @unittest.expectedFailure
    def test_pin_d2_deleted_handle_access(self):
        # documented: property access on a deleted handle
        # errors
        with self.assertRaises(Exception):
            env("da=opcda('localhost','X'); delete(da);"
                " s=da.Status;")

    @unittest.expectedFailure
    def test_pin_d3_unknown_serverid(self):
        # documented: connecting to an unknown ServerID on
        # localhost errors; simulated server accepts any
        with self.assertRaises(Exception):
            env("da=opcda('localhost','No.Such.Server');"
                " connect(da); s=1;")

    @unittest.expectedFailure
    def test_pin_d4_namespace_index(self):
        # documented Prosys example NsInd 3; simulated is 2
        e = env("ua=opcua('localhost',53530);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " s=n.NamespaceIndex;")
        np.testing.assert_allclose(get(e).ravel(), [3])

    @unittest.expectedFailure
    def test_pin_d5_datetime_timestamp(self):
        # documented: readValue timestamp is datetime
        e = env("ua=opcua('localhost',53530); connect(ua);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " [v,t,q]=readValue(ua,n); s=class(t);")
        self.assertEqual(e["s"], "datetime")

    @unittest.expectedFailure
    def test_pin_d5_tsunion_data_object(self):
        # documented: tsunion returns a data object
        e = env("h=opchda('localhost','X');"
                " d=readRaw(h,{'Random.Real8'},"
                "now-2/86400,now); s=class(tsunion(d));")
        self.assertEqual(e["s"], "opc.hda.Data")

    @unittest.expectedFailure
    def test_pin_d6_no_output_assignment(self):
        # documented: assigning a no-output call errors
        # ("too many output arguments"); engine gives []
        with self.assertRaises(Exception):
            env("ua=opcua('localhost',53530);"
                " n=findNodeByName(ua.Namespace,"
                "'DoubleDataItem','-once');"
                " s=writeValue(ua,n,1);")

    @unittest.expectedFailure
    def test_pin_d7_dotted_constructor(self):
        # documented opc.ua.Client package constructor
        e = env("c=opc.ua.Client; s=class(c);")
        self.assertEqual(e["s"], "opc.ua.Client")

    @unittest.expectedFailure
    def test_pin_d8_certificate_security(self):
        # documented: SignAndEncrypt without a certificate
        # cannot connect; simulated model only records
        with self.assertRaises(Exception):
            env("ua=opcua('localhost',53530);"
                " setSecurityModel(ua,'SignAndEncrypt');"
                " connect(ua); s=1;")


if __name__ == "__main__":
    unittest.main()
