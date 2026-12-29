#!/usr/bin/env python3
"""Step 1047 bench: cold start, copy/socket/sqlite3/
ElementTree preload chains. Same child script both arms; pre
arm sets TARAZ_NO_SPEED1047=1, post arm leaves the patch
active. Interleaved rounds, arm order flips each round;
child CPU from RUSAGE_CHILDREN, wall from perf_counter.
Run from repo root.
"""
import os
import resource
import statistics
import subprocess
import sys
import time

CHILD = (
    "import sys\n"
    "import mr\n"
    "chain = [m for m in ('copy', 'socket', 'sqlite3',"
    " 'xml.etree', 'xml.etree.ElementTree', 'scipy',"
    " 'urllib.request') if m in sys.modules]\n"
    "print(mr.run_source('disp(1+1)').output, chain)\n"
)
ROUNDS = 31


def run_arm(env_extra):
    env = dict(os.environ)
    env.pop("TARAZ_NO_SPEED1047", None)
    env.update(env_extra)
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.perf_counter()
    p = subprocess.run([sys.executable, "-c", CHILD],
                       capture_output=True, text=True, env=env,
                       timeout=300)
    wall = time.perf_counter() - t0
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (after.ru_utime - before.ru_utime) + \
        (after.ru_stime - before.ru_stime)
    assert p.returncode == 0, p.stderr
    return cpu, wall, p.stdout.strip()


def main():
    arms = {"pre": {"TARAZ_NO_SPEED1047": "1"}, "post": {}}
    for env in arms.values():  # warmup: valid lazy index, pyc
        run_arm(env)
    data = {name: [] for name in arms}
    outs = {}
    for r in range(ROUNDS):
        order = list(arms) if r % 2 == 0 else list(arms)[::-1]
        for name in order:
            cpu, wall, out = run_arm(arms[name])
            data[name].append((cpu, wall))
            outs.setdefault(name, set()).add(out)
    for name in arms:
        cpus = [c for c, _ in data[name]]
        walls = [w for _, w in data[name]]
        print(name, "cpu_median", round(statistics.median(cpus), 4),
              "cpu_min", round(min(cpus), 4),
              "cpu_max", round(max(cpus), 4),
              "wall_median", round(statistics.median(walls), 4),
              "wall_min", round(min(walls), 4))
        print(name, "outputs", sorted(outs[name]))
    wins = sum(1 for (pre, _), (post, _) in
               zip(data["pre"], data["post"]) if post < pre)
    print("paired cpu wins post<pre:", wins, "/", ROUNDS)
    print("paired cpu diff median (pre-post) s:",
          round(statistics.median(
              [a[0] - b[0] for a, b in
               zip(data["pre"], data["post"])]), 4))


if __name__ == "__main__":
    main()
