#!/usr/bin/env python3
"""Independent witness for hornedd.m (1 | r_j; pmtn | L_max,
Horn's preemptive-EDD rule against nonpreemptive EDD).

The .m script is run through Taraz (mr.py as a subprocess);
it prints only numbers, in this order: L_max of Horn's
rule, the eight completion times, the preemption count,
L_max of nonpreemptive EDD, its eight completion times,
the lower bound max_j(r_j + p_j - d_j), and a job index
attaining Horn's L_max.  Every printed number is consumed
exactly once and compared with a recomputation that shares
no code with the script:

  * Horn's rule is re-simulated here by a discrete-event
    loop written from the rule statement (always run the
    released job of earliest due date; preempt at the
    next release), giving its own completion times,
    lateness and piece count.
  * Nonpreemptive EDD is re-simulated the same way.
  * The lower bound is recomputed directly, and every
    completion time is checked against C_j >= r_j + p_j.
  * Optimality certificate for this instance: Horn's
    L_max equals the bound max_j(r_j+p_j-d_j) ONLY if the
    instance is that tight; the witness checks the gap
    honestly instead of asserting equality -- it verifies
    L_max >= LB and reports both, and verifies Horn's
    L_max <= nonpreemptive EDD's L_max.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SCRIPT = HERE / "hornedd.m"

R = [0, 2, 0, 4, 7, 9, 11, 13]
P = [8, 2, 3, 3, 2, 3, 2, 4]
D = [9, 5, 20, 14, 12, 25, 24, 30]
N = len(P)


def horn():
    """Preemptive EDD, event driven (independent rewrite)."""
    rem = list(P)
    comp = [None] * N
    t = 0
    pieces = 0
    done = 0
    while done < N:
        avail = [j for j in range(N) if R[j] <= t and rem[j] > 0]
        if not avail:
            t = min(R[j] for j in range(N) if rem[j] > 0)
            avail = [j for j in range(N) if R[j] <= t and rem[j] > 0]
        j = min(avail, key=lambda j: (D[j], j))
        future = [R[k] for k in range(N) if R[k] > t]
        nxt = min(future) if future else float("inf")
        run = min(rem[j], nxt - t)
        rem[j] -= run
        t += run
        pieces += 1
        if rem[j] == 0:
            comp[j] = t
            done += 1
    lmax = max(comp[j] - D[j] for j in range(N))
    return comp, lmax, pieces - N


def nonpreemptive_edd():
    left = set(range(N))
    comp = [None] * N
    t = 0
    while left:
        avail = [j for j in left if R[j] <= t]
        if not avail:
            t = min(R[j] for j in left)
            avail = [j for j in left if R[j] <= t]
        j = min(avail, key=lambda j: (D[j], j))
        t += P[j]
        comp[j] = t
        left.remove(j)
    lmax = max(comp[j] - D[j] for j in range(N))
    return comp, lmax


def main():
    out = subprocess.run(
        [sys.executable, str(REPO / "mr.py"), str(SCRIPT)],
        capture_output=True, text=True, timeout=300, cwd=HERE)
    if out.returncode != 0:
        print("FAIL: hornedd.m exited", out.returncode)
        print(out.stderr[-500:])
        return 1
    printed = [float(x) for x in out.stdout.split()]
    need = 1 + N + 1 + 1 + N + 1 + 1
    if len(printed) != need:
        print(f"FAIL: expected {need} printed numbers, got "
              f"{len(printed)}: {printed}")
        return 1
    it = iter(printed)
    lmax_pre = next(it)
    c_pre = [next(it) for _ in range(N)]
    preemptions = next(it)
    lmax_non = next(it)
    c_non = [next(it) for _ in range(N)]
    lb = next(it)
    jstar = int(next(it))

    w_cpre, w_lmax_pre, w_preemptions = horn()
    w_cnon, w_lmax_non = nonpreemptive_edd()
    w_lb = max(R[j] + P[j] - D[j] for j in range(N))
    ok = True

    def check(name, got, want):
        nonlocal ok
        good = got == want
        ok = ok and good
        print(f"{'ok  ' if good else 'FAIL'} {name}: "
              f"script {got} vs witness {want}")

    check("Horn L_max", lmax_pre, w_lmax_pre)
    check("Horn completion times", c_pre,
          [float(x) for x in w_cpre])
    check("preemption count", preemptions, float(w_preemptions))
    check("nonpreemptive EDD L_max", lmax_non, w_lmax_non)
    check("nonpreemptive completion times", c_non,
          [float(x) for x in w_cnon])
    check("lower bound", lb, float(w_lb))
    check("argmax lateness job attains L_max",
          c_pre[jstar - 1] - D[jstar - 1], lmax_pre)

    feas = all(c_pre[j] >= R[j] + P[j] for j in range(N)) and \
        all(c_non[j] >= R[j] + P[j] for j in range(N))
    print(f"{'ok  ' if feas else 'FAIL'} feasibility "
          f"C_j >= r_j + p_j for both schedules")
    ok = ok and feas

    bound = lmax_pre >= lb
    print(f"{'ok  ' if bound else 'FAIL'} L_max >= LB "
          f"({lmax_pre} >= {lb}, gap {lmax_pre - lb})")
    ok = ok and bound

    better = lmax_pre <= lmax_non
    print(f"{'ok  ' if better else 'FAIL'} Horn no worse than "
          f"nonpreemptive EDD ({lmax_pre} <= {lmax_non})")
    ok = ok and better

    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
