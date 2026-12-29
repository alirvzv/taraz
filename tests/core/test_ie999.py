#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: job-shop struct-array priority simulation
(step 999, samples/ie-course/jobshop999.m).

Independent witness, nothing recomputed with Taraz code:
the .m script runs through Taraz, then this test
(1) recomputes the Cobham nonpreemptive-priority and
    Pollaczek-Khinchine FCFS analytic mean waits from
    lam/ms in plain Python;
(2) replays BOTH event disciplines exactly on the printed
    5000-job trace (heap event loop for priority, the
    start=max(arrival, prev depart) recursion for FCFS)
    and asserts every printed wait matches;
(3) checks simulated class mean waits (after 1000-job
    warm-up) against the analytic values within 4
    batch-means standard errors (20 batches), the stated
    tolerance for a seeded Monte Carlo mean;
(4) recomputes utilisation from the trace.
Headline (seed 999): sim WqP = [0.7586, 1.4326, 4.2361]
vs Cobham [0.7075, 1.3606, 3.6282]; sim WqF ~ 2.158 vs
P-K 1.8867; all within ~1.4 batch SE.
"""
import heapq
import math
import os
import subprocess
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
LAM = [0.40, 0.35, 0.20]
MS = [0.50, 0.80, 1.10]
N = 5000
WARM = 1000


def analytic():
    rho = [l * m for l, m in zip(LAM, MS)]
    w0 = 0.5 * sum(l * 2 * m * m for l, m in zip(LAM, MS))
    sigma, s = [], 0.0
    for r in rho:
        s += r
        sigma.append(s)
    wq_p = [w0 / ((1 - (sigma[k - 1] if k else 0.0))
                  * (1 - sigma[k])) for k in range(3)]
    wq_f = w0 / (1 - sum(rho))
    return rho, w0, wq_p, wq_f


def replay_priority(trace):
    waits = [0.0] * len(trace)
    heap, nxt, t, done = [], 0, 0.0, 0
    while done < len(trace):
        while nxt < len(trace) and trace[nxt][0] <= t:
            arr, serv, pri = trace[nxt][:3]
            heapq.heappush(heap, (pri, arr, nxt))
            nxt += 1
        if not heap:
            t = trace[nxt][0]
            continue
        pri, arr, i = heapq.heappop(heap)
        waits[i] = t - arr
        t += trace[i][1]
        done += 1
    return waits


def replay_fcfs(trace):
    waits, prev = [], 0.0
    for arr, serv, pri, wp, wf in trace:
        start = max(arr, prev)
        waits.append(start - arr)
        prev = start + serv
    return waits


def batch_se(xs, batches=20):
    n = len(xs)
    means = []
    for b in range(batches):
        chunk = xs[b * n // batches:(b + 1) * n // batches]
        means.append(sum(chunk) / len(chunk))
    mu = sum(means) / batches
    var = sum((m - mu) ** 2 for m in means) / (batches - 1)
    return math.sqrt(var / batches)


class TestIe999(unittest.TestCase):
    def test_jobshop999(self):
        t0 = time.time()
        proc = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"),
             os.path.join(ROOT, "samples", "ie-course",
                          "jobshop999.m")],
            capture_output=True, text=True, timeout=300)
        elapsed = time.time() - t0
        self.assertEqual(proc.returncode, 0,
                         proc.stdout[-2000:] + proc.stderr)
        lines = proc.stdout.splitlines()
        checks = []

        def check(cond, label):
            checks.append((bool(cond), label))
            self.assertTrue(cond, label)

        rho, w0, wq_p, wq_f = analytic()
        check(abs(w0 - 0.566) < 1e-12, "W0 analytic")
        check(abs(sum(rho) - 0.70) < 1e-12, "rho analytic")
        # work conservation: load-weighted mean wait is
        # discipline-free, exact in the analytic formulas
        check(abs(sum(r * w for r, w in zip(rho, wq_p))
                  - sum(rho) * wq_f) < 1e-12,
              "conservation law")

        head = lines[0].split()
        check(head[0] == "JOBSHOP999" and int(head[2]) == N
              and int(head[4]) == WARM, "header")
        ana = lines[1].split()
        check(abs(float(ana[2]) - wq_p[0]) < 1e-6
              and abs(float(ana[3]) - wq_p[1]) < 1e-6
              and abs(float(ana[4]) - wq_p[2]) < 1e-6
              and abs(float(ana[6]) - wq_f) < 1e-6,
              "printed analytic matches Python")

        trace = []
        ti = lines.index("TRACE %d" % N)
        for line in lines[ti + 1:]:
            a, s, p, wp, wf = line.split()
            trace.append((float(a), float(s), int(p),
                          float(wp), float(wf)))
        check(len(trace) == N, "trace length")
        check(all(trace[i][0] <= trace[i + 1][0]
                  for i in range(N - 1)), "arrivals sorted")
        check(all(p in (1, 2, 3) for _, _, p, _, _ in trace),
              "priorities in 1..3")

        rp = replay_priority(trace)
        rf = replay_fcfs(trace)
        check(max(abs(rp[i] - trace[i][3]) for i in range(N))
              < 1e-6, "priority waits replay exactly")
        check(max(abs(rf[i] - trace[i][4]) for i in range(N))
              < 1e-6, "FCFS waits replay exactly")

        sim_p, sim_f, ses = [], [], []
        for k in (1, 2, 3):
            rows = [r for r in trace[WARM:] if r[2] == k]
            cls = lines[1 + k].split()
            check(int(cls[1]) == k and int(cls[3]) == len(rows),
                  "class %d count" % k)
            mp = sum(r[3] for r in rows) / len(rows)
            mf = sum(r[4] for r in rows) / len(rows)
            check(abs(mp - float(cls[5])) < 1e-6
                  and abs(mf - float(cls[7])) < 1e-6,
                  "class %d printed means" % k)
            se_p = batch_se([r[3] for r in rows])
            se_f = batch_se([r[4] for r in rows])
            check(abs(mp - wq_p[k - 1]) <= 4 * se_p,
                  "class %d priority vs Cobham 4SE" % k)
            check(abs(mf - wq_f) <= 4 * se_f,
                  "class %d FCFS vs P-K 4SE" % k)
            sim_p.append(mp)
            sim_f.append(mf)
            ses.append((se_p, se_f))

        busy = sum(r[1] for r in trace)
        makespan = max(r[0] + r[3] + r[1] for r in trace)
        util_line = lines[5].split()
        check(abs(busy / makespan - float(util_line[1])) < 1e-6,
              "utilisation recomputed")
        check(abs(makespan - float(util_line[3])) < 1e-4,
              "makespan recomputed")

        passed = sum(1 for ok, _ in checks if ok)
        print("PASS %d/%d jobshop999 elapsed %.1fs"
              % (passed, len(checks), elapsed))
        print("simWqP [%.4f %.4f %.4f] Cobham [%.4f %.4f %.4f]"
              % (*sim_p, *wq_p))
        print("simWqF [%.4f %.4f %.4f] P-K %.4f"
              % (*sim_f, wq_f))
        print("batchSE P [%.4f %.4f %.4f] F [%.4f %.4f %.4f]"
              % (ses[0][0], ses[1][0], ses[2][0],
                 ses[0][1], ses[1][1], ses[2][1]))


if __name__ == "__main__":
    unittest.main()
