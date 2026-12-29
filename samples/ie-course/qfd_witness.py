#!/usr/bin/env python3
"""Independent witness for qfd.m (Quality Function
Deployment, House of Quality: WHAT weights from
importance, improvement ratio and sales point, HOW
priorities through the 9-3-1-0 relationship matrix,
roof synergy/conflict scores, competitive
benchmarking, naive importance-only weighting,
engineering-budget allocation policies against a
greedy marginal optimum, budget sweep, leave-one-out
fragility).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script.  Beyond recomputation, the greedy
allocation is cross-checked by local exchange
optimality (no 0.5-unit transfer between any two
HOWs improves benefit), ranks are checked to be a
permutation, relative weights to sum to 100, the
roof to be symmetric with zero diagonal, and the
headline claims (equal/proportional/naive/all-in
losses, rank displacement 20, leave-one-out
dethroning) asserted from the recomputed values.

Integers, indices, ranks and booleans are compared
exactly, other values to 1e-6 relative (the script
prints %.10g); greedy allocations, multiples of 0.5,
to 1e-9.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

IMP = [5, 4, 3, 5, 3, 4, 3, 4, 3, 2]
CUR = [3, 3, 2, 4, 2, 3, 4, 3, 3, 2]
PLAN = [5, 4, 4, 5, 4, 4, 4, 4, 4, 4]
SP = [1.5, 1.2, 1.2, 1.5, 1.0, 1.2, 1.0, 1.5, 1.0, 1.0]
COMP = [[4, 3, 5], [4, 3, 3], [3, 4, 3], [4, 5, 4],
        [3, 2, 4], [4, 4, 3], [3, 4, 3], [4, 3, 5],
        [4, 3, 4], [4, 3, 3]]
R = [[9, 3, 1, 1, 1, 0, 0, 0, 3, 1, 1, 0],
     [3, 1, 9, 0, 1, 0, 1, 3, 1, 3, 0, 1],
     [1, 1, 1, 9, 0, 0, 0, 0, 3, 0, 1, 0],
     [3, 3, 1, 0, 9, 1, 1, 1, 3, 1, 0, 3],
     [0, 3, 0, 0, 1, 9, 1, 0, 1, 0, 0, 9],
     [1, 0, 1, 0, 1, 1, 9, 1, 3, 1, 0, 1],
     [1, 0, 3, 0, 0, 1, 1, 9, 1, 3, 0, 3],
     [3, 1, 3, 3, 1, 1, 1, 0, 9, 1, 1, 0],
     [3, 1, 9, 1, 1, 0, 0, 3, 1, 9, 0, 0],
     [1, 0, 1, 1, 0, 0, 0, 0, 1, 0, 9, 0]]
HOW_CUR = [54, 78, 1.6, 45, 180, 78, 1.5, 132, 62,
           178, 1, 12.5]
HOW_TGT = [72, 86, 1.35, 90, 220, 72, 2.5, 124, 55,
           160, 4, 8.0]
HOW_DIR = [1, 1, -1, 1, 1, -1, 1, -1, -1, -1, 1, -1]
HOW_DIF = [3, 4, 4, 2, 3, 4, 3, 2, 5, 3, 1, 4]
HOW_COST = [18, 22, 20, 8, 16, 20, 12, 6, 26, 14, 4, 18]
ROOF_PAIRS = [(0, 2, -1), (0, 9, -1), (0, 8, -1),
              (1, 4, 1), (1, 5, 1), (1, 11, 1),
              (1, 8, -1), (2, 4, -1), (2, 9, 1),
              (2, 7, 1), (3, 0, 1), (3, 8, -1),
              (4, 5, -1), (4, 11, -1), (5, 11, 1),
              (5, 6, 1), (6, 2, -1), (6, 8, -1),
              (7, 11, 1), (8, 10, -1)]
NW, NH, BUDGET = 10, 12, 100.0


def ranks(v):
    # Competition rank with the same 1e-9 tie
    # tolerance as the script: battery capacity and
    # vibration tie exactly when runtime is removed.
    return [1 + sum(1 for u in v if u > x + 1e-9)
            for x in v]


def benefit(x, a, c):
    return sum(a[j] * (1.0 - math.exp(-x[j] / c[j]))
               for j in range(NH))


def greedy(budget, a, c, step=0.5):
    x = [0.0] * NH
    for _ in range(int(round(budget / step))):
        gains = [a[j] * (math.exp(-x[j] / c[j])
                         - math.exp(-(x[j] + step) / c[j]))
                 for j in range(NH)]
        x[max(range(NH), key=lambda j: gains[j])] += step
    return x


def main():
    roof = [[0] * NH for _ in range(NH)]
    for i, j, v in ROOF_PAIRS:
        roof[i][j] = v
        roof[j][i] = v
    assert all(roof[j][j] == 0 for j in range(NH))
    assert all(roof[i][j] == roof[j][i]
               for i in range(NH) for j in range(NH))

    raw = [IMP[i] * (PLAN[i] / CUR[i]) * SP[i]
           for i in range(NW)]
    tot_raw = sum(raw)
    relw = [100.0 * r / tot_raw for r in raw]
    assert abs(sum(relw) - 100.0) < 1e-9
    absimp = [sum(raw[i] * R[i][j] for i in range(NW))
              for j in range(NH)]
    tot_abs = sum(absimp)
    relh = [100.0 * v / tot_abs for v in absimp]
    assert abs(sum(relh) - 100.0) < 1e-9
    rank_h = ranks(relh)
    assert sorted(rank_h) == list(range(1, NH + 1))
    order = sorted(range(NH), key=lambda j: -relh[j])
    top_j, second_j = order[0], order[1]
    assert (top_j, second_j) == (0, 8)      # battery, cost
    assert relh[0] > 14.9 and relh[8] > 13.9

    wtd_cur = sum(relw[i] * CUR[i] for i in range(NW)) / 100
    wtd_plan = sum(relw[i] * PLAN[i]
                   for i in range(NW)) / 100
    wtd_best = sum(relw[i] * max(COMP[i])
                   for i in range(NW)) / 100
    wtd_comp = [sum(relw[i] * COMP[i][k]
                    for i in range(NW)) / 100
                for k in range(3)]
    assert wtd_cur < min(wtd_comp)          # behind all
    assert max(wtd_comp) < wtd_plan < wtd_best

    a_b, c_b = [], []
    for j in range(NH):
        gapf = min(abs(HOW_TGT[j] - HOW_CUR[j])
                   / abs(HOW_CUR[j]), 1.0)
        a_b.append(relh[j] / 100.0 * (0.5 + gapf))
        c_b.append(HOW_COST[j] * (0.6 + 0.2 * HOW_DIF[j]))

    # Naive importance-only weighting.
    abs_naive = [sum(IMP[i] * R[i][j] for i in range(NW))
                 for j in range(NH)]
    rel_naive = [100.0 * v / sum(abs_naive)
                 for v in abs_naive]
    rank_naive = ranks(rel_naive)
    disp = [rank_naive[j] - rank_h[j] for j in range(NH)]
    assert sum(abs(d) for d in disp) == 20
    assert max(abs(d) for d in disp) == 5
    assert rank_h[3] == 5 and rank_naive[3] == 10  # charger

    # Allocation policies.
    x_greedy = greedy(BUDGET, a_b, c_b)
    ben_greedy = benefit(x_greedy, a_b, c_b)
    # Local exchange optimality, independently: no
    # 0.5-unit transfer improves the greedy split.
    for src in range(NH):
        if x_greedy[src] < 0.5:
            continue
        for dst in range(NH):
            if dst == src:
                continue
            x2 = list(x_greedy)
            x2[src] -= 0.5
            x2[dst] += 0.5
            assert benefit(x2, a_b, c_b) \
                <= ben_greedy + 1e-12, (src, dst)
    assert sum(x_greedy) == BUDGET
    assert x_greedy[1] == 0.0 and x_greedy[5] == 0.0
    policies = [
        [BUDGET / NH] * NH,
        [BUDGET * relh[j] / 100.0 for j in range(NH)],
        [BUDGET * rel_naive[j] / 100.0 for j in range(NH)],
        [BUDGET if j == top_j else 0.0 for j in range(NH)],
        x_greedy,
    ]
    bens = [benefit(x, a_b, c_b) for x in policies]
    losses = [100.0 * (1.0 - b / ben_greedy) for b in bens]
    assert bens[4] > bens[1] > bens[0] > bens[2] > bens[3]
    assert 11.0 < losses[0] < 11.2          # equal
    assert 10.0 < losses[1] < 10.2          # proportional
    assert 12.3 < losses[2] < 12.6          # naive
    assert losses[3] > 67.0                 # all-in top

    # Leave-one-out fragility.
    loo = []
    for i in range(NW):
        abs_l = [sum(raw[k] * R[k][j] for k in range(NW)
                     if k != i) for j in range(NH)]
        rel_l = [100.0 * v / sum(abs_l) for v in abs_l]
        t_l = max(range(NH), key=lambda j: rel_l[j])
        loo.append((t_l, rel_l))
    assert loo[0][0] == 8                   # cost crowned
    assert ranks(loo[0][1])[0] == 4         # battery 1->4
    assert abs(loo[0][1][0] - loo[0][1][11]) < 1e-9  # tie
    assert all(loo[i][0] == 0 for i in range(1, NW))

    with open(os.path.join(HERE, "qfd.m")) as fh:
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

    def take_row(row, exact_cols=(), rel=1e-6):
        for k, v in enumerate(row):
            take(v, exact=(k in exact_cols), rel=rel)

    take_row([NW, NH, BUDGET, tot_raw, tot_abs, wtd_cur,
              wtd_plan, wtd_best, top_j + 1, relh[top_j],
              second_j + 1, relh[second_j]],
             exact_cols=(0, 1, 2, 8, 10))

    for i in range(NW):
        take_row([i + 1, IMP[i], CUR[i], PLAN[i], SP[i],
                  PLAN[i] / CUR[i], raw[i], relw[i],
                  relw[i] * (max(COMP[i]) - CUR[i])],
                 exact_cols=(0, 1, 2, 3))

    for i in range(NW):
        for j in range(NH):
            take(R[i][j], exact=True)

    for j in range(NH):
        take_row([j + 1, absimp[j], relh[j], rank_h[j],
                  HOW_CUR[j], HOW_TGT[j], HOW_DIR[j],
                  HOW_DIF[j], HOW_COST[j], a_b[j], c_b[j]],
                 exact_cols=(0, 3, 6, 7, 8))

    roof_net = []
    for j in range(NH):
        n_syn = sum(1 for k in range(NH) if roof[j][k] > 0)
        n_conf = sum(1 for k in range(NH) if roof[j][k] < 0)
        pos = sum(relh[k] / 100.0 for k in range(NH)
                  if roof[j][k] > 0)
        neg = -sum(relh[k] / 100.0 for k in range(NH)
                   if roof[j][k] < 0)
        roof_net.append(pos + neg)
        take_row([j + 1, n_syn, n_conf, pos, neg, pos + neg],
                 exact_cols=(0, 1, 2))
    assert roof_net[8] == min(roof_net) and roof_net[8] < -0.4
    assert roof[0][8] < 0 and roof[0][2] < 0

    for i in range(NW):
        take_row([i + 1, CUR[i], COMP[i][0], COMP[i][1],
                  COMP[i][2], max(COMP[i]),
                  max(COMP[i]) - CUR[i]],
                 exact_cols=tuple(range(7)))
    take_row(wtd_comp)

    for j in range(NH):
        take_row([j + 1, rel_naive[j], rank_naive[j],
                  disp[j]], exact_cols=(0, 2, 3))
    take_row([sum(abs(d) for d in disp),
              max(abs(d) for d in disp)],
             exact_cols=(0, 1))

    for p in range(5):
        rel_alloc = 1e-9 if p == 4 else 1e-6
        take_row(policies[p], rel=rel_alloc)
        take_row([bens[p], losses[p]])

    sweep_loss25 = None
    for budget in (25, 50, 100, 150, 200):
        xg = greedy(float(budget), a_b, c_b)
        bg = benefit(xg, a_b, c_b)
        be = benefit([budget / NH] * NH, a_b, c_b)
        loss = 100.0 * (1.0 - be / bg)
        if budget == 25:
            sweep_loss25 = loss
        take_row([budget, bg, be, loss,
                  sum(1 for v in xg if v > 0)],
                 exact_cols=(0, 4))
    assert sweep_loss25 > 30.0

    for i in range(NW):
        t_l, rel_l = loo[i]
        take_row([i + 1, t_l + 1, rel_l[t_l],
                  ranks(rel_l)[0], rel_l[0], rel_l[8]],
                 exact_cols=(0, 1, 3))

    expected_bools = [
        top_j == 0 and second_j == 8,
        sum(1 for k in range(NH) if roof[8][k] < 0) == 5
        and roof_net[8] < -0.4,
        roof[0][8] < 0 and roof[0][2] < 0,
        bens[4] > bens[1] and bens[1] > bens[0],
        bens[0] > bens[2] and bens[2] > bens[3],
        losses[3] > 60.0,
        sweep_loss25 > 30.0,
        sum(abs(d) for d in disp) == 20
        and max(abs(d) for d in disp) == 5,
        loo[0][0] == 8 and ranks(loo[0][1])[0] == 4
        and all(loo[i][0] == 0 for i in range(1, NW)),
        wtd_plan > wtd_comp[2] and wtd_plan < wtd_best
        and wtd_cur < wtd_comp[1],
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (greedy split "
          f"cross-checked by local exchange optimality, "
          f"ranks a permutation, weights summing to "
          f"100, roof symmetric); top HOW battery "
          f"capacity {relh[0]:.2f}% vs unit cost "
          f"{relh[8]:.2f}% and mass {relh[2]:.2f}%, "
          f"budget-100 benefit greedy {bens[4]:.5f} vs "
          f"equal {bens[0]:.5f} (-{losses[0]:.2f}%), "
          f"priority-proportional {bens[1]:.5f} "
          f"(-{losses[1]:.2f}%), naive-proportional "
          f"{bens[2]:.5f} (-{losses[2]:.2f}%), all-in "
          f"top {bens[3]:.5f} (-{losses[3]:.2f}%), "
          f"equal-split loss at budget 25 "
          f"{sweep_loss25:.2f}%, naive rank displacement "
          f"{sum(abs(d) for d in disp)}; integers, "
          f"indices, ranks and booleans exact, other "
          f"values rel. tol. 1e-6).")


if __name__ == "__main__":
    main()
