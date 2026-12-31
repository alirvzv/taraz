#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1325: Rust cell-concat kernel + direct sum/length/numel
dispatch (ext/speed/ext_speed1325.py). Differential vs kill switch
in subprocesses; fallback must stay correct without rustc."""
import os, subprocess, sys, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = ("c=cell(1,200); for i=1:200, c{i}=i; end; "
       "s=sum([c{:}]); n=length([c{:}]); m=numel([c{:}]); "
       "fprintf('%g %g %g\\n', s, n, m);")
def run(env_extra):
    env = dict(os.environ); env.update(env_extra)
    r = subprocess.run([sys.executable, "-c",
        "import mr; e=mr.run_source(%r); print(e.env['s'], e.env['n'], e.env['m'])" % SRC],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
    return r
class TestSpeed1325(unittest.TestCase):
    def test_kernel_and_killswitch_agree(self):
        a = run({"TARAZ_SPEED1325_SYNC": "1"})
        b = run({"TARAZ_NO_SPEED1325": "1"})
        self.assertEqual(a.returncode, 0, a.stderr[-500:])
        self.assertEqual(b.returncode, 0, b.stderr[-500:])
        self.assertEqual(a.stdout.strip(), "[[20100.]] [[200.]] [[200.]]")
        self.assertEqual(a.stdout, b.stdout)
    def test_no_rustc_fallback(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            r = run({"TARAZ_SPEED1325_SYNC": "1", "PATH": d,
                     "TARAZ_SPEED1325_CACHE": os.path.join(d, "cache")})
        self.assertEqual(r.returncode, 0, r.stderr[-500:])
        self.assertEqual(r.stdout.strip(), "[[20100.]] [[200.]] [[200.]]")
if __name__ == "__main__":
    unittest.main()
