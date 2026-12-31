#!/usr/bin/env python3
"""Run the external-sample suite against Taraz.

144 samples in external/<domain>/, each with expected.json
(source + independently computed expected values). Default
engine is this repo's mr.py; set TARAZ to an installed binary
to measure that instead. Exit 0 only when every sample passes.
Step 110 reversed deviation D01 (column-wise mean), closing
the last known failure, doe/13_mean_matrix_column_means.
Step 112 added control/14_lsim_x0_method (documented
lsim(sys,u,t,x0,method) and state trajectory).
Step 113 added meta/07_local_function_hoisting (local
functions visible throughout the file, shadowing builtins).
Step 116 added numeric/16_minres_symmlq_indefinite (documented
symmetric indefinite example, symmlq iteration 39).
Step 117 added numeric/17_bicg_cgs_qmr_tfqmr (the four remaining
documented iterative solvers on a nonsymmetric system).
Step 118 added numeric/18_sparse_ordering_dmperm (documented
sparse ordering/structure family; arrow fill 820 -> 79).
Step 119 added numeric/19_ldl_condest_ordqz (documented
ldl/condest/normest/cdf2rdf/ordqz/spaugment family).
Step 120 added doe/15_doptimal_design (documented D-optimal
design family x2fx/candgen/cordexch/rowexch/candexch/dcovary).
Step 1323 added numeric/20_set_operations_indices (documented
unique/ismember/intersect/union/setdiff/setxor index contracts).
Step 1329 added ie/bin_grade_code_arithmetic (documented char
code-point arithmetic/comparison; string + still concatenates).
Step 1335 added ie/production_report_dynamic_format (documented
sprintf asterisk width/precision %*d/%.*f/%*.*f, pairs/triplets
when recycling; %.f is zero decimals).
"""
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TARAZ = os.environ.get("TARAZ")


def run_sample(path):
    if TARAZ:
        cmd = [TARAZ, path]
    else:
        cmd = [sys.executable, os.path.join(REPO, "mr.py"), path]
    return subprocess.run(cmd, capture_output=True, text=True,
                          timeout=600)


def main():
    domains = sys.argv[1:]
    total = passed = 0
    for exp_path in sorted(glob.glob(
            os.path.join(HERE, "external", "*", "expected.json"))):
        domain = os.path.basename(os.path.dirname(exp_path))
        if domains and domain not in domains:
            continue
        entries = json.load(open(exp_path))
        if isinstance(entries, dict):
            entries = entries.get("samples", [])
        for e in entries:
            total += 1
            f = os.path.join(os.path.dirname(exp_path), e["file"])
            try:
                r = run_sample(f)
                if r.returncode != 0:
                    print(f"ERROR {domain}/{e['file']} "
                          f"{r.stderr.strip()[-200:]}")
                    continue
                got = [float(v) for v in r.stdout.split()]
            except Exception as ex:
                print(f"ERROR {domain}/{e['file']} {ex}")
                continue
            exp = e["expected"]
            tol = e.get("tol", 1e-6)
            ok = len(got) == len(exp) and all(
                abs(g - v) <= tol * max(1, abs(v))
                for g, v in zip(got, exp))
            passed += ok
            print(f"{'PASS' if ok else 'FAIL'} "
                  f"{domain}/{e['file']}"
                  + ("" if ok else f" got={got} expected={exp}"))
    print(f"PASS {passed}/{total}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
