#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness: safety-stock placement in a
serial supply chain, guaranteed-service model of
Graves and Willems (step 1080,
samples/ie-course/safetystock1080.m).

The .m runs through Taraz itself; its exact solver is
a DP over (stage, outbound service time) written as
local functions in the script, since Taraz has no
net-replenishment builtin.  Nothing here trusts that
DP: every printed optimum -- base, customer-quote
sweep, one-day lead-time cuts, forced decoupling
points and all six variants -- is re-derived by
exhaustive enumeration of feasible integer quote
vectors S(1..n-1) (pruned only by NRT >= 0), a
different method sharing no code, and every printed
NRT vector is checked feasible (quotes recovered
from cumulative sums are nonnegative, end at the
customer quote, and honour any forced decoupling)
and priced from first principles.  The three thumb
rules are reimplemented in Python with the stated
tie rules, and the descent starts are verified to be
true one-day local optima by pricing every neighbour.
Then the script's own local functions are extracted
verbatim, driven by Taraz on seeded random small
chains (plus degenerate ones), and each optimum is
checked against the same enumeration.
Headline: optimum 2034.93/day, NRT [0 10 0 0 10 0],
against 2229.28 for the zero-quote rule (+9.6%) and
3541.93 for all-at-final make-to-stock (+74.1%).
"""
import math
import os
import random
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
T0 = [4, 6, 3, 5, 2, 2]
H0 = [1, 2, 4, 7, 11, 16]
MU, SIGMA, Z = 100.0, 30.0, 1.65
S0, SMAX = 0, 2
ZSIG = Z * SIGMA


def nrt_of(T, s0, smax, S):
    """NRT vector for quotes S = S(1..n-1)."""
    out, prev = [], s0
    for i in range(len(T) - 1):
        out.append(prev + T[i] - S[i])
        prev = S[i]
    out.append(prev + T[-1] - smax)
    return out


def price(T, h, zsig, nrt):
    return zsig * sum(h[i] * math.sqrt(nrt[i])
                      for i in range(len(T)))


def brute(T, h, zsig, s0, smax, force=0):
    """Exact optimum by exhaustive enumeration of
    feasible integer quote vectors.  force = k pins
    S(k) = 0 (1-based, k < n).  Returns (cost, NRT)."""
    n = len(T)
    best = [float("inf"), None]

    def rec(i, sprev, S, nrt):
        if i == n - 1:
            last = sprev + T[i] - smax
            if last < 0:
                return
            full = nrt + [last]
            c = price(T, h, zsig, full)
            if c < best[0]:
                best[0], best[1] = c, full
            return
        hi = s0 + sum(T[:i + 1])
        cands = [0] if force == i + 1 else range(hi + 1)
        for s in cands:
            nr = sprev + T[i] - s
            if nr >= 0:
                rec(i + 1, s, S + [s], nrt + [nr])

    rec(0, s0, [], [])
    return best[0], best[1]


def feasible(T, s0, smax, nrt, force=0):
    """Recover quotes from cumulative sums; feasible
    iff every NRT >= 0, quotes S(1..n-1) >= 0, the
    recovered final quote is smax, and a forced
    decoupling quote is 0."""
    if len(nrt) != len(T) or min(nrt) < 0:
        return False
    quotes, cum_nrt = [], 0
    for i in range(len(T)):
        cum_nrt += nrt[i]
        quotes.append(s0 + sum(T[:i + 1]) - cum_nrt)
    if quotes[-1] != smax:
        return False
    if min(quotes[:-1] or [0]) < 0:
        return False
    if force and quotes[force - 1] != 0:
        return False
    return True


def policy(T, h, zsig, s0, smax, S):
    nrt = nrt_of(T, s0, smax, S)
    if min(nrt) < 0 or (S and min(S) < 0):
        return float("inf"), nrt
    return price(T, h, zsig, nrt), nrt


def descent(T, h, zsig, s0, smax, S):
    """Python reimplementation of the .m one-day shift
    descent: steepest improving S(i) +/- 1, ties to
    lowest i then +1 before -1."""
    S = list(S)
    cost, _ = policy(T, h, zsig, s0, smax, S)
    steps = 0
    while True:
        cand = None
        for i in range(len(T) - 1):
            for d in (1, -1):
                S2 = list(S)
                S2[i] += d
                c2, _ = policy(T, h, zsig, s0, smax, S2)
                if c2 < cost - 1e-12 and (
                        cand is None or c2 < cand[0] - 1e-12):
                    cand = (c2, S2)
        if cand is None:
            break
        cost, S = cand
        steps += 1
    return cost, nrt_of(T, s0, smax, S), steps, S


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol * max(1.0, abs(b))


def script_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "safetystock1080.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "script runs")
    by = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok:
            by.setdefault(tok[0], []).append(tok)

    tok = by["PARAM"][0]
    check([int(tok[2]), float(tok[4]), float(tok[6]),
           float(tok[8]), int(tok[10]), int(tok[12])]
          == [6, MU, SIGMA, Z, S0, SMAX], "PARAM")
    for tok in by["STAGE"]:
        i = int(tok[1])
        check([float(tok[2]), float(tok[3])]
              == [T0[i - 1], H0[i - 1]], "STAGE %d" % i)

    # base optimum by enumeration
    opt, _ = brute(T0, H0, ZSIG, S0, SMAX)
    got_opt = float(by["OPT"][0][1])
    check(close(got_opt, opt), "OPT cost vs enumeration")
    check(close(opt, 2034.925674318352), "OPT headline")
    S_opt = [int(x) for x in by["OPTS"][0][1:]]
    nrt_opt = [int(x) for x in by["OPTNRT"][0][1:]]
    check(S_opt == [4, 0, 3, 8, 0, 2], "OPTS vector")
    check(nrt_opt == [0, 10, 0, 0, 10, 0], "OPTNRT vector")
    check(nrt_of(T0, S0, SMAX, S_opt[:-1]) == nrt_opt,
          "OPTS implies OPTNRT")
    check(feasible(T0, S0, SMAX, nrt_opt), "OPTNRT feasible")
    check(close(price(T0, H0, ZSIG, nrt_opt), opt),
          "OPTNRT prices at the optimum")
    check(sum(nrt_opt) == S0 + sum(T0) - SMAX,
          "NRT sums to lead time less customer quote")

    ss = [float(x) for x in by["OPTSS"][0][2:]]
    check(close(float(by["OPTSS"][0][1]), sum(ss)),
          "OPTSS total")
    for i in range(6):
        check(close(ss[i], ZSIG * math.sqrt(nrt_opt[i])),
              "OPTSS stage %d" % (i + 1))
    base = [float(x) for x in by["OPTBASE"][0][1:]]
    for i in range(6):
        check(close(base[i], MU * nrt_opt[i] + ss[i]),
              "OPTBASE stage %d" % (i + 1))
    costby = [float(x) for x in by["OPTCOSTBY"][0][1:]]
    for i in range(6):
        check(close(costby[i], H0[i] * ss[i]),
              "OPTCOSTBY stage %d" % (i + 1))
    check(close(sum(costby), opt), "OPTCOSTBY sums to OPT")

    # thumb rules, reimplemented
    Sall = [sum(T0[:i + 1]) for i in range(5)]
    rules = {
        "zeroquote": policy(T0, H0, ZSIG, S0, SMAX, [0] * 5),
        "allfinal": policy(T0, H0, ZSIG, S0, SMAX, Sall),
    }
    dz = descent(T0, H0, ZSIG, S0, SMAX, [0] * 5)
    df = descent(T0, H0, ZSIG, S0, SMAX, Sall)
    rules["descentzero"] = (dz[0], dz[1])
    rules["descentfinal"] = (df[0], df[1])
    for tok in by["RULE"]:
        name = tok[1]
        c, _nrt = rules[name]
        check(close(float(tok[2]), c), "RULE %s cost" % name)
        check(close(float(tok[3]), (c / opt - 1) * 100),
              "RULE %s gap" % name)
    for tok in by["RULENRT"]:
        name = tok[1]
        check([int(x) for x in tok[2:]] == rules[name][1],
              "RULENRT %s" % name)
        check(feasible(T0, S0, SMAX, rules[name][1]),
              "RULENRT %s feasible" % name)
    check(close(rules["zeroquote"][0], 2229.2823833499997)
          and close(rules["allfinal"][0], 3541.931676359667),
          "rule headline numbers")
    check(opt < rules["zeroquote"][0] < rules["allfinal"][0],
          "optimum beats both rules")
    # descent really is stuck at both starts, in 0 steps,
    # and every one-day neighbour is no better
    check(dz[2] == 0 and df[2] == 0, "descent takes 0 steps")
    for start, (c0, _n, _s, S_start) in (
            ("zero", dz), ("final", df)):
        for i in range(5):
            for d in (1, -1):
                S2 = list(S_start)
                S2[i] += d
                c2, _ = policy(T0, H0, ZSIG, S0, SMAX, S2)
                check(c2 >= c0 - 1e-9,
                      "descent %s neighbour %d %+d" % (start, i, d))

    # customer-quote sweep by enumeration
    sweep = {int(t[1]): float(t[2]) for t in by["SWEEP"]}
    sweep_nrt = {int(t[1]): [int(x) for x in t[2:]]
                 for t in by["SWEEPNRT"]}
    check(sorted(sweep) == list(range(13)), "SWEEP coverage")
    for sm in sorted(sweep):
        want, _ = brute(T0, H0, ZSIG, S0, sm)
        check(close(sweep[sm], want), "SWEEP %d optimum" % sm)
        check(feasible(T0, S0, sm, sweep_nrt[sm])
              and close(price(T0, H0, ZSIG, sweep_nrt[sm]),
                        want),
              "SWEEPNRT %d feasible and optimal" % sm)
    vals = [sweep[sm] for sm in range(13)]
    check(all(vals[i] >= vals[i + 1] for i in range(12)),
          "SWEEP nonincreasing in customer quote")
    check(close(sweep[1] - sweep[2], 629.974052)
          and close(sweep[3] - sweep[4], 544.5)
          and close(sweep[4] - sweep[5], 63.2968, 1e-4),
          "SWEEP breakpoint savings")

    # one-day lead-time cuts by enumeration
    lead = {int(t[1]): float(t[2]) for t in by["LEAD"]}
    lead_nrt = {int(t[1]): [int(x) for x in t[2:]]
                for t in by["LEADNRT"]}
    check(sorted(lead) == list(range(1, 7)), "LEAD coverage")
    for i in range(1, 7):
        Tl = list(T0)
        Tl[i - 1] -= 1
        want, _ = brute(Tl, H0, ZSIG, S0, SMAX)
        check(close(lead[i], want), "LEAD %d optimum" % i)
        check(feasible(Tl, S0, SMAX, lead_nrt[i])
              and close(price(Tl, H0, ZSIG, lead_nrt[i]), want),
              "LEADNRT %d feasible and optimal" % i)
        check(lead[i] < opt, "LEAD %d saves" % i)
    check(close(lead[1], lead[2]) and close(lead[3], lead[4])
          and close(lead[5], lead[6]),
          "LEAD segment pairs are substitutes")
    check(opt - lead[5] > opt - lead[3] > opt - lead[1],
          "LEAD value rises downstream")

    # forced decoupling points by enumeration
    force = {int(t[1]): float(t[2]) for t in by["FORCE"]}
    force_nrt = {int(t[1]): [int(x) for x in t[2:]]
                 for t in by["FORCENRT"]}
    check(sorted(force) == list(range(1, 6)), "FORCE coverage")
    for k in range(1, 6):
        want, _ = brute(T0, H0, ZSIG, S0, SMAX, force=k)
        check(close(force[k], want), "FORCE %d optimum" % k)
        check(feasible(T0, S0, SMAX, force_nrt[k], force=k)
              and close(price(T0, H0, ZSIG, force_nrt[k]), want),
              "FORCENRT %d feasible and optimal" % k)
    check(close(force[2], opt) and close(force[5], opt),
          "FORCE at 2 and 5 is free")
    check(force[3] > force[1] > opt and force[4] > opt,
          "FORCE elsewhere costs")

    # variants by enumeration, with their own parameters
    variants = {
        "supplier3": (T0, H0, ZSIG, 3, SMAX),
        "flath": (T0, [4, 5, 6, 7, 8, 9], ZSIG, S0, SMAX),
        "steeph": (T0, [1, 2, 4, 8, 16, 32], ZSIG, S0, SMAX),
        "longfab": ([4, 12, 3, 5, 2, 2], H0, ZSIG, S0, SMAX),
        "sigma60": (T0, H0, Z * 60, S0, SMAX),
        "z205": (T0, H0, 2.05 * SIGMA, S0, SMAX),
    }
    var = {t[1]: float(t[2]) for t in by["VARIANT"]}
    var_nrt = {t[1]: [int(x) for x in t[2:]]
               for t in by["VARIANTNRT"]}
    check(sorted(var) == sorted(variants), "VARIANT coverage")
    for name, (Tv, hv, zv, s0v, smv) in variants.items():
        want, _ = brute(Tv, hv, zv, s0v, smv)
        check(close(var[name], want),
              "VARIANT %s optimum" % name)
        check(feasible(Tv, s0v, smv, var_nrt[name])
              and close(price(Tv, hv, zv, var_nrt[name]), want),
              "VARIANTNRT %s feasible and optimal" % name)
    check(close(var["sigma60"], 2 * opt)
          and var_nrt["sigma60"] == nrt_opt,
          "sigma doubling scales cost, placement fixed")
    check(close(var["z205"], opt * 2.05 / Z)
          and var_nrt["z205"] == nrt_opt,
          "z scaling exact, placement fixed")
    check(var_nrt["flath"] == [0, 0, 0, 0, 20, 0],
          "flat h concentrates at stage 5")
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    # extract the script's local functions verbatim and
    # drive them with Taraz on random small chains
    with open(os.path.join(ROOT, "samples", "ie-course",
                           "safetystock1080.m")) as fh:
        src = fh.read()
    funcs = src[src.index("\nfunction ") + 1:]
    check("function [cost, S, NRT] = gwExact" in funcs,
          "solver functions extracted from script")

    rng = random.Random(1080)
    instances = []
    for _ in range(48):
        n = rng.randint(2, 6)
        T = [rng.randint(1, 7) for _ in range(n)]
        h = [rng.randint(1, 20) for _ in range(n)]
        zsig = rng.choice([10.0, 25.5, 49.5, 80.0])
        s0 = rng.randint(0, 3)
        smax = rng.randint(0, min(8, s0 + sum(T)))
        force = rng.choice([0, 0] + list(range(1, n)))
        if force:
            # a forced zero quote caps the customer quote
            # at the downstream lead time; stay feasible
            smax = min(smax, sum(T[force:]))
        instances.append((T, h, zsig, s0, smax, force))
    # degenerate: single stage; quote covering all lead
    # time (zero NRT, zero cost); zero lead times
    instances.append(([5], [3], 49.5, 0, 2, 0))
    instances.append(([3, 4], [2, 9], 49.5, 1, 8, 0))
    instances.append(([0, 0, 3], [1, 5, 9], 25.5, 0, 1, 0))

    lines = []
    for idx, (T, h, zsig, s0, smax, force) in enumerate(
            instances):
        lines.append(
            "[c, ~, nr] = gwExact([%s], [%s], %r, %d, %d, %d);"
            % (" ".join(map(str, T)), " ".join(map(str, h)),
               zsig, s0, smax, force))
        lines.append(
            "fprintf('RAND %d %%.10g %%s\\n', c, "
            "sprintf('%%g ', nr));" % idx)
    gen = "\n".join(lines) + "\n\n" + funcs
    with tempfile.NamedTemporaryFile(
            "w", suffix=".m", delete=False) as fh:
        fh.write(gen)
        path = fh.name
    try:
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"), path],
            capture_output=True, text=True, cwd=ROOT)
    finally:
        os.unlink(path)
    check(out.returncode == 0, "random driver runs")
    got = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok and tok[0] == "RAND":
            got[int(tok[1])] = (float(tok[2]),
                                [int(float(x))
                                 for x in tok[3:]])
    check(len(got) == len(instances), "RAND coverage")
    for idx, (T, h, zsig, s0, smax, force) in enumerate(
            instances):
        if idx not in got:
            check(False, "RAND %d present" % idx)
            continue
        c, nrt = got[idx]
        want, _ = brute(T, h, zsig, s0, smax, force=force)
        check(close(c, want), "RAND %d optimum" % idx)
        check(feasible(T, s0, smax, nrt, force=force)
              and close(price(T, h, zsig, nrt), want),
              "RAND %d NRT feasible and optimal" % idx)
    return checks


def main():
    t0 = time.time()
    checks = script_checks()
    print("ie1080 script checks %d/%d in %.1fs"
          % (sum(1 for ok, _ in checks if ok), len(checks),
             time.time() - t0))
    t1 = time.time()
    rchecks = random_checks()
    print("ie1080 random witness checks %d/%d in %.1fs"
          % (sum(1 for ok, _ in rchecks if ok),
             len(rchecks), time.time() - t1))
    total = checks + rchecks
    passed = sum(1 for ok, _ in total if ok)
    print("PASS %d/%d" % (passed, len(total)))
    return 0 if passed == len(total) else 1


if __name__ == "__main__":
    sys.exit(main())
