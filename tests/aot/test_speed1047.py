#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1047 (speed lane): preload import chains.

ext/misc/ext_speed1047.py seats lazy stand-ins for copy,
socket, sqlite3, xml.etree and xml.etree.ElementTree around
extension loads, so the module-level imports in
ext_compat293/561/653/689 (and the ~30 other ext modules
importing copy) no longer drag those chains into every cold
start. Pinned here, in fresh subprocesses (cold start is a
process-start property): no chain module after import mr or
after disp(1+1); disp output identical with the patch
disabled (TARAZ_NO_SPEED1047=1), where the chain is present;
each deferred module loads for real on first use and works --
copy through the mldivide shim, sqlite3 through
sqlite/execute/fetch, ElementTree through arxmlDatabase,
socket through a real tcpserver/tcpclient round trip; a host
that imported the targets first keeps the real modules.
Timing lives in notes/aot/aot1047-fa.md; no wall-clock
assertions.
"""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

CHAIN = ("('copy', 'socket', 'sqlite3', 'xml.etree',"
         " 'xml.etree.ElementTree', 'scipy',"
         " 'urllib.request')")


def setUpModule():
    # Settle the lazy-registry index first: adding/editing any
    # ext file makes the next import eager-load everything and
    # rewrite the index, which is not the cold start guarded
    # here.
    run_child("import mr\n")


def run_child(code, env_extra=None):
    env = dict(os.environ)
    env.pop("TARAZ_NO_SPEED1047", None)
    env.update(env_extra or {})
    p = subprocess.run([sys.executable, "-c", code],
                       capture_output=True, text=True,
                       cwd=ROOT, env=env, timeout=300)
    assert p.returncode == 0, p.stderr
    return p.stdout


class ColdStartNoPreloadChains(unittest.TestCase):
    def test_no_chain_after_import_and_disp(self):
        out = run_child(
            "import sys\n"
            "import mr\n"
            f"print([m for m in {CHAIN} if m in sys.modules])\n"
            "print(mr.run_source('disp(1+1)').output)\n"
            f"print([m for m in {CHAIN} if m in sys.modules])\n")
        self.assertEqual(out, "[]\n['2']\n[]\n")

    def test_disp_identical_patch_disabled_chain_present(self):
        code = ("import sys\n"
                "import mr\n"
                "print(mr.run_source('disp(1+1)').output)\n"
                f"print([m for m in {CHAIN} if m in sys.modules])\n")
        post = run_child(code)
        pre = run_child(code, {"TARAZ_NO_SPEED1047": "1"})
        self.assertEqual(post.splitlines()[0],
                         pre.splitlines()[0])
        for name in ("copy", "socket", "sqlite3",
                     "xml.etree.ElementTree"):
            self.assertIn(name, pre.splitlines()[1])
        self.assertNotIn("scipy", pre.splitlines()[1])

    def test_copy_loads_on_mldivide(self):
        out = run_child(
            "import sys\n"
            "import mr\n"
            "print('cold', 'copy' in sys.modules)\n"
            "it = mr.run_source('x=[2 0;0 2]\\\\[2;4];')\n"
            "print('x', it.env['x'].ravel().tolist())\n"
            "print('warm', 'copy' in sys.modules)\n")
        self.assertEqual(
            out, "cold False\nx [1.0, 2.0]\nwarm True\n")

    def test_sqlite_loads_on_first_use(self):
        out = run_child(
            "import sys\n"
            "import mr\n"
            "print('cold', 'sqlite3' in sys.modules)\n"
            "it = mr.run_source("
            "\"conn=sqlite(':memory:');\""
            " \" execute(conn,'CREATE TABLE t (a REAL)');\""
            " \" execute(conn,'INSERT INTO t VALUES (7)');\""
            " \" d=fetch(conn,'SELECT a FROM t'); s=d.a;\")\n"
            "print('s', float(it.env['s'].flat[0]))\n"
            "print('warm', 'sqlite3' in sys.modules)\n")
        self.assertEqual(
            out, "cold False\ns 7.0\nwarm True\n")

    def test_elementtree_loads_on_arxml(self):
        out = run_child(
            "import os, sys, tempfile\n"
            "import mr\n"
            "print('cold',"
            " 'xml.etree.ElementTree' in sys.modules)\n"
            "os.chdir(tempfile.mkdtemp())\n"
            "it = mr.run_source("
            "\"f=fopen('g1047.arxml','w');\""
            " \" fprintf(f,'<AUTOSAR><CAN-FRAME>\""
            " \"<SHORT-NAME>Engine</SHORT-NAME>\""
            " \"<FRAME-LENGTH>8</FRAME-LENGTH>\""
            " \"<CAN-IDENTIFIER>100</CAN-IDENTIFIER>\""
            " \"<I-SIGNAL-TO-I-PDU-MAPPING>\""
            " \"<SHORT-NAME>Speed</SHORT-NAME>\""
            " \"<START-POSITION>0</START-POSITION>\""
            " \"</I-SIGNAL-TO-I-PDU-MAPPING></CAN-FRAME>\""
            " \"<I-SIGNAL><SHORT-NAME>Speed</SHORT-NAME>\""
            " \"<LENGTH>16</LENGTH></I-SIGNAL></AUTOSAR>');\""
            " \" fclose(f); db=arxmlDatabase('g1047.arxml');\""
            " \" m=canMessage(100,false,8);\""
            " \" attachDatabase(m,db);\""
            " \" m.Data=uint8([42 248 0 0 0 0 0 0]);\""
            " \" s=m.Signals.Speed;\")\n"
            "print('s', float(it.env['s'].flat[0]))\n"
            "print('warm',"
            " 'xml.etree.ElementTree' in sys.modules)\n")
        self.assertEqual(
            out, "cold False\ns 63530.0\nwarm True\n")

    def test_socket_loads_on_tcp_round_trip(self):
        out = run_child(
            "import sys\n"
            "import mr\n"
            "print('cold', 'socket' in sys.modules)\n"
            "it = mr.run_source("
            "\"srv=tcpserver('127.0.0.1',0);\""
            " \" cli=tcpclient('127.0.0.1',srv.Port);\""
            " \" writeline(cli,'PING');\""
            " \" s=strcmp(readline(srv),'PING');\""
            " \" delete(cli); delete(srv);\")\n"
            "print('s', float(it.env['s'].flat[0]))\n"
            "print('warm', 'socket' in sys.modules)\n")
        self.assertEqual(
            out, "cold False\ns 1.0\nwarm True\n")

    def test_host_targets_first_keeps_real_modules(self):
        out = run_child(
            "import copy, socket, sqlite3\n"
            "import xml.etree.ElementTree as ET\n"
            "import mr\n"
            "print(ET.fromstring('<a/>').tag)\n"
            "print(copy.copy([1, 2]))\n"
            "print(socket.AF_INET is not None)\n"
            "print(sqlite3.connect(':memory:')"
            ".execute('select 3').fetchone())\n"
            "print(mr.run_source('disp(1+1)').output)\n")
        self.assertEqual(
            out, "a\n[1, 2]\nTrue\n(3,)\n['2']\n")


if __name__ == "__main__":
    unittest.main()
