#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: tool switching on a flexible machine
(step 1043, samples/ie-course/toolswitch1043.m).

Independent witness, nothing recomputed with Taraz
code: the .m script runs through Taraz, then this
test re-derives every printed number by other means:
(1) the exact optimum of the base case, both capacity
    points and all eight fragility scenarios by brute
    force over every job sequence (40320 for eight
    jobs), each sequence priced by KTNS simulation;
(2) the same optima again by an exact dynamic program
    over (jobs done, magazine contents) that chooses
    evictions explicitly and assumes no KTNS rule --
    agreement of (1) and (2) also proves no sequence
    with a cleverer loading beats the KTNS-priced best;
(3) KTNS pricing itself against an exact per-sequence
    eviction DP on the rule sequences, the optimal
    sequences and a deterministic sample of sequences;
(4) all seven thumb rules reimplemented in Python,
    including the deterministic steepest swap/insertion
    local search with its stated scan order;
(5) held-sequence costs, feasibility flags, naive
    patches and regrets of the fragility scenarios
    from the printed base sequence, plus the count of
    optimal sequences and the ordering claims.
Headline: optimum 11 insertions (10 distinct tools +
1 reload) in sequence 2 4 1 8 5 3 6 7, makespan
346 min against 378 min in order-book order (19
insertions); greedy overlap 14, sort by smallest tool
15, sort by tool count 17; local search reaches 12
from order-book, stalls at 13 from greedy, reaches
the optimum from sort-by-smallest-tool; capacity
C=4 costs 14, C=6 reaches the 10-insertion lower
bound.
"""
import itertools
import os
import subprocess
import sys
import time
import unittest
from functools import lru_cache

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
N = 8
REQ_SETS = [{1, 3, 6, 8}, {2, 3, 5, 10}, {1, 5, 7, 8},
            {2, 6, 10}, {1, 4, 7, 8}, {3, 5, 7, 9},
            {1, 3, 7, 9}, {1, 4, 8, 10}]
PROC = [42, 35, 48, 26, 39, 44, 31, 37]
C0, SWITCH = 5, 4


def mask_of(tools):
    m = 0
    for t in tools:
        m |= 1 << (t - 1)
    return m


REQ0 = [mask_of(s) for s in REQ_SETS]

# Run table mirroring the .m script: capacity, target
# job mask, initial magazine, first job, precedence
# (before, after), deadline (job, last position),
# override (job, new mask) with job 9 = substitute
# tool 7 by tool 11 everywhere.
RUNS = [
    (5, 255, 0, 0, (0, 0), (0, 0), None),
    (4, 255, 0, 0, (0, 0), (0, 0), None),
    (6, 255, 0, 0, (0, 0), (0, 0), None),
    (5, 253, 0, 0, (0, 0), (0, 0), None),
    (5, 255, 0, 0, (0, 0), (0, 0), (4, 610)),
    (5, 255, 0, 0, (0, 0), (0, 0), (6, 84)),
    (5, 255, 453, 0, (0, 0), (0, 0), None),
    (5, 255, 0, 8, (0, 0), (0, 0), None),
    (5, 255, 0, 0, (7, 3), (0, 0), None),
    (5, 255, 0, 0, (0, 0), (0, 0), (9, 0)),
    (5, 255, 0, 0, (0, 0), (7, 3), None),
]


def run_req(run):
    req = list(REQ0)
    ov = run[6]
    if ov:
        job, new_mask = ov
        if 1 <= job <= N:
            req[job - 1] = new_mask
        elif job == 9:
            req = [(m & ~64) | (1024 if m & 64 else 0)
                   for m in req]
    return req


def ktns(seq, req, cap, init=0):
    """Insertions for one sequence under KTNS loading,
    ties evicting the larger tool id.  seq is 1-based."""
    mag = init
    ins = 0
    for pos, job in enumerate(seq):
        need = req[job - 1]
        ins += bin(need & ~mag).count("1")
        mag |= need
        excess = bin(mag).count("1") - cap
        while excess > 0:
            cand = [t for t in range(1, 12)
                    if (mag >> (t - 1)) & 1
                    and not (need >> (t - 1)) & 1]

            def next_use(t):
                for k in range(pos + 1, len(seq)):
                    if (req[seq[k] - 1] >> (t - 1)) & 1:
                        return k
                return 999

            evict = max(cand, key=lambda t: (next_use(t), t))
            mag &= ~(1 << (evict - 1))
            excess -= 1
    return ins


def seq_ok(seq, run):
    _, _, _, first, prec, deadline, _ = run
    if first and seq[0] != first:
        return False
    if prec[0] and seq.index(prec[0]) > seq.index(prec[1]):
        return False
    if deadline[0] and seq.index(deadline[0]) + 1 > deadline[1]:
        return False
    return True


def brute_optimum(run):
    cap, target, init, _, _, _, _ = run
    req = run_req(run)
    jobs = [j for j in range(1, N + 1)
            if (target >> (j - 1)) & 1]
    best = None
    best_seqs = []
    count = 0
    for seq in itertools.permutations(jobs):
        count += 1
        if not seq_ok(seq, run):
            continue
        v = ktns(seq, req, cap, init)
        if best is None or v < best:
            best = v
            best_seqs = [seq]
        elif v == best:
            best_seqs.append(seq)
    return best, best_seqs, count


def dp_optimum(run):
    """Exact (jobs done, magazine) DP; evictions are
    chosen explicitly, no KTNS assumption."""
    cap, target, init, first, prec, deadline, _ = run
    req = run_req(run)

    @lru_cache(maxsize=None)
    def go(done, mag):
        if done == target:
            return 0
        level = bin(done).count("1")
        best = 10 ** 9
        for job in range(1, N + 1):
            bit = 1 << (job - 1)
            if not (target & bit) or (done & bit):
                continue
            if first and level == 0 and job != first:
                continue
            if prec[0] and job == prec[1] and \
                    not (done >> (prec[0] - 1)) & 1:
                continue
            if deadline[0] and job == deadline[0] and \
                    level + 1 > deadline[1]:
                continue
            if deadline[0] and job != deadline[0] and \
                    level == deadline[1] - 1 and \
                    not (done >> (deadline[0] - 1)) & 1:
                continue
            need = req[job - 1]
            add = bin(need & ~mag).count("1")
            extra = mag & ~need
            keep_max = cap - bin(need).count("1")
            sub = extra
            while True:
                if bin(sub).count("1") <= keep_max:
                    val = add + go(done | bit, need | sub)
                    if val < best:
                        best = val
                if sub == 0:
                    break
                sub = (sub - 1) & extra
        return best

    return go(0, init)


def exact_seq_cost(seq, req, cap, init=0):
    """Fewest insertions for one fixed sequence over
    all eviction choices (position x magazine DP)."""
    states = {init: 0}
    for job in seq:
        need = req[job - 1]
        nxt = {}
        for mag, cost in states.items():
            add = bin(need & ~mag).count("1")
            extra = mag & ~need
            keep_max = cap - bin(need).count("1")
            sub = extra
            while True:
                if bin(sub).count("1") <= keep_max:
                    nmag = need | sub
                    if nmag not in nxt or \
                            cost + add < nxt[nmag]:
                        nxt[nmag] = cost + add
                if sub == 0:
                    break
                sub = (sub - 1) & extra
        states = nxt
    return min(states.values())


def thumb_rules():
    order = tuple(range(1, N + 1))
    seq = [1]
    rest = set(order) - {1}
    while rest:
        j = max(sorted(rest), key=lambda j: bin(
            REQ0[j - 1] & REQ0[seq[-1] - 1]).count("1"))
        seq.append(j)
        rest.discard(j)
    greedy = tuple(seq)
    by_min_tool = tuple(sorted(
        order, key=lambda j: (min(REQ_SETS[j - 1]), j)))
    by_size = tuple(sorted(
        order, key=lambda j: (-len(REQ_SETS[j - 1]), j)))

    def local_search(start):
        seq = list(start)
        cur = ktns(seq, REQ0, C0)
        iters = 0
        while iters < 20:
            best_val, best_seq = cur, None
            for i in range(N):
                for j in range(i + 1, N):
                    cand = seq[:]
                    cand[i], cand[j] = cand[j], cand[i]
                    v = ktns(cand, REQ0, C0)
                    if v < best_val:
                        best_val, best_seq = v, cand
            for i in range(N):
                for j in range(N):
                    if i == j:
                        continue
                    cand = seq[:]
                    x = cand.pop(i)
                    cand.insert(j, x)
                    v = ktns(cand, REQ0, C0)
                    if v < best_val:
                        best_val, best_seq = v, cand
            if best_seq is None:
                break
            seq, cur = best_seq, best_val
            iters += 1
        return tuple(seq), cur, iters

    rules = [(order, ktns(order, REQ0, C0), 0),
             (greedy, ktns(greedy, REQ0, C0), 0),
             (by_min_tool, ktns(by_min_tool, REQ0, C0), 0),
             (by_size, ktns(by_size, REQ0, C0), 0)]
    for src in (0, 1, 2):
        rules.append(local_search(rules[src][0]))
    return rules


class TestIe1043(unittest.TestCase):
    def test_toolswitch1043(self):
        t0 = time.time()
        proc = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"),
             os.path.join(ROOT, "samples", "ie-course",
                          "toolswitch1043.m")],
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

        def close(x, y, tol=1e-6):
            return abs(x - y) <= tol * max(1.0, abs(y))

        by = {}
        for tok in lines:
            by.setdefault(tok[0], []).append(tok)
        check(len(lines) == 8 + 1 + 7 + 2 + 8,
              "line count")

        for i, tok in enumerate(by["JOB"]):
            tools = [int(x) for x in tok[9:14] if int(x)]
            check(int(tok[1]) == i + 1, "job id")
            check(int(tok[3]) == REQ0[i],
                  "job %d reqMask" % (i + 1))
            check(int(tok[5]) == len(REQ_SETS[i]),
                  "job %d nTools" % (i + 1))
            check(int(tok[7]) == PROC[i],
                  "job %d proc" % (i + 1))
            check(tools == sorted(REQ_SETS[i]),
                  "job %d tool list" % (i + 1))

        # Independent optima for every run, two ways.
        brute = [brute_optimum(r) for r in RUNS]
        check(brute[0][2] == 40320,
              "all 40320 sequences enumerated")
        for idx, run in enumerate(RUNS):
            check(dp_optimum(run) == brute[idx][0],
                  "run %d DP optimum == brute optimum"
                  % (idx + 1))

        tok = by["OPT"][0]
        opt = int(tok[2])
        base_seq = tuple(int(x) for x in tok[20:28])
        check(opt == brute[0][0],
              "optimum vs sequence enumeration")
        check(base_seq in brute[0][1],
              "printed sequence is optimal")
        check(len(brute[0][1]) == 8,
              "exactly eight optimal sequences")
        fam_a = [s for s in brute[0][1] if s[0] in (2, 4)]
        fam_b = [s for s in brute[0][1] if s[0] in (6, 7)]
        check(len(fam_a) == 4 and len(fam_b) == 4,
              "optimal sequences split 4 + 4 by family")
        distinct = len(set().union(*REQ_SETS))
        check(int(tok[4]) == distinct, "distinct tools")
        check(int(tok[6]) == opt - distinct, "reloads")
        check(opt == distinct + 1,
              "one reload above the lower bound")
        proc_sum = sum(PROC)
        order_ins = ktns(tuple(range(1, N + 1)), REQ0, C0)
        check(int(tok[8]) == proc_sum, "proc sum")
        check(int(tok[10]) == SWITCH, "switch minutes")
        check(int(tok[12]) == proc_sum + SWITCH * opt,
              "makespan optimum")
        check(int(tok[14]) == proc_sum + SWITCH * order_ins,
              "makespan order-book")
        check(int(tok[16]) == SWITCH * (order_ins - opt),
              "minutes saved")
        check(close(float(tok[18]),
                    100 * SWITCH * (order_ins - opt)
                    / (proc_sum + SWITCH * order_ins)),
              "save pct")

        rules = thumb_rules()
        rule_ins = []
        for r, tok in enumerate(by["RULE"]):
            seq, ins, iters = rules[r]
            rule_ins.append(int(tok[3]))
            check(int(tok[1]) == r + 1, "rule id")
            check(int(tok[3]) == ins,
                  "rule %d insertions" % (r + 1))
            check(int(tok[5]) == ins - opt,
                  "rule %d gap" % (r + 1))
            check(close(float(tok[7]),
                        100 * (ins - opt) / opt),
                  "rule %d gap pct" % (r + 1))
            check(int(tok[9]) == iters,
                  "rule %d iters" % (r + 1))
            printed = tuple(int(x) for x in tok[11:19])
            check(printed == seq,
                  "rule %d sequence exact" % (r + 1))
            check(sorted(printed) == list(range(1, N + 1)),
                  "rule %d is a permutation" % (r + 1))
        check(opt == rule_ins[6] < rule_ins[4]
              < rule_ins[5] < rule_ins[1] < rule_ins[2]
              < rule_ins[3] < rule_ins[0],
              "ordering opt=LS-sort<LS-order<LS-greedy"
              "<greedy<sort-tool<sort-size<order")

        # KTNS pricing vs exact eviction DP on rule and
        # optimal sequences and a deterministic sample.
        sample = [r[0] for r in rules] + brute[0][1]
        sample += [s for k, s in enumerate(
            itertools.permutations(range(1, N + 1)))
            if k % 997 == 0]
        for seq in sample:
            check(ktns(seq, REQ0, C0)
                  == exact_seq_cost(seq, REQ0, C0),
                  "KTNS == exact eviction DP for %s"
                  % (seq,))

        ccurve = [(C0, opt)]
        for k, tok in enumerate(by["CCURVE"]):
            run = RUNS[k + 1]
            cap = int(tok[1])
            ins = int(tok[3])
            seq = tuple(int(x) for x in tok[5:13])
            check(cap == run[0], "ccurve %d capacity" % k)
            check(ins == brute[k + 1][0],
                  "ccurve %d vs enumeration" % k)
            check(seq in brute[k + 1][1],
                  "ccurve %d sequence optimal" % k)
            ccurve.append((cap, ins))
        ccurve.sort()
        check(all(ccurve[i][1] >= ccurve[i + 1][1]
                  for i in range(len(ccurve) - 1)),
              "capacity curve nonincreasing")
        check(ccurve[0][1] == opt + 3,
              "one slot less costs three insertions")
        check(ccurve[-1][1] == distinct,
              "one slot more reaches the lower bound")
        c7 = (7, 255, 0, 0, (0, 0), (0, 0), None)
        check(brute_optimum(c7)[0] == distinct,
              "C=7 also at the lower bound (witness only)")

        regrets = []
        infeasible = 0
        for s, tok in enumerate(by["SCEN"]):
            run = RUNS[s + 3]
            cap, target, init = run[0], run[1], run[2]
            req = run_req(run)
            ins = int(tok[3])
            seq = tuple(x for x in
                        (int(v) for v in tok[13:21]) if x)
            check(int(tok[1]) == s + 1, "scen id")
            check(ins == brute[s + 3][0],
                  "scen %d vs enumeration" % (s + 1))
            check(seq in brute[s + 3][1],
                  "scen %d sequence optimal" % (s + 1))
            held = tuple(j for j in base_seq
                         if (target >> (j - 1)) & 1)
            held_ins = ktns(held, req, cap, init)
            held_feas = seq_ok(held, run)
            check(int(tok[5]) == held_ins,
                  "scen %d held cost" % (s + 1))
            check(int(tok[7]) == (1 if held_feas else 0),
                  "scen %d held feasible flag" % (s + 1))
            if held_feas:
                check(int(tok[9]) == held_ins - ins,
                      "scen %d regret" % (s + 1))
                regrets.append(held_ins - ins)
            else:
                infeasible += 1
                check(int(tok[9]) == -1,
                      "scen %d regret sentinel" % (s + 1))
            if s == 4:
                naive = (8,) + tuple(
                    j for j in held if j != 8)
            elif s == 5:
                naive = tuple(
                    3 if j == 7 else 7 if j == 3 else j
                    for j in held)
            elif s == 7:
                naive = (7,) + tuple(
                    j for j in held if j != 7)
            else:
                naive = held
            check(int(tok[11]) == ktns(naive, req, cap, init),
                  "scen %d naive patch cost" % (s + 1))
            check(seq_ok(naive, run),
                  "scen %d naive patch feasible" % (s + 1))
        check(infeasible == 3,
              "three scenarios break the held sequence")
        check(max(regrets) == 2,
              "largest feasible regret is two insertions")
        check(regrets.count(0) == 4,
              "four feasible scenarios cost no regret")

        passed = sum(1 for ok, _ in checks if ok)
        print("PASS %d/%d toolswitch1043 elapsed %.1fs"
              % (passed, len(checks), elapsed))
        print("opt %d seq %s order %d distinct %d"
              % (opt, base_seq, order_ins, distinct))
        print("rules " + " ".join(str(v) for v in rule_ins))
        print("optimal sequences %s" % (brute[0][1],))


if __name__ == "__main__":
    unittest.main()
