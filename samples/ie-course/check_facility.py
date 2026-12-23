#!/usr/bin/env python3
"""Independent checker for facility.m (facility-location workflow).

Recomputes every printed number from the raw input data with plain
Python arithmetic (itertools brute force for the 2-median), runs the
.m script through Taraz (mr.run_source), and asserts agreement.

Tolerance: 1e-6 relative for continuous values (the script prints
%.10g; the Weiszfeld iteration stops at step < 1e-12 in both
implementations). Site indices and assigned loads must match exactly.
"""
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

# Raw inputs, copied from facility.m (data only; all computation below
# is independent of the .m code).
CUST = [(2, 3, 120), (5, 8, 80), (9, 4, 90),
        (12, 10, 60), (7, 2, 100), (14, 6, 90)]   # x, y, annual demand
CAND = [(3, 4), (6, 6), (10, 5), (12, 8), (8, 3)]  # candidate sites

LABELS = [
    "total demand",
    "centre-of-gravity x",
    "centre-of-gravity y",
    "load-distance at centroid",
    "geometric-median x (Weiszfeld)",
    "geometric-median y (Weiszfeld)",
    "load-distance at median",
    "median saving vs centroid (%)",
    "best single site index (1-median)",
    "best single site load-distance",
    "best pair, first site index (2-median)",
    "best pair, second site index (2-median)",
    "best pair load-distance",
    "demand assigned to first site",
    "demand assigned to second site",
    "pair saving vs best single (%)",
]
EXACT = {8, 10, 11, 13, 14}  # 0-based rows that must match exactly


def load_distance(px, py):
    return sum(w * math.hypot(x - px, y - py) for x, y, w in CUST)


def independent():
    total = sum(w for _, _, w in CUST)
    cx = sum(x * w for x, _, w in CUST) / total
    cy = sum(y * w for _, y, w in CUST) / total
    cost_centroid = load_distance(cx, cy)

    # Weiszfeld iteration to the geometric median.
    mx, my = cx, cy
    for _ in range(10000):
        numx = numy = den = 0.0
        for x, y, w in CUST:
            d = math.hypot(x - mx, y - my)
            numx += w * x / d
            numy += w * y / d
            den += w / d
        nx, ny = numx / den, numy / den
        step = math.hypot(nx - mx, ny - my)
        mx, my = nx, ny
        if step < 1e-12:
            break
    cost_median = load_distance(mx, my)
    saving_median = 100.0 * (cost_centroid - cost_median) / cost_centroid

    # 1-median over candidate sites.
    site_costs = [load_distance(px, py) for px, py in CAND]
    best1 = min(range(len(CAND)), key=lambda j: site_costs[j])

    # 2-median: exhaustive over all candidate pairs; nearer facility
    # serves each customer, ties to the first-listed site.
    best = None
    for a, b in itertools.combinations(range(len(CAND)), 2):
        cost = load_a = load_b = 0.0
        for x, y, w in CUST:
            da = math.hypot(x - CAND[a][0], y - CAND[a][1])
            db = math.hypot(x - CAND[b][0], y - CAND[b][1])
            if da <= db:
                cost += w * da
                load_a += w
            else:
                cost += w * db
                load_b += w
        if best is None or cost < best[0]:
            best = (cost, a, b, load_a, load_b)
    cost2, a, b, load_a, load_b = best
    saving_pair = 100.0 * (site_costs[best1] - cost2) / site_costs[best1]

    return [total, cx, cy, cost_centroid, mx, my, cost_median,
            saving_median, best1 + 1, site_costs[best1], a + 1, b + 1,
            cost2, load_a, load_b, saving_pair]


def main():
    expected = independent()
    with open(os.path.join(HERE, "facility.m"), encoding="utf-8") as fh:
        printed = [float(v) for v in run_source(fh.read()).output]
    assert len(printed) == len(expected), (len(printed), len(expected))

    print(f"{'#':>2}  {'quantity':<42} {'Taraz (.m)':>16} {'independent':>16}")
    for i, (label, got, want) in enumerate(zip(LABELS, printed, expected)):
        print(f"{i+1:>2}  {label:<42} {got:>16.10g} {want:>16.10g}")
        if i in EXACT:
            assert got == want, f"row {i+1} {label}: {got} != {want}"
        else:
            assert math.isclose(got, want, rel_tol=1e-6, abs_tol=1e-9), \
                f"row {i+1} {label}: {got} vs {want}"
    print(f"PASS: {len(expected)}/{len(expected)} printed values match the "
          "independent recomputation (rel. tol. 1e-6, indices/loads exact).")


if __name__ == "__main__":
    main()
