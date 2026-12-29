#!/usr/bin/env python3
"""Independent witness for most.m (BasicMOST
predetermined motion time system: twelve
assembly-and-pack activities under the General
Move, Controlled Move and Tool Use sequence
models, index values to TMU, normal and standard
time, parameter and Pareto shares, eight method
improvements priced alone and in exact best
combinations under five budgets, greedy
reduction-per-cost, allowance-convention,
index-step and screw-count sensitivity, staffing
by integer crew, a synthetic stopwatch
comparison, leave-one-activity-out).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script (activity dicts keyed by sequence
letters and itertools subsets here, indexed
matrices, parameter codes and bit decoding there).
Beyond recomputation, the exact combinations are
asserted unique at each budget (no other feasible
subset ties the winning reduction at lower or
equal cost), every index value is asserted to lie
in the published table, sequence lengths are
asserted against the three models, parameter TMU
is asserted to sum to the cycle total, Pareto
ranks to be a permutation with cumulative share
ending at 100, and the headline claims (screw
driving peak, top-three share, action-distance
dominance, greedy gap 50, one-step index bias)
asserted independently.

Integers, indices, ranks, flags and booleans are
compared exactly, other values to 1e-6 relative
(the script prints %.10g).
"""
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

SEQ = {1: "ABGABPA", 2: "ABGMXIA", 3: "ABGABP*ABPA"}
TABLE = [0, 1, 3, 6, 10, 16, 24, 32, 42, 54]
# (type, index values, frequency per cycle)
ACT = [
    (1, [6, 0, 1, 6, 0, 3, 0], 1.0),
    (1, [3, 0, 1, 3, 0, 6, 0], 1.0),
    (2, [3, 0, 1, 3, 6, 3, 0], 1.0),
    (1, [3, 0, 1, 3, 0, 3, 0], 4.0),
    (3, [3, 0, 1, 3, 0, 6, 10, 3, 0, 1, 0], 4.0),
    (1, [6, 3, 1, 6, 0, 6, 0], 1.0),
    (2, [3, 0, 3, 6, 3, 10, 0], 1.0),
    (3, [3, 0, 1, 3, 0, 3, 6, 3, 0, 1, 0], 2.0),
    (1, [3, 0, 3, 3, 0, 10, 0], 1.0),
    (3, [6, 0, 1, 6, 0, 3, 16, 6, 0, 1, 0], 1.0),
    (1, [10, 6, 3, 10, 3, 6, 0], 1.0),
    (2, [6, 3, 1, 16, 10, 3, 0], 0.25),
]
# (activity 0-based, cost, new index values)
IMP = [
    (0, 18, [3, 0, 1, 3, 0, 3, 0]),
    (1, 10, [1, 0, 1, 1, 0, 3, 0]),
    (3, 15, [1, 0, 1, 1, 0, 3, 0]),
    (4, 50, [3, 0, 1, 3, 0, 3, 6, 1, 0, 1, 0]),
    (5, 20, [3, 0, 1, 3, 0, 3, 0]),
    (6, 26, [3, 0, 3, 3, 3, 3, 0]),
    (8, 30, [3, 0, 1, 3, 0, 3, 0]),
    (9, 38, [3, 0, 1, 3, 0, 1, 6, 3, 0, 1, 0]),
]
NA, NI, BUDGET, ALLOW = 12, 8, 90, 0.15
PARAMS = "ABGPMXI*"


def std_min(tmu, allow=ALLOW):
    return tmu * 0.036 / 60 * (1 + allow)


def main():
    for typ, idx, _ in ACT:
        assert len(idx) == len(SEQ[typ])
        assert all(v in TABLE for v in idx)
    for a, _, new in IMP:
        assert len(new) == len(SEQ[ACT[a][0]])
        assert all(v in TABLE for v in new)

    isum = [sum(a[1]) for a in ACT]
    tmu = [10 * s * a[2] for s, a in zip(isum, ACT)]
    tot = sum(tmu)
    norm_sec = tot * 0.036
    norm_min = norm_sec / 60
    smin = std_min(tot)
    order = sorted(range(NA), key=lambda i: (-tmu[i], i))
    rank = {i: r + 1 for r, i in enumerate(order)}
    assert sorted(rank.values()) == list(range(1, NA + 1))
    cum_at_rank = {}
    run = 0.0
    for i in order:
        run += tmu[i]
        cum_at_rank[rank[i]] = run
    assert abs(cum_at_rank[NA] - tot) < 1e-9
    top3 = sum(tmu[i] for i in order[:3])

    par = {p: 0.0 for p in PARAMS}
    for typ, idx, f in ACT:
        for ch, v in zip(SEQ[typ], idx):
            par[ch] += 10 * v * f
    assert abs(sum(par.values()) - tot) < 1e-9
    par_order = sorted(PARAMS, key=lambda p: (-par[p], PARAMS.index(p)))
    par_rank = {p: r + 1 for r, p in enumerate(par_order)}

    red = [tmu[a] - 10 * sum(new) * ACT[a][2]
           for a, _, new in IMP]
    best = {}
    for b in (20, 40, 60, 90, 140):
        cands = []
        for r in range(NI + 1):
            for s in itertools.combinations(range(NI), r):
                c = sum(IMP[j][1] for j in s)
                if c <= b:
                    cands.append((sum(red[j] for j in s), c, s))
        win = max(cands, key=lambda x: (x[0], -x[1]))
        ties = [x for x in cands
                if x[0] == win[0] and x[1] <= win[1]]
        assert len(ties) == 1, (b, ties)
        best[b] = win

    gsel, gcost, gred = [], 0, 0.0
    for j in sorted(range(NI), key=lambda j: -red[j] / IMP[j][1]):
        if gcost + IMP[j][1] <= BUDGET:
            gsel.append(j)
            gcost += IMP[j][1]
            gred += red[j]
    gap = best[90][0] - gred

    def shifted(d):
        s = 0.0
        for _, idx, f in ACT:
            vals = [TABLE[min(9, max(0, TABLE.index(v) + d))]
                    if v else 0 for v in idx]
            s += 10 * sum(vals) * f
        return s

    obs_mean, rating = 128.6, 105
    rated = obs_mean * rating / 100

    with open(os.path.join(HERE, "most.m")) as fh:
        source = fh.read()
    printed = [float(v) for v in run_source(source).output]
    cursor = 0
    checks = 0

    def take(expected, exact=False, rel=1e-6):
        nonlocal cursor, checks
        value = printed[cursor]
        cursor += 1
        checks += 1
        if exact:
            assert value == expected, (cursor, value, expected)
        else:
            tol = rel * max(1.0, abs(expected))
            assert abs(value - expected) <= tol, \
                (cursor, value, expected)

    def take_row(row, exact_cols=()):
        for k, v in enumerate(row):
            take(v, exact=(k in exact_cols))

    peak_i = order[0]
    take_row([NA, NI, BUDGET, tot, norm_sec, norm_min,
              100 * ALLOW, smin, smin * 60, 60 / smin,
              480 / smin, tmu[peak_i], peak_i + 1,
              100 * top3 / tot, 100 * par["A"] / tot,
              100 * (norm_sec / rated - 1)],
             exact_cols=(0, 1, 2, 12))

    for typ, idx, _ in ACT:
        padded = idx + [0] * (11 - len(idx))
        for v in padded:
            take(v, exact=True)

    for i, (typ, idx, f) in enumerate(ACT):
        take_row([i + 1, typ, len(idx), f, isum[i],
                  10 * isum[i], tmu[i], 100 * tmu[i] / tot,
                  rank[i], tmu[i] * 0.036,
                  100 * cum_at_rank[rank[i]] / tot],
                 exact_cols=(0, 1, 2, 4, 5, 8))

    for v in TABLE:
        take_row([v, 10 * v, 10 * v * 0.036],
                 exact_cols=(0, 1))
    for m in (1, 10, 100):
        t = tot / 10 * m
        take_row([m, t, t * 0.036], exact_cols=(0,))

    for c, p in enumerate(PARAMS):
        take_row([c + 1, par[p], 100 * par[p] / tot,
                  par_rank[p]], exact_cols=(0, 3))

    for i in order:
        take_row([rank[i], i + 1, tmu[i],
                  100 * tmu[i] / tot,
                  100 * cum_at_rank[rank[i]] / tot],
                 exact_cols=(0, 1))

    for a, _, new in IMP:
        padded = new + [0] * (11 - len(new))
        for v in padded:
            take(v, exact=True)
    for j, (a, c, new) in enumerate(IMP):
        nt = tot - red[j]
        take_row([j + 1, a + 1, c, isum[a], sum(new),
                  red[j], red[j] * 0.036, red[j] / c, nt,
                  std_min(nt)], exact_cols=(0, 1, 2, 3, 4))

    for b in (20, 40, 60, 90, 140):
        win_red, win_cost, win_sel = best[b]
        nt = tot - win_red
        sm = std_min(nt)
        take_row([b, win_cost, win_red, nt, sm, 60 / sm],
                 exact_cols=(0, 1))
        for j in range(NI):
            take(1 if j in win_sel else 0, exact=True)

    for j in range(NI):
        take(1 if j in gsel else 0, exact=True)
    gtot = tot - gred
    take_row([gcost, gred, gtot, std_min(gtot), gap,
              100 * gap / best[90][0]], exact_cols=(0,))

    for pct in (5, 10, 15, 20, 25):
        a = pct / 100
        sm = norm_min * (1 + a)
        alt = norm_min / (1 - a)
        take_row([pct, sm, 60 / sm, 480 / sm, alt,
                  100 * (alt / sm - 1)], exact_cols=(0,))

    for d in (-2, -1, 0, 1, 2):
        t = shifted(d)
        take_row([d, t, t * 0.036, std_min(t),
                  60 / std_min(t), 100 * (t / tot - 1)],
                 exact_cols=(0,))

    for f in (2, 3, 4, 5, 6):
        t = tot + (f - 4) * (10 * isum[3] + 10 * isum[4])
        take_row([f, t, t * 0.036, std_min(t),
                  60 / std_min(t)], exact_cols=(0,))

    for dem in (320, 470, 610, 760, 905):
        need = dem * smin
        crew = math.ceil(need / 480)
        take_row([dem, need, crew,
                  100 * need / (crew * 480),
                  crew * 480 - need, dem / crew],
                 exact_cols=(0, 2))

    take_row([obs_mean, rating, rated, norm_sec,
              norm_sec / rated,
              100 * (norm_sec / rated - 1),
              rated * (1 + ALLOW), smin * 60],
             exact_cols=(1,))

    for i in range(NA):
        nt = tot - tmu[i]
        take_row([i + 1, nt, 100 * tmu[i] / tot,
                  std_min(nt), 60 / std_min(nt)],
                 exact_cols=(0,))

    expected_bools = [
        peak_i == 4 and tmu[peak_i] > 1000,
        48 < 100 * top3 / tot < 49,
        par["A"] > par["P"] > par["*"],
        best[90][0] == 640 and gred == 590,
        gap == 50 and BUDGET - gcost == 15,
        1.02 < norm_sec / rated < 1.03,
        3800 < tot < 3900 and smin > 2.66,
        red[3] > red[7]
        and red[2] / IMP[2][1] > red[1] / IMP[1][1],
        math.ceil(905 * smin / 480) == 6
        and 5 * 480 / smin < 905,
        41 < 100 * par["A"] / tot < 42,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (exact budget "
          f"combinations asserted unique by subset "
          f"enumeration, index values asserted in the "
          f"published table, sequence lengths against "
          f"the three models, parameter TMU summing "
          f"to the cycle total, Pareto ranks a "
          f"permutation ending at 100 percent); cycle "
          f"{tot:.1f} TMU = {norm_sec:.2f} s normal, "
          f"standard {smin:.4f} min at 15 percent "
          f"allowance, {60 / smin:.2f} units/hour, "
          f"peak screw driving {tmu[peak_i]:.0f} TMU "
          f"({100 * tmu[peak_i] / tot:.1f} percent), "
          f"action distance {100 * par['A'] / tot:.2f} "
          f"percent of cycle, exact budget-90 "
          f"reduction {best[90][0]:.0f} TMU at cost "
          f"{best[90][1]} vs greedy {gred:.0f} (gap "
          f"{gap:.0f}), one-step index bias "
          f"{100 * (shifted(1) / tot - 1):+.2f} / "
          f"{100 * (shifted(-1) / tot - 1):+.2f} "
          f"percent, MOST vs rated stopwatch "
          f"{100 * (norm_sec / rated - 1):+.2f} "
          f"percent; integers, indices, ranks, flags "
          f"and booleans exact, other values rel. tol. "
          f"1e-6).")


if __name__ == "__main__":
    main()
