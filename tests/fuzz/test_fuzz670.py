#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 670 Simulink core programmatic model editing
(Lane 2).

Candidates measured first: Wavelet had 1 absent documented name,
Curve Fitting 15, Global Optimization 2, Robotics 13, Vehicle
and UAV 6 each; Simulink core had 41 absent and was taken: 25
documented names absent at lane start (builtins 5264, parallel
lanes shift the total; this file adds exactly 25).  Contracts
from the official MathWorks Programmatic Model Editing list and
each name's page: simulink Start Page, start_simulink without
windows, isSimulinkStarted (R2020b); load_system returns a
handle and bdIsLoaded then returns 1; open_system with the
loadonly form equal to load_system; save_system(sys[,newSys])
returns the file name and bdIsDirty is 0 after saving;
bdclose/bdclose(sys)/bdclose('all') close without saving;
bdroot/gcs/gcb/gcbh current-system semantics including the
documented rule that loading a model a second time does not
make it current again; getfullname(handle) and
getSimulinkBlockHandle(path) returning -1 when not found;
find_system with Type/BlockType/Name/SearchDepth/FindAll/
Regexp/CaseSensitive, handles when the input is a handle or
FindAll is on; delete_block/delete_line(sys,'src/port',
'dst/port'); add_param(sys,param=val) with delete_param only
for added parameters; hilite_system with 'none'; addterms
Terminator/Ground on unconnected ports; replace_block(sys,
current,new,'noprompt') returning replaced paths.  Models are
the step-665 new_system/add_block registry, so the new names
act on models built with the existing ones.  Seeded fuzz
(three seeds) against an independent pure-Python reference
graph: random blocks/lines, find_system filters, handle
round-trips, parameter add/delete, save/dirty, replace,
delete line/block, addterms port count, close.  Twelve
undocumented wrong-case names rejected.  Deviations D1-D8 in
fuzz670-fa.md; step 673 implemented the D2-D7 contracts
(pins removed), D1 remains pinned expectedFailure.
"""
import unittest

import numpy as np

import mr

NAMES = ("simulink start_simulink isSimulinkStarted "
         "load_system open_system save_system bdclose bdroot "
         "gcs gcb gcbh getfullname getSimulinkBlockHandle "
         "find_system delete_block delete_line add_param "
         "delete_param hilite_system bdIsLoaded bdIsDirty "
         "bdIsLibrary bdIsSubsystem addterms "
         "replace_block").split()
# Gholam step1522: dropped from REJECTED (later built for documented use): loadSystem
REJECTED = ("bdRoot GCS GCB findSystem openSystem "
            "saveSystem deleteBlock deleteLine addParam "
            "bdIsloaded hiliteSystem").split()

LIB_TYPES = [("Entity Generator", "EntityGenerator"),
             ("Queue", "Queue"),
             ("Entity Server", "EntityServer"),
             ("Entity Terminator", "EntityTerminator"),
             ("Resource Pool", "ResourcePool"),
             ("Resource Acquirer", "ResourceAcquirer"),
             ("Resource Releaser", "ResourceReleaser"),
             ("MATLAB Discrete-Event System",
              "MATLABDiscreteEventSystem")]


def env(src):
    return mr.run_source(src).env


def get(e, key="s"):
    return np.asarray(e[key], dtype=float)


def cell_list(e, key="p"):
    v = e[key]
    if hasattr(v, "data"):
        return [str(x) for row in v.data for x in row]
    return [str(v)]


def close_quietly(model):
    try:
        env(f"bdclose('{model}');")
    except Exception:
        pass


class TestFuzz670(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NAMES), 25)
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 11)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_documented_examples(self):
        # current-system semantics: second load does not make
        # the model current again; closing current falls back
        e = env(
            "new_system('m670doc1'); new_system('m670doc2'); "
            "load_system('m670doc1'); a=gcs(); "
            "load_system('m670doc2'); b=gcs(); "
            "load_system('m670doc1'); c=gcs(); "
            "bdclose('m670doc2'); d=gcs(); "
            "s=[strcmp(a,'m670doc1') strcmp(b,'m670doc2') "
            "strcmp(c,'m670doc2') strcmp(d,'m670doc1') "
            "bdIsLoaded('m670doc2') "
            "bdIsLoaded('m670doc1')]; bdclose('m670doc1');")
        np.testing.assert_allclose(get(e).ravel(),
                                   [1, 1, 1, 1, 0, 1])
        # find_system forms, handle round-trip, -1 for absent
        e = env(
            "new_system('m670doc3'); "
            "add_block('sldelib/Queue','m670doc3/filterA'); "
            "add_block('sldelib/Entity Server',"
            "'m670doc3/filterB'); "
            "add_block('sldelib/Queue','m670doc3/other'); "
            "add_line('m670doc3','filterA/1','filterB/1'); "
            "p=find_system('m670doc3','Type','block'); "
            "q=find_system('m670doc3','BlockType','Queue'); "
            "r=find_system('m670doc3','Regexp','on',"
            "'CaseSensitive','off','Type','Block',"
            "'Name','.*filter.*'); "
            "d=find_system('Type','block_diagram'); "
            "h=getSimulinkBlockHandle('m670doc3/filterA'); "
            "s=[numel(p) numel(q) numel(r) "
            "strcmp(getfullname(h),'m670doc3/filterA') "
            "getSimulinkBlockHandle('m670doc3/nope') "
            "bdroot(h)>0 "
            "strcmp(bdroot('m670doc3/filterA'),'m670doc3')]; "
            "u=find_system('m670doc3',Type=\"block\"); "
            "t=numel(u); bdclose('m670doc3');")
        np.testing.assert_allclose(get(e).ravel(),
                                   [3, 2, 2, 1, -1, 1, 1])
        self.assertEqual(float(get(e, "t").ravel()[0]), 3.0)
        self.assertIn("m670doc3", cell_list(e, "d"))
        # add_param name=value, save/dirty, delete_param
        e = env(
            "new_system('m670doc4'); "
            "add_param('m670doc4',MyParam=\"7\"); "
            "a=bdIsDirty('m670doc4'); "
            "f=save_system('m670doc4','renamed670'); "
            "b=bdIsDirty('m670doc4'); "
            "delete_param('m670doc4','MyParam'); "
            "s=[a strcmp(f,'renamed670.slx') b "
            "bdIsDirty('m670doc4') bdIsLibrary('m670doc4') "
            "bdIsSubsystem('m670doc4')]; "
            "bdclose('m670doc4');")
        np.testing.assert_allclose(get(e).ravel(),
                                   [1, 1, 0, 1, 0, 0])
        # delete_block with a cell of paths, open/gcb/hilite
        e = env(
            "new_system('m670doc5'); "
            "add_block('sldelib/Queue','m670doc5/a'); "
            "add_block('sldelib/Queue','m670doc5/b'); "
            "add_block('sldelib/Queue','m670doc5/c'); "
            "open_system('m670doc5/c'); "
            "hilite_system('m670doc5/c'); "
            "hilite_system('m670doc5/c','none'); "
            "delete_block({'m670doc5/a','m670doc5/b'}); "
            "s=[strcmp(gcb(),'m670doc5/c') gcbh()>0 "
            "numel(find_system('m670doc5','Type','block'))]; "
            "bdclose('m670doc5');")
        np.testing.assert_allclose(get(e).ravel(), [1, 1, 1])
        # bdIsDirty over a string array of models
        e = env(
            "new_system('m670doc6'); new_system('m670doc7'); "
            "add_param('m670doc6','P','1'); "
            "s=bdIsDirty([\"m670doc6\",\"m670doc7\"]); "
            "bdclose('m670doc6'); bdclose('m670doc7');")
        np.testing.assert_allclose(get(e).ravel(), [1, 0])
        with self.assertRaises(Exception):
            env("h=load_system('m670absent670');")
        with self.assertRaises(Exception):
            env("new_system('m670doc8'); "
                "delete_param('m670doc8','StopTime');")
        close_quietly("m670doc8")
        with self.assertRaises(Exception):
            env("new_system('m670doc9'); "
                "add_param('m670doc9','P','1'); "
                "add_param('m670doc9','P','2');")
        close_quietly("m670doc9")
        with self.assertRaises(Exception):
            env("new_system('m670doc10'); "
                "add_block('sldelib/Queue','m670doc10/q'); "
                "r=replace_block('m670doc10','Queue',"
                "'EntityServer');")
        close_quietly("m670doc10")
        with self.assertRaises(Exception):
            env("s=bdIsDirty('m670absent670');")

    def test_fuzz(self):
        cases = elements = mismatches = 0

        def cmp(got, want):
            nonlocal elements, mismatches
            if isinstance(want, list) and isinstance(got, list):
                elements += max(len(got), len(want))
                if list(got) != list(want):
                    mismatches += 1
                    print("MISMATCH", got, want)
                return
            got = np.asarray(got, dtype=float).ravel()
            want = np.asarray(want, dtype=float).ravel()
            elements += max(got.size, want.size)
            if got.shape != want.shape or not np.allclose(
                    got, want, atol=1e-9, rtol=0,
                    equal_nan=True):
                mismatches += 1
                print("MISMATCH", got, want)

        no_in = {"EntityGenerator", "Ground"}
        no_out = {"EntityTerminator", "Terminator"}
        for seed in (670670, 2718, 42):
            rng = np.random.default_rng(seed)
            for rnd in range(12):
                cases += 1
                model = f"m670f{seed}_{rnd}"
                n = int(rng.integers(3, 11))
                type_idx = rng.integers(0, len(LIB_TYPES), n)
                blocks = [f"b{i}" for i in range(n)]
                types = {blocks[i]: LIB_TYPES[type_idx[i]][1]
                         for i in range(n)}
                pairs = [(blocks[i], blocks[j])
                         for i in range(n) for j in range(n)]
                rng.shuffle(pairs)
                n_lines = int(rng.integers(0, n + 1))
                lines = pairs[:n_lines]
                build = [f"new_system('{model}');"]
                for i, b in enumerate(blocks):
                    lib = LIB_TYPES[type_idx[i]][0]
                    build.append(
                        f"add_block('sldelib/{lib}',"
                        f"'{model}/{b}');")
                for src_b, dst_b in lines:
                    build.append(
                        f"add_line('{model}','{src_b}/1',"
                        f"'{dst_b}/1');")
                build.append(f"load_system('{model}');")
                build.append(
                    "s=[bdIsLoaded('" + model + "') "
                    "bdIsDirty('" + model + "') "
                    f"strcmp(gcs(),'{model}') "
                    f"strcmp(bdroot(),'{model}') "
                    "isSimulinkStarted()];")
                e = env(" ".join(build))
                cmp(get(e), [1, 0, 1, 1, 1])
                # --- find_system filters vs reference ---
                e = env(
                    f"p=find_system('{model}'); "
                    f"q=find_system('{model}','Type','block'); "
                    f"r=find_system('{model}','SearchDepth',0); "
                    f"u=find_system('{model}','FindAll','on',"
                    "'Type','line'); s=numel(u);")
                cmp(cell_list(e, "p"),
                    [model] + [f"{model}/{b}" for b in blocks])
                cmp(cell_list(e, "q"),
                    [f"{model}/{b}" for b in blocks])
                cmp(cell_list(e, "r"), [model])
                cmp(get(e), [len(lines)])
                want_type = str(rng.choice(
                    [t for _lib, t in LIB_TYPES]))
                e = env(
                    f"p=find_system('{model}','BlockType',"
                    f"'{want_type}'); "
                    f"q=find_system('{model}','Regexp','on',"
                    "'Name','b[0-2]');")
                cmp(cell_list(e, "p"),
                    [f"{model}/{b}" for b in blocks
                     if types[b] == want_type])
                cmp(cell_list(e, "q"),
                    [f"{model}/{b}" for b in blocks
                     if b in ("b0", "b1", "b2")])
                # --- handle round-trips ---
                for b in blocks:
                    e = env(
                        f"h=getSimulinkBlockHandle("
                        f"'{model}/{b}'); "
                        "s=[h>0 strcmp(getfullname(h),"
                        f"'{model}/{b}') bdroot(h)>0 "
                        f"strcmp(bdroot('{model}/{b}'),"
                        f"'{model}')];")
                    cmp(get(e), [1, 1, 1, 1])
                e = env(
                    "s=getSimulinkBlockHandle("
                    f"'{model}/absent670');")
                cmp(get(e), [-1])
                # --- params, dirty, save ---
                n_par = int(rng.integers(1, 5))
                pars = [(f"P{i}", int(rng.integers(0, 100)))
                        for i in range(n_par)]
                script = "".join(
                    f"add_param('{model}','{k}','{v}'); "
                    for k, v in pars)
                script += "s=[" + " ".join(
                    f"strcmp(get_param('{model}','{k}'),"
                    f"'{v}')" for k, v in pars) + \
                    f" bdIsDirty('{model}')];"
                e = env(script)
                cmp(get(e), [1] * n_par + [1])
                e = env(
                    f"f=save_system('{model}'); "
                    f"s=[strcmp(f,'{model}.slx') "
                    f"bdIsDirty('{model}')]; "
                    f"delete_param('{model}','{pars[0][0]}'); "
                    f"t=bdIsDirty('{model}');")
                cmp(get(e), [1, 0])
                cmp(get(e, "t"), [1])
                # --- open / gcb / hilite ---
                cur = blocks[int(rng.integers(0, n))]
                e = env(
                    f"open_system('{model}/{cur}'); "
                    f"h=hilite_system('{model}/{cur}'); "
                    f"s=[strcmp(gcb(),'{model}/{cur}') "
                    "gcbh()>0 h.Count "
                    f"strcmp(gcb('{model}'),'{model}/{cur}')];")
                cmp(get(e), [1, 1, 1, 1])
                # --- replace one type with another ---
                present = sorted(set(types.values()))
                cur_type = str(rng.choice(present))
                new_type = str(rng.choice(
                    [t for _lib, t in LIB_TYPES
                     if t != cur_type]))
                want_repl = [f"{model}/{b}" for b in blocks
                             if types[b] == cur_type]
                e = env(
                    f"p=replace_block('{model}','{cur_type}',"
                    f"'{new_type}','noprompt'); "
                    f"q=find_system('{model}','BlockType',"
                    f"'{new_type}'); s=numel(q);")
                cmp(cell_list(e, "p"), want_repl)
                for b in blocks:
                    if types[b] == cur_type:
                        types[b] = new_type
                cmp(get(e), [sum(1 for b in blocks
                                   if types[b] == new_type)])
                # --- delete one line, then addterms ---
                if lines:
                    src_b, dst_b = lines[0]
                    e = env(
                        f"s=delete_line('{model}','{src_b}/1',"
                        f"'{dst_b}/1'); "
                        f"u=find_system('{model}','FindAll',"
                        "'on','Type','line'); t=numel(u);")
                    cmp(get(e), [1])
                    lines = lines[1:]
                    cmp(get(e, "t"), [len(lines)])
                srcs = {s_ for s_, _d in lines}
                dsts = {d_ for _s, d_ in lines}
                want_terms = sum(
                    (1 if types[b] not in no_out
                     and b not in srcs else 0) +
                    (1 if types[b] not in no_in
                     and b not in dsts else 0)
                    for b in blocks)
                e = env(
                    f"s=addterms('{model}'); "
                    f"p=find_system('{model}','Type','block'); "
                    "t=numel(p);")
                cmp(get(e), [want_terms])
                cmp(get(e, "t"), [n + want_terms])
                # --- delete one block, close ---
                e = env(
                    f"delete_block('{model}/{blocks[0]}'); "
                    f"p=find_system('{model}','Type','block'); "
                    f"s=[numel(p) "
                    f"getSimulinkBlockHandle("
                    f"'{model}/{blocks[0]}')]; "
                    f"bdclose('{model}'); "
                    f"t=bdIsLoaded('{model}');")
                cmp(get(e), [n + want_terms - 1, -1])
                cmp(get(e, "t"), [0])
        print(f"fuzz670 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)

    @unittest.expectedFailure
    def test_d1_load_from_file(self):
        # documented load_system('simulink') loads the
        # Simulink library from its file
        try:
            e = env("load_system('simulink'); "
                    "s=bdIsLoaded('simulink');")
            self.assertEqual(float(get(e).ravel()[0]), 1.0)
        finally:
            close_quietly("simulink")

    # step 673: contract implemented, pin removed
    def test_d2_gui_no_output(self):
        # documented simulink opens the Start Page and
        # returns no output; requesting one errors in MATLAB
        with self.assertRaises(Exception):
            env("x=simulink();")

    # step 673: contract implemented, pin removed
    def test_d3_save_writes_file(self):
        # documented save_system writes a file that a later
        # load_system reads back after bdclose
        try:
            e = env("new_system('m670d3'); "
                    "save_system('m670d3'); "
                    "bdclose('m670d3'); "
                    "load_system('m670d3'); "
                    "s=bdIsLoaded('m670d3');")
            self.assertEqual(float(get(e).ravel()[0]), 1.0)
        finally:
            close_quietly("m670d3")

    # step 673: contract implemented, pin removed
    def test_d4_getfullname_line_handle(self):
        # documented getfullname returns the path of a signal
        # line from its handle
        try:
            e = env("new_system('m670d4'); "
                    "add_block('sldelib/Queue','m670d4/a'); "
                    "add_block('sldelib/Queue','m670d4/b'); "
                    "l=add_line('m670d4','a/1','b/1'); "
                    "p=getfullname(l); s=numel(p);")
            self.assertGreater(float(get(e).ravel()[0]), 0.0)
        finally:
            close_quietly("m670d4")

    # step 673: contract implemented, pin removed
    def test_d5_set_param_custom_param(self):
        # documented add_param parameters work with set_param
        # and get_param
        try:
            e = env("new_system('m670d5'); "
                    "add_param('m670d5','P','1'); "
                    "set_param('m670d5','P','9'); "
                    "s=strcmp(get_param('m670d5','P'),'9');")
            self.assertEqual(float(get(e).ravel()[0]), 1.0)
        finally:
            close_quietly("m670d5")

    # step 673: contract implemented, pin removed
    def test_d6_new_system_sets_current(self):
        # documented: creating/opening a model makes it the
        # current system
        try:
            e = env("new_system('m670d6'); "
                    "s=strcmp(gcs(),'m670d6');")
            self.assertEqual(float(get(e).ravel()[0]), 1.0)
        finally:
            close_quietly("m670d6")

    # step 673: contract implemented, pin removed
    def test_d7_replace_beyond_known_types(self):
        # documented replace_block with a built-in BlockType
        # such as Gain works (empty result, no Integrator
        # blocks present)
        try:
            e = env("new_system('m670d7'); "
                    "add_block('sldelib/Queue','m670d7/q'); "
                    "r=replace_block('m670d7','Integrator',"
                    "'Gain','noprompt'); s=numel(r);")
            self.assertEqual(float(get(e).ravel()[0]), 0.0)
        finally:
            close_quietly("m670d7")


if __name__ == "__main__":
    unittest.main()
