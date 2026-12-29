#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: aircraft landing sequencing on a single runway
(step 1048, samples/ie-course/runway1048.m).

Independent witness, nothing recomputed with Taraz
code: the .m script runs through Taraz, then this
test re-derives every printed number by other means:
(1) every exact optimum -- base, the CPS fairness
    curve k=0..3, the W(5) sensitivity points and all
    eight fragility scenarios -- by brute force over
    all sequences (40320 for eight aircraft), each
    priced by the determined earliest-landing timing;
(2) the same optima again by a subset DP over
    (landed set, last aircraft) keeping Pareto
    (landing time, cost) frontiers, a different state
    space from enumeration, so agreement is a real
    cross-check of the exactness claim;
(3) all eight thumb rules reimplemented in Python,
    including ATC dispatch, greedy append, cheapest
    insertion and steepest local search with their
    stated tie rules;
(4) held-sequence costs, feasibility, regrets and
    naive patches of the scenarios from the printed
    base sequence.
Headline: optimum 108 (sequence 2 3 1 4 6 8 7 5,
makespan 24) against 187 for FCFS (makespan 25);
CPS k=1 costs 152, k=2 costs 112, k=3 reaches the
unconstrained optimum; only 12673 of 40320 sequences
respect every latest-landing time.
"""
import itertools
import math
import os
import subprocess
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
N = 8
CAT = [0, 2, 1, 0, 2, 1, 2, 1]          # 0 heavy, 1 medium, 2 light
E = [0, 1, 2, 4, 5, 7, 9, 11]
TT = [6, 4, 7, 12, 9, 13, 14, 17]
W = [10, 4, 6, 12, 3, 8, 5, 7]
L = [t + 18 for t in TT]
SEP = [[4, 5, 6], [3, 3, 4], [2, 2, 2]]


def base_params():
    return dict(sep=[list(r) for r in SEP], cat=list(CAT),
                e=list(E), tt=list(TT), w=list(W), latest=list(L),
                closed=(0, 0), jobs=list(range(N)))


def evaluate(seq, p):
    """seq 0-based; returns (cost, times, feasible)."""
    times = []
    cost = 0
    feas = True
    for k, i in enumerate(seq):
        if k == 0:
            t = p["e"][i]
        else:
            t = max(p["e"][i],
                    times[-1] + p["sep"][p["cat"][seq[k - 1]]][p["cat"][i]])
        lo, hi = p["closed"]
        if hi > lo and lo <= t < hi:
            t = hi
        times.append(t)
        cost += p["w"][i] * max(0, t - p["tt"][i])
        if t > p["latest"][i]:
            feas = False
    return cost, times, feas


def brute(p, cps_k=99):
    """Exact optimum by enumeration; lexicographically
    smallest optimum kept, optima and feasible counted."""
    best = None
    best_seq = None
    n_opt = 0
    n_feas = 0
    for seq in itertools.permutations(p["jobs"]):
        if any(abs(pos + 1 - (i + 1)) > cps_k
               for pos, i in enumerate(seq)):
            continue
        c, _, feas = evaluate(seq, p)
        if not feas:
            continue
        n_feas += 1
        if best is None or c < best:
            best, best_seq, n_opt = c, seq, 1
        elif c == best:
            n_opt += 1
    return best, best_seq, n_opt, n_feas


def dp_optimum(p, cps_k=99):
    """Exact optimum by subset DP with Pareto
    (time, cost) frontiers per (landed set, last)."""
    jobs = p["jobs"]

    def land(i, prev_t, prev):
        if prev is None:
            t = p["e"][i]
        else:
            t = max(p["e"][i],
                    prev_t + p["sep"][p["cat"][prev]][p["cat"][i]])
        lo, hi = p["closed"]
        if hi > lo and lo <= t < hi:
            t = hi
        return t

    def prune(states):
        out = []
        best_cost = None
        for t, c, seq in sorted(states):
            if best_cost is None or c < best_cost:
                out.append((t, c, seq))
                best_cost = c
        return out

    states = {}
    for i in jobs:
        if abs(1 - (i + 1)) > cps_k:
            continue
        t = land(i, None, None)
        if t <= p["latest"][i]:
            states[(1 << i, i)] = [(t, p["w"][i] * max(0, t - p["tt"][i]),
                                     (i,))]
    full = 0
    for i in jobs:
        full |= 1 << i
    for size in range(1, len(jobs)):
        for (mask, last), frontier in list(states.items()):
            if bin(mask).count("1") != size:
                continue
            for i in jobs:
                if mask & (1 << i):
                    continue
                if abs(size + 1 - (i + 1)) > cps_k:
                    continue
                new = []
                for t0, c0, seq in frontier:
                    t = land(i, t0, last)
                    if t <= p["latest"][i]:
                        new.append((t, c0 + p["w"][i]
                                    * max(0, t - p["tt"][i]), seq + (i,)))
                if new:
                    key = (mask | (1 << i), i)
                    states[key] = prune(states.get(key, []) + new)
    best = None
    for (mask, _), frontier in states.items():
        if mask == full:
            for _, c, _ in frontier:
                if best is None or c < best:
                    best = c
    return best


def rules(p):
    """The eight thumb rules, reimplemented."""
    def sort_by(k1, k2):
        return sorted(range(N), key=lambda i: (k1[i], k2[i], i))

    seqs = [sort_by(E, E), sort_by(TT, E), sort_by(CAT, TT),
            sort_by([-c for c in CAT], TT)]

    # ATC dispatch, K=2, pbar = mean separation.
    pbar = sum(sum(r) for r in SEP) / 9.0
    rem = list(range(N))
    seq, t_now, prev = [], 0, None
    while rem:
        def priority(i):
            ready = E[i] if prev is None else max(
                E[i], t_now + SEP[CAT[prev]][CAT[i]])
            return W[i] * math.exp(-max(TT[i] - ready, 0)
                                   / (2.0 * pbar)), ready
        best_i, best_ready = None, None
        for i in rem:
            pr, ready = priority(i)
            if best_i is None or pr > priority(best_i)[0]:
                best_i, best_ready = i, ready
        seq.append(best_i)
        rem.remove(best_i)
        t_now, prev = best_ready, best_i
    seqs.append(seq)

    # Greedy cheapest append.
    rem, seq = list(range(N)), []
    while rem:
        i = min(rem, key=lambda j: (evaluate(seq + [j], p)[0], j))
        seq.append(i)
        rem.remove(i)
    seqs.append(seq)

    # Cheapest insertion in FCFS order, ties earliest.
    seq = []
    for i in range(N):
        cand = min((evaluate(seq[:pos] + [i] + seq[pos:], p)[0], pos)
                   for pos in range(len(seq) + 1))
        seq = seq[:cand[1]] + [i] + seq[cand[1]:]
    seqs.append(seq)

    # Steepest feasible swap/insertion local search.
    seq = list(seqs[0])
    cur = evaluate(seq, p)[0]
    steps = 0
    while True:
        best_c, best_seq = cur, seq
        for a in range(N - 1):
            for b in range(a + 1, N):
                cand = list(seq)
                cand[a], cand[b] = cand[b], cand[a]
                c, _, feas = evaluate(cand, p)
                if feas and c < best_c:
                    best_c, best_seq = c, cand
        for a in range(N):
            for b in range(N):
                if a == b:
                    continue
                rest = [x for x in seq if x != seq[a]]
                cand = rest[:b] + [seq[a]] + rest[b:]
                c, _, feas = evaluate(cand, p)
                if feas and c < best_c:
                    best_c, best_seq = c, cand
        if best_c >= cur:
            break
        seq, cur, steps = best_seq, best_c, steps + 1
    seqs.append(seq)
    return seqs, steps


def scenario_params(s):
    p = base_params()
    if s == 1:
        p["sep"] = [[x + 1 for x in r] for r in SEP]
    elif s == 2:
        p["latest"][4] = 16
    elif s == 3:
        p["e"][0] = 8
    elif s == 4:
        p["closed"] = (12, 16)
    elif s == 5:
        p["cat"][5] = 0
    elif s == 6:
        p["tt"][7] = 12
        p["w"][7] = 20
    elif s == 7:
        p["sep"][0] = [x + 1 for x in SEP[0]]
    elif s == 8:
        p["jobs"] = [0, 2, 3, 4, 5, 6, 7]
    return p


def naive_patch(held, p):
    _, times, _ = evaluate(held, p)
    bad = next(i for k, i in enumerate(held)
               if times[k] > p["latest"][i])
    rest = [i for i in held if i != bad]
    best = None
    for pos in range(len(held)):
        cand = rest[:pos] + [bad] + rest[pos:]
        c, _, feas = evaluate(cand, p)
        if feas and (best is None or c < best[0]):
            best = (c, cand)
    return best  # (cost, seq) or None


class TestIe1048(unittest.TestCase):
    def test_runway1048(self):
        t0 = time.time()
        proc = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"),
             os.path.join(ROOT, "samples", "ie-course",
                          "runway1048.m")],
            capture_output=True, text=True, timeout=900)
        elapsed = time.time() - t0
        self.assertEqual(proc.returncode, 0,
                         proc.stdout[-2000:] + proc.stderr)
        lines = [ln.split() for ln in
                 proc.stdout.splitlines() if ln.strip()]
        checks = []

        def check(cond, label):
            checks.append((bool(cond), label))
            self.assertTrue(cond, label)

        by = {}
        for tok in lines:
            by.setdefault(tok[0], []).append(tok)
        check(len(lines) == 8 + 3 + 1 + 8 + 4 + 4 + 8,
              "line count")

        for i, tok in enumerate(by["AC"]):
            check(int(tok[1]) == i + 1, "ac id")
            check(int(tok[3]) == CAT[i] + 1, "ac %d cat" % (i + 1))
            check(int(tok[5]) == E[i], "ac %d E" % (i + 1))
            check(int(tok[7]) == TT[i], "ac %d T" % (i + 1))
            check(int(tok[9]) == W[i], "ac %d W" % (i + 1))
            check(int(tok[11]) == L[i], "ac %d L" % (i + 1))
        for a, tok in enumerate(by["SEPROW"]):
            check(int(tok[1]) == a + 1, "sep row id")
            for b in range(3):
                check(int(tok[2 + b]) == SEP[a][b],
                      "sep %d %d" % (a + 1, b + 1))

        p = base_params()
        opt, opt_seq, n_opt, n_feas = brute(p)
        check(dp_optimum(p) == opt, "DP optimum == brute optimum")
        _, opt_times, _ = evaluate(opt_seq, p)
        tok = by["OPT"][0]
        check(int(tok[2]) == opt, "OPT cost")
        check(int(tok[4]) == opt_times[-1], "OPT makespan")
        tard = [max(0, opt_times[k] - TT[i])
                for k, i in enumerate(opt_seq)]
        check(int(tok[6]) == sum(tard), "OPT totalTard")
        check(int(tok[8]) == max(tard), "OPT maxTard")
        check(int(tok[10]) == sum(1 for x in tard if x > 0),
              "OPT nTardy")
        check(int(tok[12]) == sum(opt_times[k] - E[i] for k, i
                                  in enumerate(opt_seq)),
              "OPT waitSum")
        check(int(tok[14]) == n_opt, "OPT nOpt")
        check(int(tok[16]) == n_feas, "OPT nFeas")
        check(int(tok[18]) == max(abs(k - i) for k, i
                                  in enumerate(opt_seq)),
              "OPT maxShift")
        check([int(x) for x in tok[20:28]]
              == [i + 1 for i in opt_seq], "OPT seq")
        check([int(x) for x in tok[29:37]] == opt_times,
              "OPT times")
        check(opt == 108 and [i + 1 for i in opt_seq]
              == [2, 3, 1, 4, 6, 8, 7, 5], "headline optimum")
        check(n_feas == 12673, "headline feasible count")

        rule_seqs, ls_steps = rules(p)
        rule_costs = []
        for r, tok in enumerate(by["RULE"]):
            c, times, feas = evaluate(rule_seqs[r], p)
            rule_costs.append(c)
            check(int(tok[1]) == r + 1, "rule id")
            check(int(tok[3]) == c, "rule %d cost" % (r + 1))
            check(int(tok[5]) == (1 if feas else 0),
                  "rule %d feas" % (r + 1))
            check(int(tok[7]) == (ls_steps if r == 7 else -1),
                  "rule %d steps" % (r + 1))
            check([int(x) for x in tok[9:17]]
                  == [i + 1 for i in rule_seqs[r]],
                  "rule %d seq" % (r + 1))
            check([int(x) for x in tok[18:26]] == times,
                  "rule %d times" % (r + 1))
        check(rule_costs == [187, 188, 153, 316, 147, 149, 108, 108],
              "headline rule costs")

        cps_costs = []
        for k, tok in enumerate(by["CPS"]):
            c, seq, _, nf = brute(p, cps_k=k)
            cps_costs.append(c)
            check(dp_optimum(p, cps_k=k) == c,
                  "CPS %d DP == brute" % k)
            check(int(tok[1]) == k, "CPS id")
            check(int(tok[3]) == c, "CPS %d cost" % k)
            check(int(tok[5]) == nf, "CPS %d nFeas" % k)
            check([int(x) for x in tok[7:15]]
                  == [i + 1 for i in seq], "CPS %d seq" % k)
            check([int(x) for x in tok[16:24]]
                  == evaluate(seq, p)[1], "CPS %d times" % k)
        check(cps_costs == [187, 152, 112, 108],
              "headline CPS curve")

        for tok in by["W5"]:
            w5 = int(tok[1])
            p2 = base_params()
            p2["w"][4] = w5
            c, seq, _, _ = brute(p2)
            check(dp_optimum(p2) == c, "W5 %d DP == brute" % w5)
            check(int(tok[3]) == c, "W5 %d cost" % w5)
            check(int(tok[5]) == seq.index(4) + 1,
                  "W5 %d pos5" % w5)
            check([int(x) for x in tok[7:15]]
                  == [i + 1 for i in seq], "W5 %d seq" % w5)
            check([int(x) for x in tok[16:24]]
                  == evaluate(seq, p2)[1], "W5 %d times" % w5)

        scen_opts, regrets = [], []
        for s, tok in enumerate(by["SCEN"], start=1):
            ps = scenario_params(s)
            c, seq, _, _ = brute(ps)
            scen_opts.append(c)
            check(dp_optimum(ps) == c,
                  "scen %d DP == brute" % s)
            held = [i for i in opt_seq if i in ps["jobs"]]
            held_cost, held_times, held_feas = evaluate(held, ps)
            if held_feas:
                regret = held_cost - c
                patch_cost, patch_seq = held_cost, held
                patch_feas = True
            else:
                regret = -1
                patch = naive_patch(held, ps)
                patch_cost, patch_seq = patch
                patch_feas = True
            regrets.append(regret)
            n = len(ps["jobs"])
            check(int(tok[1]) == s, "scen id")
            check(int(tok[3]) == n, "scen %d n" % s)
            check(int(tok[5]) == c, "scen %d opt" % s)
            check(int(tok[7]) == held_cost, "scen %d held" % s)
            check(int(tok[9]) == (1 if held_feas else 0),
                  "scen %d heldFeas" % s)
            check(int(tok[11]) == regret, "scen %d regret" % s)
            check(int(tok[13]) == patch_cost,
                  "scen %d patch" % s)
            check(int(tok[15]) == (1 if patch_feas else 0),
                  "scen %d patchFeas" % s)
            check([int(x) for x in tok[17:17 + n]]
                  == [i + 1 for i in seq], "scen %d seq" % s)
            check([int(x) for x in tok[26:26 + n]]
                  == evaluate(seq, ps)[1], "scen %d times" % s)
            check([int(x) for x in tok[35:35 + n]] == held_times,
                  "scen %d heldTimes" % s)
            check([int(x) for x in tok[44:44 + n]]
                  == [i + 1 for i in patch_seq],
                  "scen %d patchSeq" % s)
        check(scen_opts == [275, 139, 148, 126, 115, 161, 154, 68],
              "headline scenario optima")
        check(regrets == [-1, -1, 26, 5, 0, 60, 0, 17],
              "headline regrets")

        passed = sum(1 for ok, _ in checks if ok)
        print("PASS %d/%d runway1048 elapsed %.1fs"
              % (passed, len(checks), elapsed))
        print("opt %d seq %s fcfs %d cps %s"
              % (opt, [i + 1 for i in opt_seq], rule_costs[0],
                 cps_costs))
        print("rules " + " ".join(str(v) for v in rule_costs))
        print("scen opts %s regrets %s" % (scen_opts, regrets))


if __name__ == "__main__":
    unittest.main()
