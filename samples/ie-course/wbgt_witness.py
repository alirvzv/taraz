#!/usr/bin/env python3
"""Independent witness for wbgt.m (heat stress by
WBGT and work-rest cycles: twelve foundry-and-yard
tasks with wet-bulb/globe/dry-bulb temperatures,
solar flag, metabolic rate and clothing adjustment;
effective WBGT against a synthetic metabolic
screening limit, allowed work fractions, eight
controls priced alone, exact best combinations
under five budgets by subset enumeration, greedy
benefit-per-cost, climate/metabolic/acclimatisation/
clothing sensitivity, dry-bulb rank displacement,
leave-one-task-out).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script (task dicts and itertools subsets
here, indexed vectors and bit decoding there).
Beyond recomputation, the exact combinations are
asserted unique at each budget (no other feasible
subset ties the winning reduction at lower or equal
cost), the greedy gap and the zero benefit of the
cooled-rest and hydration controls are asserted
from recomputed values, effective-WBGT ranks are
checked to be a permutation, durations to sum to
480, and the headline claims (peak task, seven over
limit, five at the work-fraction floor, dry-bulb
displacement 23) asserted independently.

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

# (minutes, Tnwb, Tg, Tdb, solar, metabolic W, clothing)
TASKS = [
    (60, 26, 42, 36, 0, 300, 3), (45, 26, 46, 35, 0, 360, 6),
    (45, 25, 40, 33, 0, 330, 3), (60, 24, 34, 31, 0, 240, 3),
    (45, 23, 29, 28, 0, 150, 0), (45, 25, 43, 37, 1, 180, 0),
    (45, 26, 45, 38, 1, 420, 0), (30, 26, 44, 37, 1, 390, 0),
    (30, 24, 36, 32, 0, 270, 3), (30, 23, 32, 29, 0, 210, 0),
    (30, 21, 24, 24, 0, 100, 0), (15, 22, 26, 25, 0, 120, 0),
]
# (dTnwb, dTg, dTdb, dMetabolic, dClothing, cost, mask)
CONTROLS = [
    (-1.5, -2, 0, 0, 0, 30, "111110001111"),
    (0, -6, 0, 0, 0, 30, "111000000000"),
    (0, -8, -2, 0, 0, 12, "000001110000"),
    (0, 0, 0, -140, 0, 40, "000000110000"),
    (0, 0, 0, 0, -3, 8, "111111111111"),
    (-2, -6, -4, 0, 0, 5, "000000110000"),
    (-2, -3, 0, 0, 0, 12, "000000000010"),
    (0, 0, 0, 0, 0, 4, "111111111111"),
]
NT, NC, BUDGET = 12, 8, 80


def limit(met):
    return 34.0 - 0.02 * met


def work_frac(eff, met, off=0.0):
    lim = limit(met) + off
    if eff <= lim:
        return 1.0
    if eff >= lim + 3.5:
        return 0.25
    return 1.0 - 0.75 * (eff - lim) / 3.5


def evaluate(sel=(), d_tnwb=0.0, met_scale=1.0, off=0.0,
             cav_mode=0, skip=None):
    rows = []
    for i, (dur, tn, tg, td, solar, met, cav) in enumerate(TASKS):
        if i == skip:
            continue
        tn, met = tn + d_tnwb, met * met_scale
        if cav_mode < 0:
            cav = 0
        elif cav_mode > 0:
            cav = cav + 3
        for j in sel:
            if CONTROLS[j][6][i] == "1":
                d = CONTROLS[j]
                tn += d[0]
                tg += d[1]
                td += d[2]
                met = max(80.0, met + d[3])
                cav = max(0.0, cav + d[4])
        wbgt = (0.7 * tn + 0.2 * tg + 0.1 * td if solar
                else 0.7 * tn + 0.3 * tg)
        rows.append((i, dur, wbgt, wbgt + cav, met))
    tot = sum(r[1] for r in rows)
    peak_row = max(rows, key=lambda r: r[3])
    return {
        "tot": tot,
        "twa_wbgt": sum(r[1] * r[2] for r in rows) / tot,
        "twa_eff": sum(r[1] * r[3] for r in rows) / tot,
        "twa_met": sum(r[1] * r[4] for r in rows) / tot,
        "peak": peak_row[3], "peak_i": peak_row[0],
        "exc": sum(r[1] * max(0.0, r[3] - limit(r[4]) - off)
                   for r in rows),
        "work": sum(r[1] * work_frac(r[3], r[4], off)
                    for r in rows),
        "over": sum(1 for r in rows
                    if r[3] > limit(r[4]) + off),
    }


def ranks(values):
    return [1 + sum(1 for u in values if u > v + 1e-9)
            for v in values]


def main():
    base = evaluate()
    assert base["tot"] == 480
    assert base["peak_i"] == 1 and base["peak"] == 38.0
    assert base["over"] == 7
    assert abs(base["exc"] - 1567.5) < 1e-9
    assert 288.0 < base["work"] < 288.2
    assert base["twa_eff"] > limit(base["twa_met"])

    effs, wbgts = [], []
    for dur, tn, tg, td, solar, met, cav in TASKS:
        w = (0.7 * tn + 0.2 * tg + 0.1 * td if solar
             else 0.7 * tn + 0.3 * tg)
        wbgts.append(w)
        effs.append(w + cav)
    rank_eff = ranks(effs)
    rank_tdb = ranks([t[3] for t in TASKS])
    assert sorted(rank_eff) == list(range(1, NT + 1))
    disp = [rank_tdb[i] - rank_eff[i] for i in range(NT)]
    assert sum(abs(d) for d in disp) == 23
    assert max(abs(d) for d in disp) == 6
    assert rank_tdb[5] == 2 and rank_eff[5] == 8   # forklift
    assert rank_tdb[1] == 5 and rank_eff[1] == 1   # pouring
    floor_n = sum(1 for i in range(NT)
                  if work_frac(effs[i], TASKS[i][5]) <= 0.25)
    assert floor_n == 5

    alone = []
    for j in range(NC):
        m = evaluate(sel=(j,))
        alone.append((m, base["exc"] - m["exc"]))
    assert alone[6][1] == 0.0 and alone[7][1] == 0.0
    rpc = [alone[j][1] / CONTROLS[j][5] for j in range(NC)]
    assert rpc[4] > 60 and rpc[4] > rpc[5] > rpc[0]

    best = {}
    for budget in (20, 40, 60, 80, 120):
        feasible = []
        for r in range(NC + 1):
            for sel in itertools.combinations(range(NC), r):
                cost = sum(CONTROLS[j][5] for j in sel)
                if cost > budget:
                    continue
                m = evaluate(sel=sel)
                feasible.append((base["exc"] - m["exc"],
                                 cost, sel, m))
        feasible.sort(key=lambda x: (-x[0], x[1]))
        win = feasible[0]
        # Unique winner: no other subset ties its
        # reduction at lower or equal cost.
        assert all(not (abs(f[0] - win[0]) <= 1e-9
                        and f[1] <= win[1])
                   for f in feasible[1:])
        best[budget] = win
    assert best[80][2] == (0, 1, 4, 5) and best[80][1] == 73
    assert abs(best[80][0] - 1200.75) < 1e-9
    assert best[80][3]["over"] == 3

    order = sorted(range(NC), key=lambda j: (-rpc[j], j))
    gsel, gcost = [], 0
    for j in order:
        if alone[j][1] > 0 and gcost + CONTROLS[j][5] <= BUDGET:
            gsel.append(j)
            gcost += CONTROLS[j][5]
    gm = evaluate(sel=tuple(gsel))
    gred = base["exc"] - gm["exc"]
    gap = best[80][0] - gred
    assert sorted(gsel) == [0, 2, 4, 5] and gcost == 55
    assert abs(gap - 44.25) < 1e-9 and gap > 40

    climate = [evaluate(d_tnwb=d) for d in (0, 1, 2, 3, 4)]
    assert climate[4]["exc"] > 1.6 * base["exc"]
    met_sweep = [evaluate(met_scale=s)
                 for s in (0.8, 0.9, 1.0, 1.1, 1.2)]
    assert met_sweep[0]["over"] == 6
    assert met_sweep[4]["over"] == 8
    acclim = [evaluate(off=o) for o in (-2.5, -1, 0, 1)]
    clothing = [evaluate(cav_mode=mode) for mode in (-1, 0, 1)]
    loo = [evaluate(skip=i) for i in range(NT)]
    assert loo[1]["peak"] < 34.0

    with open(os.path.join(HERE, "wbgt.m")) as fh:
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

    take_row([NT, NC, BUDGET, base["tot"], base["twa_wbgt"],
              base["twa_eff"], base["twa_met"],
              limit(base["twa_met"]), base["peak"],
              base["peak_i"] + 1, base["exc"], base["work"],
              base["tot"] - base["work"], base["over"]],
             exact_cols=(0, 1, 2, 3, 9, 13))

    for i, (dur, tn, tg, td, solar, met, cav) in enumerate(TASKS):
        f = work_frac(effs[i], met)
        take_row([i + 1, dur, tn, tg, td, solar, met, cav,
                  wbgts[i], effs[i], limit(met),
                  effs[i] - limit(met), f, 60 * (1 - f),
                  rank_eff[i], rank_tdb[i]],
                 exact_cols=(0, 1, 2, 3, 4, 5, 6, 7, 14, 15))

    for j in range(NC):
        take_row([j + 1, *CONTROLS[j][:6]],
                 exact_cols=(0, 2, 3, 4, 5, 6))
    for j in range(NC):
        for i in range(NT):
            take(int(CONTROLS[j][6][i]), exact=True)

    for j in range(NC):
        m, red = alone[j]
        take_row([j + 1, CONTROLS[j][5], m["twa_eff"],
                  m["peak"], m["exc"], red, m["work"],
                  m["work"] - base["work"], rpc[j]],
                 exact_cols=(0, 1))

    for budget in (20, 40, 60, 80, 120):
        red, cost, sel, m = best[budget]
        take_row([budget, cost, red, m["exc"], m["work"],
                  m["peak"], m["over"]],
                 exact_cols=(0, 1, 6))
        for j in range(NC):
            take(1 if j in sel else 0, exact=True)

    for j in range(NC):
        take(1 if j in gsel else 0, exact=True)
    take_row([gcost, gred, gm["exc"], gm["work"], gap,
              100 * gap / best[80][0]], exact_cols=(0,))

    for d, m in zip((0, 1, 2, 3, 4), climate):
        take_row([d, m["twa_eff"], m["peak"], m["exc"],
                  m["work"], m["over"]], exact_cols=(0, 5))
    for s, m in zip((0.8, 0.9, 1.0, 1.1, 1.2), met_sweep):
        take_row([s, m["twa_met"], limit(m["twa_met"]),
                  m["exc"], m["work"], m["over"], m["peak"]],
                 exact_cols=(5,))
    for o, m in zip((-2.5, -1, 0, 1), acclim):
        take_row([o, m["exc"], m["work"], m["over"],
                  m["twa_eff"], m["peak"]], exact_cols=(3,))
    for mode, m in zip((-1, 0, 1), clothing):
        take_row([mode, m["twa_eff"], m["peak"], m["exc"],
                  m["work"], m["over"]], exact_cols=(0, 5))

    for i in range(NT):
        take_row([i + 1, rank_eff[i], rank_tdb[i], disp[i]],
                 exact_cols=(0, 1, 2, 3))
    take_row([sum(abs(d) for d in disp),
              max(abs(d) for d in disp)], exact_cols=(0, 1))

    for i in range(NT):
        m = loo[i]
        take_row([i + 1, m["tot"], m["twa_eff"], m["peak"],
                  m["exc"], m["work"]], exact_cols=(0, 1))

    expected_bools = [
        base["peak_i"] == 1 and base["peak"] > 37.9,
        base["over"] == 7
        and base["twa_eff"] > limit(base["twa_met"]),
        base["exc"] > 1500 and base["work"] < 300
        and floor_n == 5,
        rpc[4] > 60 and rpc[4] > rpc[5] > rpc[0],
        alone[6][1] == 0.0 and alone[7][1] == 0.0,
        gap > 40 and best[80][0] > gred,
        climate[4]["exc"] > 1.6 * base["exc"],
        met_sweep[0]["over"] == 6 and met_sweep[4]["over"] == 8,
        sum(abs(d) for d in disp) == 23
        and max(abs(d) for d in disp) == 6,
        loo[1]["peak"] < 34 and best[80][3]["over"] == 3,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (exact budget "
          f"combinations asserted unique by subset "
          f"enumeration, greedy gap and zero-benefit "
          f"controls asserted from recomputed values, "
          f"effective-WBGT ranks a permutation, "
          f"durations summing to 480); peak effective "
          f"WBGT {base['peak']:.2f} at task "
          f"{base['peak_i'] + 1}, TWA effective "
          f"{base['twa_eff']:.2f} against limit "
          f"{limit(base['twa_met']):.2f}, "
          f"exceedance-minutes {base['exc']:.1f}, "
          f"effective work {base['work']:.2f} of 480 "
          f"minutes, {base['over']} of 12 tasks over "
          f"limit, exact budget-80 reduction "
          f"{best[80][0]:.2f} at cost {best[80][1]} vs "
          f"greedy {gred:.2f} (gap {gap:.2f}), "
          f"dry-bulb rank displacement "
          f"{sum(abs(d) for d in disp)}; integers, "
          f"indices, ranks, flags and booleans exact, "
          f"other values rel. tol. 1e-6).")


if __name__ == "__main__":
    main()
