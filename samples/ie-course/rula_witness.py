#!/usr/bin/env python3
"""Independent witness for rula.m (RULA rapid
upper limb assessment: twelve synthetic
workstations from observed angles and flags
through the McAtamney and Corlett segment
bands and Tables A/B/C to grand score 1..7
and action levels, exposure weighting by
minutes and crew, eight ergonomic
interventions priced alone and in exact best
combinations under five budgets, greedy
reduction per cost, upper-arm, neck, wrist,
load and muscle-use sensitivity, leave-one-
task-out).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script (named-field task dicts and
itertools subsets here, indexed matrices, bit
decoding and a scoreRow function there).  Beyond
recomputation, Tables A, B and C are asserted
monotone non-decreasing along every axis with
the published ranges (A within 1..9, B within
1..9, C within 1..7), the exact combinations
are asserted unique at each budget, segment
scores are asserted inside their published
ranges, exposure shares to sum to 100, Pareto
ranks to be a permutation ending at 100, and
the headline claims (full 1..7 spread,
exposure peak at the grand-3 scan station
rather than either grand-7 task, greedy 290
short of exact at budget 90, upper-arm, neck
and wrist saturation plateaus, force double-
counting at the 2 kg static edge, muscle-B
asymmetry) asserted independently.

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

# Published tables (McAtamney and Corlett 1993).
# A[(upper, lower)] = row over (wrist, twist)
TABLE_A = {
    (1, 1): [1, 2, 2, 2, 2, 3, 3, 3],
    (1, 2): [2, 2, 2, 2, 3, 3, 3, 3],
    (1, 3): [2, 3, 3, 3, 3, 3, 4, 4],
    (2, 1): [2, 3, 3, 3, 3, 4, 4, 4],
    (2, 2): [3, 3, 3, 3, 3, 4, 4, 4],
    (2, 3): [3, 4, 4, 4, 4, 4, 5, 5],
    (3, 1): [3, 3, 4, 4, 4, 4, 5, 5],
    (3, 2): [3, 4, 4, 4, 4, 4, 5, 5],
    (3, 3): [4, 4, 4, 4, 4, 4, 5, 5],
    (4, 1): [4, 4, 4, 4, 4, 5, 5, 5],
    (4, 2): [4, 4, 4, 4, 4, 5, 5, 5],
    (4, 3): [4, 4, 4, 5, 5, 5, 6, 6],
    (5, 1): [5, 5, 5, 5, 5, 6, 6, 7],
    (5, 2): [5, 6, 6, 6, 6, 7, 7, 7],
    (5, 3): [6, 6, 6, 7, 7, 7, 7, 8],
    (6, 1): [7, 7, 7, 7, 7, 8, 8, 9],
    (6, 2): [8, 8, 8, 8, 8, 9, 9, 9],
    (6, 3): [9, 9, 9, 9, 9, 9, 9, 9],
}
# B[neck] = row over (trunk, legs)
TABLE_B = {
    1: [1, 3, 2, 3, 3, 4, 5, 5, 6, 6, 7, 7],
    2: [2, 3, 2, 3, 4, 5, 5, 5, 6, 7, 7, 7],
    3: [3, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 7],
    4: [5, 5, 5, 6, 6, 7, 7, 7, 7, 7, 8, 8],
    5: [7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8],
    6: [8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9],
}
# C[score_c capped at 8 - 1][score_d capped at 7 - 1]
TABLE_C = [
    [1, 2, 3, 3, 4, 5, 5],
    [2, 2, 3, 4, 4, 5, 5],
    [3, 3, 3, 4, 4, 5, 6],
    [3, 3, 3, 4, 5, 6, 6],
    [4, 4, 4, 5, 6, 7, 7],
    [4, 4, 5, 6, 6, 7, 7],
    [5, 5, 6, 6, 7, 7, 7],
    [5, 5, 6, 7, 7, 7, 7],
]
FIELDS = ("upper_deg shoulder_raised abducted supported "
          "lower_deg cross_midline wrist_deg wrist_dev "
          "twist_end neck_deg neck_twist neck_side "
          "trunk_deg trunk_twist trunk_side legs "
          "load_kg load_mode muscle_a muscle_b "
          "minutes workers").split()


def task(*vals):
    assert len(vals) == len(FIELDS)
    return dict(zip(FIELDS, vals))


TASKS = [
    task(10, 0, 0, 0, 80, 0, 0, 0, 1, 5, 0, 0, 0, 0, 0, 1,
         1, 0, 0, 0, 60, 4),
    task(15, 0, 0, 0, 75, 0, 0, 0, 1, 8, 0, 0, 0, 0, 0, 1,
         1, 0, 1, 0, 90, 6),
    task(30, 0, 0, 0, 70, 0, 10, 1, 1, 25, 0, 0, 10, 0, 0,
         1, 1, 0, 1, 1, 75, 5),
    task(50, 0, 0, 0, 50, 0, 20, 0, 1, 25, 0, 0, 35, 0, 0,
         1, 1, 0, 1, 1, 45, 3),
    task(100, 0, 0, 0, 30, 0, 10, 0, 1, -5, 0, 0, 0, 0, 0,
         1, 1, 0, 0, 0, 50, 2),
    task(-30, 0, 0, 1, 90, 0, 0, 0, 1, 5, 0, 0, 0, 0, 0, 1,
         1, 0, 0, 0, 40, 2),
    task(70, 1, 1, 0, 40, 1, 25, 1, 2, 35, 0, 1, 55, 1, 1,
         2, 8, 1, 1, 1, 35, 2),
    task(20, 0, 0, 0, 85, 0, 20, 1, 1, 5, 0, 0, 5, 0, 0, 1,
         1, 0, 1, 0, 120, 8),
    task(40, 1, 0, 0, 65, 0, 18, 0, 1, 28, 0, 0, 25, 1, 0,
         1, 1, 0, 1, 0, 55, 4),
    task(65, 0, 0, 0, 75, 0, 0, 0, 1, 15, 0, 0, 65, 0, 0,
         1, 1, 0, 1, 0, 65, 3),
    task(85, 1, 0, 0, 45, 0, 22, 1, 1, 18, 0, 0, 5, 0, 0,
         2, 5, 0, 1, 0, 80, 5),
    task(110, 1, 1, 0, 30, 1, 35, 1, 2, 45, 1, 1, 80, 1, 1,
         2, 18, 2, 1, 1, 25, 1),
]


def changed(base, **kw):
    out = dict(base)
    out.update(kw)
    return out


# (task index 0-based, cost, new observed row)
IMP = [
    (3, 45, changed(TASKS[3], upper_deg=30, lower_deg=75,
                    wrist_deg=10, neck_deg=15,
                    trunk_deg=10)),
    (6, 30, changed(TASKS[6], upper_deg=40,
                    shoulder_raised=0, abducted=0,
                    lower_deg=75, cross_midline=0,
                    wrist_deg=10, wrist_dev=0, twist_end=1,
                    neck_deg=15, neck_side=0, trunk_deg=15,
                    trunk_twist=0, trunk_side=0, legs=1,
                    load_kg=1, load_mode=0)),
    (10, 45, changed(TASKS[10], upper_deg=40,
                     shoulder_raised=0, lower_deg=80,
                     wrist_deg=10, wrist_dev=0, legs=1)),
    (8, 40, changed(TASKS[8], upper_deg=25,
                    shoulder_raised=0, wrist_deg=10,
                    neck_deg=15, trunk_deg=10,
                    trunk_twist=0)),
    (4, 20, changed(TASKS[4], upper_deg=40, lower_deg=80,
                    wrist_deg=0, neck_deg=5)),
    (2, 45, changed(TASKS[2], upper_deg=15, wrist_deg=0,
                    wrist_dev=0, neck_deg=8, trunk_deg=0)),
    (11, 60, changed(TASKS[11], upper_deg=30,
                     shoulder_raised=0, abducted=0,
                     lower_deg=70, cross_midline=0,
                     wrist_deg=10, wrist_dev=0, twist_end=1,
                     neck_deg=15, neck_twist=0, neck_side=0,
                     trunk_deg=15, trunk_twist=0,
                     trunk_side=0, legs=1, load_kg=1,
                     load_mode=0)),
    (7, 51, changed(TASKS[7], wrist_deg=0, wrist_dev=0)),
]
NT, NI, BUDGET = 12, 8, 90


def score(t):
    ua = t["upper_deg"]
    upper = (1 if -20 <= ua <= 20
             else 2 if ua < -20 or ua <= 45
             else 3 if ua <= 90 else 4) \
        + t["shoulder_raised"] + t["abducted"] - t["supported"]
    upper = max(1, min(6, upper))
    lower = (1 if 60 <= t["lower_deg"] <= 100 else 2) \
        + t["cross_midline"]
    wrist = (1 if t["wrist_deg"] == 0
             else 2 if abs(t["wrist_deg"]) <= 15 else 3) \
        + t["wrist_dev"]
    twist = t["twist_end"]
    nd = t["neck_deg"]
    neck = (4 if nd < 0 else 1 if nd <= 10
            else 2 if nd <= 20 else 3) \
        + t["neck_twist"] + t["neck_side"]
    td = t["trunk_deg"]
    trunk = (1 if td == 0 else 2 if td <= 20
             else 3 if td <= 60 else 4) \
        + t["trunk_twist"] + t["trunk_side"]
    legs = t["legs"]
    kg, mode = t["load_kg"], t["load_mode"]
    if mode == 2 or (kg > 10 and mode == 1):
        force = 3
    elif kg > 10 or (2 <= kg <= 10 and mode == 1):
        force = 2
    elif 2 <= kg <= 10:
        force = 1
    else:
        force = 0
    post_a = TABLE_A[(upper, lower)][(wrist - 1) * 2 + twist - 1]
    post_b = TABLE_B[neck][(trunk - 1) * 2 + legs - 1]
    score_c = post_a + t["muscle_a"] + force
    score_d = post_b + t["muscle_b"] + force
    grand = TABLE_C[min(score_c, 8) - 1][min(score_d, 7) - 1]
    return [upper, lower, wrist, twist, neck, trunk, legs,
            force, post_a, post_b, t["muscle_a"],
            t["muscle_b"], score_c, score_d, grand]


def level(s):
    return 1 if s <= 2 else 2 if s <= 4 else 3 if s <= 6 else 4


def main():
    # Published-table structure: ranges and monotonicity.
    for row in TABLE_A.values():
        assert len(row) == 8 and all(1 <= v <= 9 for v in row)
        assert row == sorted(row)
    for lower in (1, 2, 3):
        for col in range(8):
            vals = [TABLE_A[(u, lower)][col] for u in range(1, 7)]
            assert vals == sorted(vals)
    for upper in range(1, 7):
        for col in range(8):
            vals = [TABLE_A[(upper, lo)][col] for lo in (1, 2, 3)]
            assert vals == sorted(vals)
    for neck, row in TABLE_B.items():
        assert len(row) == 12 and all(1 <= v <= 9 for v in row)
        for legs in (1, 2):
            vals = [row[(tr - 1) * 2 + legs - 1]
                    for tr in range(1, 7)]
            assert vals == sorted(vals), (neck, legs, vals)
        for tr in range(1, 7):
            assert row[(tr - 1) * 2] <= row[(tr - 1) * 2 + 1]
    for col in range(12):
        vals = [TABLE_B[n][col] for n in range(1, 7)]
        assert vals == sorted(vals), (col, vals)
    assert len(TABLE_C) == 8
    for row in TABLE_C:
        assert len(row) == 7 and all(1 <= v <= 7 for v in row)
        assert row == sorted(row)
    for d in range(7):
        col = [TABLE_C[c][d] for c in range(8)]
        assert col == sorted(col)

    res = [score(t) for t in TASKS]
    ranges = [(1, 6), (1, 3), (1, 4), (1, 2), (1, 6), (1, 6),
              (1, 2), (0, 3), (1, 9), (1, 9), (0, 1), (0, 1),
              (1, 13), (1, 12), (1, 7)]
    for r in res:
        for v, (lo, hi) in zip(r, ranges):
            assert lo <= v <= hi, (r, v, lo, hi)
    grand = [r[14] for r in res]
    pm = [t["minutes"] * t["workers"] for t in TASKS]
    expo = [s * p for s, p in zip(grand, pm)]
    tot_pm, tot_expo = sum(pm), sum(expo)
    w_mean = tot_expo / tot_pm
    dur_mean = sum(s * t["minutes"]
                   for s, t in zip(grand, TASKS)) \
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
    peak_i = max(range(NT), key=lambda i: grand[i])
    n5 = sum(1 for s in grand if s >= 5)
    pm5 = sum(p for s, p in zip(grand, pm) if s >= 5)
    n7 = sum(1 for s in grand if s >= 7)

    new_grand = [score(new)[14] for _, _, new in IMP]
    red = [(grand[a] - new_grand[j]) * pm[a]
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

    # Saturation / plateau / asymmetry claims, independently.
    upper_sweep = [score(changed(TASKS[10], upper_deg=ua))
                   for ua in range(-30, 121, 15)]
    assert all(r[14] == 6 for r in upper_sweep[:9])
    assert upper_sweep[-1][14] == 7
    neck_sweep = [score(changed(TASKS[8], neck_deg=nd))
                  for nd in (-10, 0, 5, 10, 15, 20, 25, 30, 40)]
    assert neck_sweep[0][14] == 7
    assert all(r[14] == 6 for r in neck_sweep[1:])
    assert [r[4] for r in neck_sweep] == [4, 1, 1, 1, 2, 2,
                                          3, 3, 3]
    wrist_sweep = [score(changed(TASKS[7], wrist_deg=wd))
                   for wd in (0, 1, 5, 10, 15, 16, 20, 25, 30)]
    assert all(r[14] == 3 for r in wrist_sweep)
    load_sweep = [score(changed(TASKS[3], load_kg=kg,
                                 load_mode=1))
                  for kg in (1, 2, 6, 10, 11, 15, 20)]
    assert [r[7] for r in load_sweep] == [0, 2, 2, 2, 3, 3, 3]
    assert [r[14] for r in load_sweep] == [6, 7, 7, 7, 7, 7, 7]
    assert load_sweep[0][12] == 5 and load_sweep[1][12] == 7
    assert load_sweep[0][13] == 5 and load_sweep[1][13] == 7
    muscle = [score(changed(TASKS[2], muscle_a=ma, muscle_b=mb))
              for ma in (0, 1) for mb in (0, 1)]
    assert [r[14] for r in muscle] == [3, 4, 3, 4]
    assert grand == [1, 2, 4, 6, 5, 1, 7, 3, 6, 5, 6, 7]
    assert max(expo) == expo[7] and grand[7] == 3
    assert best[90][0] - gred == 290

    with open(os.path.join(HERE, "rula.m")) as fh:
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

    take_row([NT, NI, BUDGET, sum(grand) / NT, dur_mean,
              w_mean, tot_pm, tot_expo, grand[peak_i],
              peak_i + 1, n5, 100 * pm5 / tot_pm, n7,
              100 * max(expo) / tot_expo, best[90][0],
              100 * best[90][0] / tot_expo],
             exact_cols=(0, 1, 2, 6, 7, 8, 9, 10, 12, 14))

    for upper in range(1, 7):
        for lower in (1, 2, 3):
            for v in TABLE_A[(upper, lower)]:
                take(v, exact=True)
    for neck in range(1, 7):
        for v in TABLE_B[neck]:
            take(v, exact=True)
    for row in TABLE_C:
        for v in row:
            take(v, exact=True)

    for i, t in enumerate(TASKS):
        take_row([i + 1] + res[i] + [level(grand[i]),
                 t["minutes"], t["workers"], expo[i],
                 100 * expo[i] / tot_expo],
                 exact_cols=tuple(range(20)))

    for lv, (lo, hi) in enumerate([(1, 2), (3, 4), (5, 6),
                                   (7, 7)], start=1):
        idx = [i for i in range(NT) if level(grand[i]) == lv]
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
        take_row([j + 1, a + 1, c, grand[a], new_grand[j],
                  grand[a] - new_grand[j], red[j], red[j] / c,
                  ne, ne / tot_pm, level(grand[a]),
                  level(new_grand[j])],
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

    for ua, r in zip(range(-30, 121, 15), upper_sweep):
        take_row([ua, r[0], r[12], r[13], r[14]],
                 exact_cols=(0, 1, 2, 3, 4))
    for nd, r in zip((-10, 0, 5, 10, 15, 20, 25, 30, 40),
                     neck_sweep):
        take_row([nd, r[4], r[9], r[13], r[14]],
                 exact_cols=(0, 1, 2, 3, 4))
    for wd, r in zip((0, 1, 5, 10, 15, 16, 20, 25, 30),
                     wrist_sweep):
        take_row([wd, r[2], r[8], r[12], r[14]],
                 exact_cols=(0, 1, 2, 3, 4))
    for kg, r in zip((1, 2, 6, 10, 11, 15, 20), load_sweep):
        take_row([kg, r[7], r[12], r[13], r[14]],
                 exact_cols=(0, 1, 2, 3, 4))
    for (ma, mb), r in zip([(0, 0), (0, 1), (1, 0), (1, 1)],
                           muscle):
        take_row([ma, mb, r[12], r[13], r[14]],
                 exact_cols=(0, 1, 2, 3, 4))

    for i in range(NT):
        lpm, lex = tot_pm - pm[i], tot_expo - expo[i]
        take_row([i + 1, lpm, lex, lex / lpm,
                  100 * (lex / lpm / w_mean - 1)],
                 exact_cols=(0, 1, 2))

    expected_bools = [
        grand[peak_i] == 7 and n7 == 2 and min(grand) == 1,
        n5 == 7 and 34 < 100 * pm5 / tot_pm < 35,
        max(expo) == expo[7] and grand[7] == 3,
        best[90][0] == 1550 and best[90][1] == 90,
        gred == 1260 and gcost == 71
        and best[90][0] - gred == 290,
        red[7] > red[2]
        and red[7] / IMP[7][1] > red[2] / IMP[2][1],
        3.72 < w_mean < 3.74 and tot_expo == 12450,
        grand[6] == 7 and grand[11] == 7 and grand[3] == 6,
        level(2) == 1 and level(4) == 2
        and level(6) == 3 and level(7) == 4,
        res[11][12] == 13 and res[11][13] == 12,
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
          f"saturation plateaus, force double-counting "
          f"and muscle asymmetry asserted from the "
          f"sweeps); grand scores {grand}, mean "
          f"{sum(grand) / NT:.2f}, exposure-weighted "
          f"mean {w_mean:.4f} over {tot_pm} "
          f"person-minutes and {tot_expo} "
          f"score-person-minutes, {n5} of {NT} tasks "
          f"at 5+ holding {100 * pm5 / tot_pm:.2f} "
          f"percent of person-minutes, exposure peak "
          f"task 8 at grand 3 with {expo[7]} "
          f"({100 * expo[7] / tot_expo:.2f} percent) "
          f"against both grand-7 tasks at "
          f"{expo[6] + expo[11]}, exact budget-90 "
          f"reduction {best[90][0]} at cost "
          f"{best[90][1]} ({100 * best[90][0] / tot_expo:.2f} "
          f"percent of exposure, weighted mean to "
          f"{(tot_expo - best[90][0]) / tot_pm:.4f}), "
          f"greedy {gred} at cost {gcost}, gap "
          f"{best[90][0] - gred}; integers, indices, "
          f"ranks, flags and booleans exact, other "
          f"values rel. tol. 1e-6).")


if __name__ == "__main__":
    main()
