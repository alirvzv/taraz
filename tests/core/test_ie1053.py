#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: flexible-load shifting under a time-of-use
tariff and an excess-demand charge (step 1053,
samples/ie-course/loadshift1053.m).

Independent witness, nothing recomputed with Taraz
code: the .m script runs through Taraz, then this
test re-derives every printed number by other means:
(1) every exact optimum -- base, the six demand-rate
    sensitivity points and all eight fragility
    scenarios -- by complete enumeration of all
    schedules (1,852,200 for the base instance: the
    product of the per-job hour combinations), each
    priced directly from its total load profile;
(2) the same optima again by a forward DP over
    (period, remaining hours, peak so far) minimising
    flexible energy, a different state space from both
    enumeration and the script's cap-constrained
    backward DP, so agreement is a real cross-check of
    the exactness claim;
(3) the Pareto curve of cheapest flexible energy by
    peak cap from the enumeration's (energy, peak)
    pairs;
(4) all eight thumb rules reimplemented in Python,
    including valley filling in both orders and
    steepest local search with the stated tie rules;
(5) held-schedule costs, feasibility, regrets and
    one-job patches of the scenarios from the printed
    base schedule.
Headline: optimum 2140 (peak 185, no excess) against
3735 for cheapest-hours-per-job (peak 230); the peak
falls 210 -> 190 -> 185 as the excess rate rises
5 -> 10 -> 20.
"""
import itertools
import os
import subprocess
import sys
import time
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
T = 10
B0 = [70, 85, 105, 135, 165, 185, 175, 150, 120, 95]
C0 = [4, 4, 5, 7, 10, 13, 12, 9, 6, 5]
G = [820, 820, 780, 700, 620, 540, 520, 580, 660, 740]
# jobs: (P kW, H hours, window A..W), 1-based periods
J0 = [(40, 3, 1, 7), (60, 2, 2, 8), (25, 3, 1, 10),
      (50, 2, 4, 10)]
K0 = 185
D0 = 40


def metrics(B, C, jobs, sched, D=D0, K=K0):
    load = list(B)
    flex_e = 0
    emis = 0
    feas = True
    for (P, H, A, W), hrs in zip(jobs, sched):
        if len(hrs) != H or len(set(hrs)) != len(hrs):
            feas = False
        for t in hrs:
            if t < A or t > W:
                feas = False
            load[t - 1] += P
            flex_e += P * C[t - 1]
            emis += P * G[t - 1]
    peak = max(load)
    excess = max(0, peak - K)
    return dict(cost=flex_e + D * excess, flexE=flex_e,
                peak=peak, excess=excess, emis=emis,
                load=load, feas=feas)


def enumerate_all(B, C, jobs):
    """Every schedule's (flexE, peak, emis) by complete
    enumeration, chunked over the first job's options.
    Returns arrays plus the per-job option lists; a flat
    index decodes mixed-radix with job 1 slowest."""
    opts = []
    for P, H, A, W in jobs:
        combos = list(itertools.combinations(
            range(A, W + 1), H))
        M = np.zeros((len(combos), T))
        for i, cb in enumerate(combos):
            M[i, [t - 1 for t in cb]] = P
        opts.append((combos, M))
    rest = np.zeros((1, T))
    for combos, M in opts[1:]:
        rest = (rest[:, None, :] + M[None, :, :]).reshape(-1, T)
    base = np.array(B, float)
    price = np.array(C, float)
    emis_f = np.array(G, float)
    flex_parts, peak_parts, emis_parts = [], [], []
    for i in range(len(opts[0][0])):
        flex = rest + opts[0][1][i]
        flex_parts.append(flex @ price)
        peak_parts.append((flex + base).max(axis=1))
        emis_parts.append(flex @ emis_f)
    return (np.concatenate(flex_parts),
            np.concatenate(peak_parts),
            np.concatenate(emis_parts), opts)


def sched_of(idx, opts):
    out = [None] * len(opts)
    for j in range(len(opts) - 1, -1, -1):
        out[j] = opts[j][0][idx % len(opts[j][0])]
        idx //= len(opts[j][0])
    return tuple(out)


def lex_key(sched):
    """On/off matrix read period by period, job order,
    off before on -- the script's tie-break."""
    return tuple(1 if t in sched[j] else 0
                 for t in range(1, T + 1)
                 for j in range(len(sched)))


def brute_optimum(B, C, jobs, D, K, enum=None):
    if enum is None:
        enum = enumerate_all(B, C, jobs)
    flex_e, peak, emis, opts = enum
    cost = flex_e + D * np.maximum(0, peak - K)
    best = cost.min()
    cand = np.where(cost == best)[0]
    n_opt = len(cand)
    min_peak = peak[cand].min()
    cand = [i for i in cand if peak[i] == min_peak]
    sched = min((sched_of(int(i), opts) for i in cand),
                key=lex_key)
    m = metrics(B, C, jobs, sched, D, K)
    return sched, m, n_opt, enum


def dp_optimum_cost(B, C, jobs, D, K):
    """Forward DP over (remaining hours, peak so far):
    dp[rem, peakIdx] = cheapest flexible energy so far.
    Peak candidates are 0 and every B(t)+subset-sum."""
    n = len(jobs)
    stride = [1] * n
    for j in range(1, n):
        stride[j] = stride[j - 1] * (jobs[j - 1][1] + 1)
    S = stride[-1] * (jobs[-1][1] + 1)
    rem = np.zeros((S, n), int)
    for j in range(n):
        rem[:, j] = (np.arange(S) // stride[j]) % (jobs[j][1] + 1)
    masks = []
    for code in range(2 ** n):
        bits = tuple((code >> (n - 1 - j)) & 1
                     for j in range(n))
        masks.append((bits, sum(bits[j] * jobs[j][0]
                                 for j in range(n))))
    peaks = sorted({0} | {B[t] + load
                           for t in range(T)
                           for _, load in masks})
    pidx = {p: i for i, p in enumerate(peaks)}
    dp = np.full((S, len(peaks)), np.inf)
    dp[S - 1, pidx[0]] = 0.0
    for t in range(T):
        ndp = np.full_like(dp, np.inf)
        for bits, load in masks:
            if any(bits[j] and not (jobs[j][2] <= t + 1
                                     <= jobs[j][3])
                   for j in range(n)):
                continue
            valid = np.ones(S, bool)
            shift = 0
            for j in range(n):
                if bits[j]:
                    valid &= rem[:, j] >= 1
                    shift += stride[j]
            k0 = pidx[B[t] + load]
            shifted = dp.copy()
            shifted[:, k0] = dp[:, :k0 + 1].min(axis=1)
            shifted[:, :k0] = np.inf
            cand = C[t] * load + shifted[valid]
            rows = np.arange(S)[valid] - shift
            ndp[rows] = np.minimum(ndp[rows], cand)
        dp = ndp
    finals = dp[0, :] + D * np.maximum(
        0, np.array(peaks, float) - K)
    return float(finals.min())


def flat(sched, n_rows=4, max_h=3):
    out = []
    for j in range(n_rows):
        row = list(sched[j]) if j < len(sched) else []
        out += row + [0] * (max_h - len(row))
    return out


def rules(B, C, jobs, D, K):
    def edge(earliest):
        return tuple(
            tuple(range(A, A + H)) if earliest
            else tuple(range(W - H + 1, W + 1))
            for P, H, A, W in jobs)

    def cheap(late_tie):
        out = []
        for P, H, A, W in jobs:
            key = ((lambda t: (C[t - 1], -t)) if late_tie
                   else (lambda t: (C[t - 1], t)))
            out.append(tuple(sorted(
                sorted(range(A, W + 1), key=key)[:H])))
        return tuple(out)

    def valley(order):
        load = list(B)
        sched = [None] * len(jobs)
        for j in order:
            P, H, A, W = jobs[j]
            ranked = sorted(range(A, W + 1),
                            key=lambda t: (C[t - 1], t))
            pick = [t for t in ranked
                    if load[t - 1] + P <= K][:H]
            if len(pick) < H:
                pick += [t for t in ranked
                         if t not in pick][:H - len(pick)]
            sched[j] = tuple(sorted(pick))
            for t in pick:
                load[t - 1] += P
        return tuple(sched)

    def local_search(start):
        cur = start
        cur_cost = metrics(B, C, jobs, cur, D, K)["cost"]
        steps = 0
        while True:
            best = None
            for j, (P, H, A, W) in enumerate(jobs):
                for old in cur[j]:
                    for t in range(A, W + 1):
                        if t in cur[j]:
                            continue
                        cand = list(cur)
                        cand[j] = tuple(sorted(
                            [x for x in cur[j] if x != old]
                            + [t]))
                        cand = tuple(cand)
                        cc = metrics(B, C, jobs, cand,
                                     D, K)["cost"]
                        if cc < cur_cost and (
                                best is None
                                or cc < best[0]
                                or (cc == best[0]
                                    and cand < best[1])):
                            best = (cc, cand)
            if best is None:
                return cur, steps
            cur_cost, cur = best
            steps += 1

    big_order = sorted(range(len(jobs)),
                       key=lambda j: -jobs[j][0])
    ls_cheap, steps_cheap = local_search(cheap(False))
    ls_asap, steps_asap = local_search(edge(True))
    scheds = [edge(True), edge(False), cheap(False),
              cheap(True), valley([0, 1, 2, 3]),
              valley(big_order), ls_cheap, ls_asap]
    steps = [-1] * 6 + [steps_cheap, steps_asap]
    return scheds, steps


def naive_patch(B, C, jobs, held, D, K):
    best = None
    for j, (P, H, A, W) in enumerate(jobs):
        for cb in itertools.combinations(range(A, W + 1), H):
            cand = list(held)
            cand[j] = cb
            cand = tuple(cand)
            m = metrics(B, C, jobs, cand, D, K)
            if m["feas"] and (best is None
                              or m["cost"] < best[1]["cost"]
                              or (m["cost"] == best[1]["cost"]
                                  and cand < best[0])):
                best = (cand, m)
    return best


def scenario(s, opt_sched):
    B, C, jobs, D, K = list(B0), list(C0), list(J0), D0, K0
    held = opt_sched
    if s == 1:
        C[0] = C[1] = 16
    elif s == 2:
        for t in (4, 5, 6):
            B[t] += 25
    elif s == 3:
        jobs[1] = (60, 3, 2, 8)
    elif s == 4:
        jobs[3] = (50, 2, 4, 8)
    elif s == 5:
        D = 5
    elif s == 6:
        jobs = [J0[0], J0[1], J0[3]]
        held = (opt_sched[0], opt_sched[1], opt_sched[3])
    elif s == 7:
        jobs[1] = (80, 2, 2, 8)
    elif s == 8:
        K = 200
    return B, C, jobs, D, K, held


class TestIe1053(unittest.TestCase):
    def test_loadshift1053(self):
        t0 = time.time()
        proc = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"),
             os.path.join(ROOT, "samples", "ie-course",
                          "loadshift1053.m")],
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
        check(len(lines) == 1 + 3 + 4 + 1 + 8 + 4 + 6 + 8,
              "line count")

        tok = by["PARAM"][0]
        check([int(tok[i]) for i in (2, 4, 6, 8, 10)]
              == [T, K0, D0, 4, 3], "PARAM")
        check([int(x) for x in by["BLINE"][0][1:]] == B0,
              "BLINE")
        check([int(x) for x in by["CLINE"][0][1:]] == C0,
              "CLINE")
        check([int(x) for x in by["GLINE"][0][1:]] == G,
              "GLINE")
        for j, tok in enumerate(by["JOB"]):
            check(int(tok[1]) == j + 1, "job id")
            check([int(tok[i]) for i in (3, 5, 7, 9)]
                  == list(J0[j]), "job %d params" % (j + 1))

        enum = enumerate_all(B0, C0, J0)
        check(len(enum[0]) == 1852200, "schedule count")
        opt_sched, opt_m, n_opt, _ = brute_optimum(
            B0, C0, J0, D0, K0, enum)
        check(dp_optimum_cost(B0, C0, J0, D0, K0)
              == opt_m["cost"], "DP optimum == brute optimum")
        tok = by["OPT"][0]
        check(int(tok[2]) == opt_m["cost"], "OPT cost")
        check(int(tok[4]) == opt_m["flexE"], "OPT flexE")
        check(int(tok[6]) == opt_m["peak"], "OPT peak")
        check(int(tok[8]) == opt_m["excess"], "OPT excess")
        check(int(tok[10]) == opt_m["emis"], "OPT emis")
        check([int(x) for x in tok[12:24]] == flat(opt_sched),
              "OPT sched")
        check([int(x) for x in tok[25:35]] == opt_m["load"],
              "OPT load")
        check(opt_m["cost"] == 2140 and opt_m["peak"] == 185
              and n_opt == 1, "headline optimum")

        rule_scheds, rule_steps = rules(B0, C0, J0, D0, K0)
        rule_costs = []
        for r, tok in enumerate(by["RULE"]):
            m = metrics(B0, C0, J0, rule_scheds[r], D0, K0)
            rule_costs.append(m["cost"])
            check(int(tok[1]) == r + 1, "rule id")
            check(int(tok[3]) == m["cost"],
                  "rule %d cost" % (r + 1))
            check(int(tok[5]) == m["flexE"],
                  "rule %d flexE" % (r + 1))
            check(int(tok[7]) == m["peak"],
                  "rule %d peak" % (r + 1))
            check(int(tok[9]) == m["excess"],
                  "rule %d excess" % (r + 1))
            check(int(tok[11]) == m["emis"],
                  "rule %d emis" % (r + 1))
            check(int(tok[13]) == rule_steps[r],
                  "rule %d steps" % (r + 1))
            check([int(x) for x in tok[15:27]]
                  == flat(rule_scheds[r]),
                  "rule %d sched" % (r + 1))
        check(rule_costs == [4035, 7310, 3735, 2935, 2835,
                             2140, 2140, 2140],
              "headline rule costs")

        flex_e, peak = enum[0], enum[1]
        pareto = []
        best_so_far = np.inf
        for cap in sorted(set(peak.tolist())):
            e = flex_e[peak <= cap].min()
            if e < best_so_far:
                best_so_far = e
                pareto.append((int(cap), int(e)))
        check(len(by["PARETO"]) == len(pareto),
              "pareto point count")
        for tok, (cap, e) in zip(by["PARETO"], pareto):
            check(int(tok[2]) == cap, "pareto cap %d" % cap)
            check(int(tok[4]) == e, "pareto flexE %d" % cap)
        check(pareto == [(185, 2140), (190, 2040),
                         (205, 1985), (210, 1935)],
              "headline pareto")

        dsens_peaks = []
        dsens_nopt = []
        for tok in by["DSENS"]:
            d_val = int(tok[1])
            sched, m, n_opt_d, _ = brute_optimum(
                B0, C0, J0, d_val, K0, enum)
            check(dp_optimum_cost(B0, C0, J0, d_val, K0)
                  == m["cost"], "DSENS %d DP == brute" % d_val)
            dsens_peaks.append(m["peak"])
            dsens_nopt.append(n_opt_d)
            check(int(tok[3]) == m["cost"],
                  "DSENS %d cost" % d_val)
            check(int(tok[5]) == m["flexE"],
                  "DSENS %d flexE" % d_val)
            check(int(tok[7]) == m["peak"],
                  "DSENS %d peak" % d_val)
            check(int(tok[9]) == m["excess"],
                  "DSENS %d excess" % d_val)
            check(int(tok[11]) == m["emis"],
                  "DSENS %d emis" % d_val)
            check([int(x) for x in tok[13:25]] == flat(sched),
                  "DSENS %d sched" % d_val)
        check(dsens_peaks == [210, 210, 190, 185, 185, 185],
              "headline DSENS peaks")
        check(dsens_nopt == [2, 1, 1, 2, 1, 1],
              "headline DSENS optima counts")

        scen_opts, regrets = [], []
        for s, tok in enumerate(by["SCEN"], start=1):
            B, C, jobs, D, K, held = scenario(s, opt_sched)
            sched, m, _, _ = brute_optimum(B, C, jobs, D, K)
            check(dp_optimum_cost(B, C, jobs, D, K)
                  == m["cost"], "scen %d DP == brute" % s)
            scen_opts.append(m["cost"])
            held_m = metrics(B, C, jobs, held, D, K)
            if held_m["feas"]:
                regret = held_m["cost"] - m["cost"]
                patch, patch_m = held, held_m
            else:
                regret = -1
                patch, patch_m = naive_patch(
                    B, C, jobs, held, D, K)
            regrets.append(regret)
            check(int(tok[1]) == s, "scen id")
            check(int(tok[3]) == len(jobs), "scen %d nJobs" % s)
            check(int(tok[5]) == m["cost"], "scen %d opt" % s)
            check(int(tok[7]) == m["flexE"],
                  "scen %d optFlexE" % s)
            check(int(tok[9]) == m["peak"],
                  "scen %d optPeak" % s)
            check(int(tok[11]) == m["emis"],
                  "scen %d optEmis" % s)
            check(int(tok[13]) == held_m["cost"],
                  "scen %d held" % s)
            check(int(tok[15]) == (1 if held_m["feas"] else 0),
                  "scen %d heldFeas" % s)
            check(int(tok[17]) == regret, "scen %d regret" % s)
            check(int(tok[19]) == patch_m["cost"],
                  "scen %d patch" % s)
            check(int(tok[21]) == 1, "scen %d patchFeas" % s)
            check([int(x) for x in tok[23:35]] == flat(sched),
                  "scen %d optSched" % s)
            check([int(x) for x in tok[36:48]] == flat(held),
                  "scen %d heldSched" % s)
            check([int(x) for x in tok[49:61]] == flat(patch),
                  "scen %d patchSched" % s)
        check(scen_opts == [3720, 2935, 3205, 3035, 2060,
                            1690, 3045, 2040],
              "headline scenario optima")
        check(regrets == [400, 205, -1, -1, 80, 0, 75, 100],
              "headline regrets")

        passed = sum(1 for ok, _ in checks if ok)
        print("PASS %d/%d loadshift1053 elapsed %.1fs"
              % (passed, len(checks), elapsed))
        print("opt %d peak %d cheapest-rule %d pareto %s"
              % (opt_m["cost"], opt_m["peak"], rule_costs[2],
                 pareto))
        print("rules " + " ".join(str(v) for v in rule_costs))
        print("scen opts %s regrets %s" % (scen_opts, regrets))


if __name__ == "__main__":
    unittest.main()
