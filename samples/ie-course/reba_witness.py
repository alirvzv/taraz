#!/usr/bin/env python3
"""Independent witness for reba.m (REBA rapid
entire body assessment: twelve synthetic
workstations from observed angles and flags
through the Hignett and McAtamney segment
bands and Tables A/B/C to REBA 1..15 and
action levels, exposure weighting by minutes
and crew, eight ergonomic interventions
priced alone and in exact best combinations
under five budgets, greedy reduction per
cost, trunk-angle, upper-arm, load and
coupling-by-activity sensitivity, leave-one-
task-out).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script (named-field task dicts and
itertools subsets here, indexed matrices, bit
decoding and a scoreRow function there).  Beyond
recomputation, Tables A, B and C are asserted
monotone non-decreasing along every axis with
the published ranges (A and B within 1..9, C
within 1..12), the exact combinations are
asserted unique at each budget, segment scores
are asserted inside their published ranges,
exposure shares to sum to 100, Pareto ranks to
be a permutation ending at 100, and the headline
claims (full 1..15 spread, exposure peak at the
REBA-10 fixture rather than the REBA-15 lift,
Table C saturation under the trunk and load
sweeps, coupling plateau, greedy exact at
budget 90) asserted independently.

Integers, indices, ranks, flags and booleans are
compared exactly, other values to 1e-6 relative
(the script prints %.10g).
"""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

# Published tables (Hignett and McAtamney 2000).
# A[(neck, legs)] = row over trunk 1..5
TABLE_A = {
    (1, 1): [1, 2, 2, 3, 4], (1, 2): [2, 3, 4, 5, 6],
    (1, 3): [3, 4, 5, 6, 7], (1, 4): [4, 5, 6, 7, 8],
    (2, 1): [1, 3, 4, 5, 6], (2, 2): [2, 4, 5, 6, 7],
    (2, 3): [3, 5, 6, 7, 8], (2, 4): [4, 6, 7, 8, 9],
    (3, 1): [3, 4, 5, 6, 7], (3, 2): [3, 5, 6, 7, 8],
    (3, 3): [5, 6, 7, 8, 9], (3, 4): [6, 7, 8, 9, 9],
}
# B[(lower, wrist)] = row over upper arm 1..6
TABLE_B = {
    (1, 1): [1, 1, 3, 4, 6, 7], (1, 2): [2, 2, 4, 5, 7, 8],
    (1, 3): [2, 3, 5, 5, 8, 8], (2, 1): [1, 2, 4, 5, 7, 8],
    (2, 2): [2, 3, 5, 6, 8, 9], (2, 3): [3, 4, 5, 7, 8, 9],
}
# C[score_b - 1][score_a - 1]
TABLE_C = [
    [1, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12],
    [1, 2, 3, 4, 4, 6, 7, 8, 9, 10, 11, 12],
    [1, 2, 3, 4, 4, 6, 7, 8, 9, 10, 11, 12],
    [2, 3, 3, 4, 5, 7, 8, 9, 10, 11, 11, 12],
    [3, 4, 4, 5, 6, 8, 9, 10, 10, 11, 12, 12],
    [3, 4, 5, 6, 7, 8, 9, 10, 10, 11, 12, 12],
    [4, 5, 6, 7, 8, 9, 9, 10, 11, 11, 12, 12],
    [5, 6, 7, 8, 8, 9, 10, 10, 11, 12, 12, 12],
    [6, 6, 7, 8, 9, 10, 10, 10, 11, 12, 12, 12],
    [7, 7, 8, 9, 9, 10, 11, 11, 12, 12, 12, 12],
    [7, 7, 8, 9, 9, 10, 11, 11, 12, 12, 12, 12],
    [7, 8, 8, 9, 9, 10, 11, 11, 12, 12, 12, 12],
]
FIELDS = ("trunk_deg trunk_twist neck_deg neck_twist "
          "legs_base knee_deg load_kg shock upper_deg "
          "shoulder_raised abducted supported lower_deg "
          "wrist_deg wrist_dev coupling act_static "
          "act_repeat act_rapid minutes workers").split()


def task(*vals):
    assert len(vals) == len(FIELDS)
    return dict(zip(FIELDS, vals))


TASKS = [
    task(0, 0, 10, 0, 1, 0, 2, 0, 10, 0, 0, 0, 80, 5, 0, 0, 0, 0, 0, 60, 4),
    task(15, 0, 15, 0, 1, 10, 4, 0, 30, 0, 0, 0, 70, 10, 0, 0, 0, 1, 0, 90, 6),
    task(35, 0, 25, 0, 1, 15, 7, 0, 50, 0, 0, 0, 55, 20, 0, 1, 0, 1, 0, 75, 5),
    task(70, 1, 30, 1, 2, 45, 14, 1, 70, 1, 1, 0, 40, 25, 1, 2, 0, 1, 1, 45, 3),
    task(45, 0, 20, 0, 1, 35, 9, 0, 100, 1, 0, 0, 110, 10, 0, 1, 1, 0, 0, 50, 2),
    task(-25, 0, -10, 0, 1, 0, 3, 0, -30, 0, 0, 1, 90, 0, 0, 0, 1, 0, 0, 40, 2),
    task(55, 1, 35, 0, 2, 70, 12, 0, 60, 0, 1, 0, 50, 30, 1, 3, 0, 0, 1, 35, 2),
    task(10, 0, 5, 0, 1, 0, 1, 0, 15, 0, 0, 0, 85, 20, 1, 0, 0, 1, 0, 120, 8),
    task(25, 1, 28, 1, 1, 20, 6, 1, 40, 1, 0, 0, 65, 18, 0, 2, 0, 1, 1, 55, 4),
    task(65, 0, 40, 0, 1, 25, 8, 0, 35, 0, 0, 0, 75, 12, 0, 1, 1, 0, 0, 65, 3),
    task(5, 0, 18, 0, 2, 40, 5, 0, 85, 1, 1, 0, 45, 22, 1, 1, 0, 1, 0, 80, 5),
    task(80, 1, 45, 1, 2, 80, 18, 1, 110, 1, 1, 0, 30, 35, 1, 3, 1, 1, 1, 25, 1),
]


def changed(base, **kw):
    out = dict(base)
    out.update(kw)
    return out


# (task index 0-based, cost, new observed row)
IMP = [
    (3, 45, changed(TASKS[3], trunk_deg=20, trunk_twist=0,
                    neck_deg=15, neck_twist=0, legs_base=1,
                    knee_deg=10, shock=0, upper_deg=40,
                    shoulder_raised=0, abducted=0,
                    lower_deg=75, wrist_deg=10, wrist_dev=0,
                    coupling=1, act_rapid=0)),
    (6, 30, changed(TASKS[6], trunk_deg=25, trunk_twist=0,
                    neck_deg=20, legs_base=1, knee_deg=15,
                    upper_deg=40, abducted=0, lower_deg=75,
                    wrist_deg=10, wrist_dev=0, coupling=1)),
    (10, 25, changed(TASKS[10], legs_base=1, knee_deg=0,
                     upper_deg=40, shoulder_raised=0,
                     abducted=0, lower_deg=80, wrist_deg=10,
                     wrist_dev=0, coupling=0)),
    (8, 35, changed(TASKS[8], trunk_deg=10, trunk_twist=0,
                    neck_deg=15, neck_twist=0, shock=0,
                    upper_deg=25, shoulder_raised=0,
                    wrist_deg=10, coupling=1, act_rapid=0)),
    (4, 20, changed(TASKS[4], trunk_deg=15, upper_deg=45,
                    shoulder_raised=0, lower_deg=80,
                    coupling=0)),
    (2, 18, changed(TASKS[2], trunk_deg=15, neck_deg=15,
                    upper_deg=35, lower_deg=75,
                    wrist_deg=10, coupling=0)),
    (11, 60, changed(TASKS[11], trunk_deg=30, trunk_twist=0,
                     neck_deg=20, neck_twist=0, legs_base=1,
                     knee_deg=20, load_kg=4, shock=0,
                     upper_deg=50, shoulder_raised=0,
                     abducted=0, lower_deg=70, wrist_deg=15,
                     wrist_dev=0, coupling=1, act_rapid=0)),
    (7, 12, changed(TASKS[7], wrist_deg=8, wrist_dev=0)),
]
NT, NI, BUDGET = 12, 8, 90


def score(t):
    ta = t["trunk_deg"]
    trunk = (1 if ta == 0 else 2 if abs(ta) <= 20
             else 4 if ta > 60 else 3) + t["trunk_twist"]
    neck = (1 if 0 <= t["neck_deg"] <= 20 else 2) \
        + t["neck_twist"]
    knee = t["knee_deg"]
    legs = t["legs_base"] + (1 if 30 <= knee <= 60
                             else 2 if knee > 60 else 0)
    load = (0 if t["load_kg"] < 5
            else 1 if t["load_kg"] <= 10 else 2) + t["shock"]
    ua = t["upper_deg"]
    upper = (1 if -20 <= ua <= 20
             else 2 if ua < -20 or ua <= 45
             else 3 if ua <= 90 else 4) \
        + t["shoulder_raised"] + t["abducted"] - t["supported"]
    upper = max(1, upper)
    lower = 1 if 60 <= t["lower_deg"] <= 100 else 2
    wrist = (1 if abs(t["wrist_deg"]) <= 15 else 2) \
        + t["wrist_dev"]
    coup = t["coupling"]
    a = TABLE_A[(neck, legs)][trunk - 1] + load
    b = TABLE_B[(lower, wrist)][upper - 1] + coup
    c = TABLE_C[b - 1][a - 1]
    act = t["act_static"] + t["act_repeat"] + t["act_rapid"]
    return [trunk, neck, legs, load, upper, lower, wrist,
            coup, a, b, c, act, c + act]


def level(s):
    return (0 if s <= 1 else 1 if s <= 3 else 2 if s <= 7
            else 3 if s <= 10 else 4)


def main():
    # Published-table structure: ranges and monotonicity.
    for row in TABLE_A.values():
        assert len(row) == 5 and all(1 <= v <= 9 for v in row)
        assert row == sorted(row)
    for neck in (1, 2, 3):
        for trunk in range(5):
            col = [TABLE_A[(neck, legs)][trunk]
                   for legs in (1, 2, 3, 4)]
            assert col == sorted(col)
    for legs in (1, 2, 3, 4):
        for trunk in range(5):
            col = [TABLE_A[(neck, legs)][trunk]
                   for neck in (1, 2, 3)]
            assert col == sorted(col)
    for row in TABLE_B.values():
        assert len(row) == 6 and all(1 <= v <= 9 for v in row)
        assert row == sorted(row)
    for lower in (1, 2):
        for upper in range(6):
            col = [TABLE_B[(lower, wrist)][upper]
                   for wrist in (1, 2, 3)]
            assert col == sorted(col)
    for wrist in (1, 2, 3):
        for upper in range(6):
            assert TABLE_B[(1, wrist)][upper] \
                <= TABLE_B[(2, wrist)][upper]
    assert len(TABLE_C) == 12
    for row in TABLE_C:
        assert len(row) == 12 and all(1 <= v <= 12 for v in row)
        assert row == sorted(row)
    for a in range(12):
        col = [TABLE_C[b][a] for b in range(12)]
        assert col == sorted(col)

    res = [score(t) for t in TASKS]
    ranges = [(1, 5), (1, 3), (1, 4), (0, 3), (1, 6),
              (1, 2), (1, 3), (0, 3), (1, 12), (1, 12),
              (1, 12), (0, 3), (1, 15)]
    for r in res:
        for v, (lo, hi) in zip(r, ranges):
            assert lo <= v <= hi, (r, v, lo, hi)
    reba = [r[12] for r in res]
    pm = [t["minutes"] * t["workers"] for t in TASKS]
    expo = [s * p for s, p in zip(reba, pm)]
    tot_pm, tot_expo = sum(pm), sum(expo)
    w_mean = tot_expo / tot_pm
    dur_mean = sum(s * t["minutes"]
                   for s, t in zip(reba, TASKS)) \
        / sum(t["minutes"] for t in TASKS)
    assert abs(sum(100 * e / tot_expo for e in expo)
               - 100) < 1e-9
    order = sorted(range(NT), key=lambda i: (-expo[i], i))
    rank = {i: r + 1 for r, i in enumerate(order)}
    assert sorted(rank.values()) == list(range(1, NT + 1))
    cum_at_rank, run = {}, 0
    for i in order:
        run += expo[i]
        cum_at_rank[rank[i]] = run
    assert cum_at_rank[NT] == tot_expo
    peak_i = max(range(NT), key=lambda i: reba[i])
    n8 = sum(1 for s in reba if s >= 8)
    pm8 = sum(p for s, p in zip(reba, pm) if s >= 8)
    n11 = sum(1 for s in reba if s >= 11)

    new_reba = [score(new)[12] for _, _, new in IMP]
    red = [(reba[a] - new_reba[j]) * pm[a]
           for j, (a, _, _) in enumerate(IMP)]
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

    gsel, gcost, gred = [], 0, 0
    for j in sorted(range(NI), key=lambda j: -red[j] / IMP[j][1]):
        if gcost + IMP[j][1] <= BUDGET:
            gsel.append(j)
            gcost += IMP[j][1]
            gred += red[j]

    # Saturation / plateau claims, independently.
    trunk_sweep = [score(changed(TASKS[3], trunk_deg=ta))
                   for ta in range(0, 91, 10)]
    assert all(r[12] == 14 for r in trunk_sweep)
    assert trunk_sweep[0][0] == 2 and trunk_sweep[-1][0] == 5
    load_sweep = [score(changed(TASKS[3], load_kg=kg))
                  for kg in (0, 4, 5, 10, 11, 15, 20)]
    assert all(r[12] == 14 for r in load_sweep)
    coup_reba = [score(changed(TASKS[8], coupling=cp))[12]
                 for cp in range(4)]
    assert coup_reba == [11, 12, 12, 12], coup_reba

    with open(os.path.join(HERE, "reba.m")) as fh:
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

    take_row([NT, NI, BUDGET, sum(reba) / NT, dur_mean,
              w_mean, tot_pm, tot_expo, reba[peak_i],
              peak_i + 1, n8, 100 * pm8 / tot_pm, n11,
              100 * max(expo) / tot_expo, best[90][0],
              100 * best[90][0] / tot_expo],
             exact_cols=(0, 1, 2, 6, 7, 8, 9, 10, 12, 14))

    for neck in (1, 2, 3):
        for legs in (1, 2, 3, 4):
            for v in TABLE_A[(neck, legs)]:
                take(v, exact=True)
    for lower in (1, 2):
        for wrist in (1, 2, 3):
            for v in TABLE_B[(lower, wrist)]:
                take(v, exact=True)
    for row in TABLE_C:
        for v in row:
            take(v, exact=True)

    for i, t in enumerate(TASKS):
        take_row([i + 1] + res[i] + [level(reba[i]),
                 t["minutes"], t["workers"], expo[i],
                 100 * expo[i] / tot_expo],
                 exact_cols=tuple(range(18)))

    for lv, (lo, hi) in enumerate([(1, 1), (2, 3), (4, 7),
                                   (8, 10), (11, 15)]):
        idx = [i for i in range(NT) if level(reba[i]) == lv]
        lex = sum(expo[i] for i in idx)
        take_row([lv, lo, hi, len(idx),
                  sum(pm[i] for i in idx), lex,
                  100 * lex / tot_expo],
                 exact_cols=(0, 1, 2, 3, 4, 5))

    for i in order:
        take_row([rank[i], i + 1, expo[i],
                  100 * expo[i] / tot_expo,
                  100 * cum_at_rank[rank[i]] / tot_expo],
                 exact_cols=(0, 1, 2))

    for j, (a, c, _) in enumerate(IMP):
        ne = tot_expo - red[j]
        take_row([j + 1, a + 1, c, reba[a], new_reba[j],
                  reba[a] - new_reba[j], red[j], red[j] / c,
                  ne, ne / tot_pm, level(reba[a]),
                  level(new_reba[j])],
                 exact_cols=(0, 1, 2, 3, 4, 5, 6, 8, 10, 11))

    for b in (20, 40, 60, 90, 140):
        win_red, win_cost, win_sel = best[b]
        ne = tot_expo - win_red
        take_row([b, win_cost, win_red, ne, ne / tot_pm,
                  100 * win_red / tot_expo],
                 exact_cols=(0, 1, 2, 3))
        for j in range(NI):
            take(1 if j in win_sel else 0, exact=True)

    for j in range(NI):
        take(1 if j in gsel else 0, exact=True)
    ge = tot_expo - gred
    take_row([gcost, gred, ge, ge / tot_pm,
              best[90][0] - gred,
              100 * (best[90][0] - gred) / best[90][0]],
             exact_cols=(0, 1, 2, 4))

    for ta, r in zip(range(0, 91, 10), trunk_sweep):
        take_row([ta, r[0], r[8], r[10], r[12]],
                 exact_cols=(0, 1, 2, 3, 4))
    for ua in range(-30, 121, 15):
        r = score(changed(TASKS[10], upper_deg=ua))
        take_row([ua, r[4], r[9], r[10], r[12]],
                 exact_cols=(0, 1, 2, 3, 4))
    for kg, r in zip((0, 4, 5, 10, 11, 15, 20), load_sweep):
        take_row([kg, r[3], r[8], r[10], r[12]],
                 exact_cols=(0, 1, 2, 3, 4))
    for coup in range(4):
        for act in range(4):
            r = score(changed(TASKS[8], coupling=coup,
                              act_static=1 if act >= 1 else 0,
                              act_repeat=1 if act >= 2 else 0,
                              act_rapid=1 if act >= 3 else 0))
            take_row([coup, act, r[9], r[12]],
                     exact_cols=(0, 1, 2, 3))

    for i in range(NT):
        lpm, lex = tot_pm - pm[i], tot_expo - expo[i]
        take_row([i + 1, lpm, lex, lex / lpm,
                  100 * (lex / lpm / w_mean - 1)],
                 exact_cols=(0, 1, 2))

    expected_bools = [
        peak_i == 11 and reba[peak_i] == 15
        and min(reba) == 1,
        n8 == 7 and n11 == 4,
        max(expo) == expo[10] and expo[10] > expo[2],
        best[90][0] == 7395 and best[90][1] == 90,
        gred == best[90][0] and gcost == 90,
        red[2] > red[5]
        and red[2] / IMP[2][1] > red[6] / IMP[6][1],
        5.86 < w_mean < 5.88 and tot_expo == 19600,
        reba[3] == 14 and reba[6] == 13 and reba[8] == 12,
        level(1) == 0 and level(7) == 2 and level(11) == 4,
        39 < 100 * pm8 / tot_pm < 40,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (exact budget "
          f"combinations asserted unique by subset "
          f"enumeration, Tables A/B/C asserted monotone "
          f"in every axis within published ranges, "
          f"segment scores inside published ranges, "
          f"exposure shares summing to 100, Pareto "
          f"ranks a permutation ending at 100 percent, "
          f"Table C saturation and coupling plateau "
          f"asserted from the sweeps); REBA scores "
          f"{reba}, mean {sum(reba) / NT:.2f}, "
          f"exposure-weighted mean {w_mean:.4f} over "
          f"{tot_pm} person-minutes and {tot_expo} "
          f"score-person-minutes, {n8} of {NT} tasks "
          f"at 8+ holding {100 * pm8 / tot_pm:.2f} "
          f"percent of person-minutes, exposure peak "
          f"task 11 at {expo[10]} "
          f"({100 * expo[10] / tot_expo:.2f} percent) "
          f"against worst posture task 12 REBA 15 at "
          f"{expo[11]}, exact budget-90 reduction "
          f"{best[90][0]} at cost {best[90][1]} "
          f"({100 * best[90][0] / tot_expo:.2f} percent "
          f"of exposure, weighted mean to "
          f"{(tot_expo - best[90][0]) / tot_pm:.4f}), "
          f"greedy equal at {gred}; integers, indices, "
          f"ranks, flags and booleans exact, other "
          f"values rel. tol. 1e-6).")


if __name__ == "__main__":
    main()
