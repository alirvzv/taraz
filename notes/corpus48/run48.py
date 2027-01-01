# Gholam: corpus48 runner — runs the 48 pinned third-party MATLAB course
# scripts (manifest.json) through Taraz and reports exit-0 pass rate.
# The corpus itself is third-party code and is NOT committed to this repo;
# point TARAZ_CORPUS48 at a local checkout of it. Approved by Vafa
# 2027-01-01 for compatibility measurement only.
import subprocess, os, sys, json
from concurrent.futures import ThreadPoolExecutor
BASE = os.environ.get('TARAZ_CORPUS48', os.path.expanduser('~/workspace/.tmp/taraz-corpus48'))
MR = os.path.expanduser('~/workspace/matlab-revival/mr.py')
MAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'manifest.json')))
FILES = [f['file'] for f in MAN['files']]
assert len(FILES) == 48, len(FILES)
def run(rel):
    p = os.path.join(BASE, rel)
    try:
        r = subprocess.run(['python3', MR, p], cwd=os.path.dirname(p),
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=90)
        err = (r.stderr or r.stdout).strip().splitlines()
        return dict(file=rel, code=r.returncode, last=err[-1][:200] if err else '')
    except subprocess.TimeoutExpired:
        return dict(file=rel, code='TIMEOUT', last='90s')
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(run, FILES))
out = sys.argv[1] if len(sys.argv) > 1 else 'results.json'
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
for r in res:
    print(r['code'], r['file'], '|', r['last'] if r['code'] != 0 else '')
print('PASS', sum(1 for r in res if r['code'] == 0), '/48')
