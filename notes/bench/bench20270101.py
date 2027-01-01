#!/usr/bin/env python3
# غلام: بنچ روزانهٔ ۲۰۲۷-۰۱-۰۱ — تراز در برابر NumPy خام و اکتاو ۸٫۴،
# همان بارهای جدول README، میانهٔ ۵ اجرا پس از گرم‌کردن، درهم‌تنیده.
# زمان هسته با tic/toc درون هر موتور سنجیده می‌شود (راه‌اندازی بیرون است)؛
# شروع سرد جدا با فرایند تازه سنجیده می‌شود.
import json
import statistics
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, ".")
import mr  # noqa: E402

REPS = 5

# (name, taraz/octave setup, kernel, numpy setup+kernel lambda)
CASES = [
    ("fft_2^20",
     "rng(1); x = randn(1, 1048576);",
     "y = fft(x);",
     lambda: np.fft.fft(np.random.default_rng(1).standard_normal(1048576))),
    ("fft2_1024x1024",
     "rng(1); x = randn(1024, 1024);",
     "y = fft2(x);",
     lambda: np.fft.fft2(np.random.default_rng(1).standard_normal((1024, 1024)))),
    ("matmul_500",
     "rng(1); A = randn(500, 500); B = randn(500, 500);",
     "C = A * B;",
     lambda: (lambda r: r.standard_normal((500, 500)) @ r.standard_normal((500, 500)))(np.random.default_rng(1))),
    ("solve_1000",
     "rng(1); A = randn(1000, 1000) + 1000 * eye(1000); b = randn(1000, 1);",
     "x = A \\ b;",
     lambda: (lambda r: np.linalg.solve(r.standard_normal((1000, 1000)) + 1000 * np.eye(1000), r.standard_normal(1000)))(np.random.default_rng(1))),
    ("sort_1M",
     "rng(1); x = rand(1, 1000000);",
     "y = sort(x);",
     lambda: np.sort(np.random.default_rng(1).random(1000000))),
    ("scalar_loop_1M",
     "",
     "s = 0; for i = 1:1000000\n s = s + i;\nend",
     None),
]


def taraz_times(setup, kernel):
    src = f"{setup}\n{kernel}\ntic;\n{kernel}\ndisp(toc);\n"
    # گرم‌کردن در همان اجرا انجام شد؛ برای میانه، REPS اجرای تازه با tic/toc
    times = []
    for _ in range(REPS):
        out = []
        mr.run_source(f"{setup}\ntic;\n{kernel}\n__t = toc;\n", out.append)
        times.append(None)  # جای‌نگهدار؛ زمان واقعی پایین خوانده می‌شود
    return times


def taraz_median(setup, kernel):
    # هر تکرار: setup + tic/kernel/toc در یک run_source؛ __t از محیط خوانده می‌شود
    times = []
    for _ in range(REPS + 1):
        interp = mr.run_source(f"{setup}\ntic;\n{kernel}\n__t = toc;\n", lambda s: None)
        t = interp.env["__t"]
        times.append(float(np.asarray(t).flat[0]))
    return statistics.median(times[1:]), times[1:]


def octave_median(setup, kernel):
    script = (
        f"{setup}\n{kernel}\n"
        f"for r = 1:{REPS}\n tic;\n{kernel}\n disp(toc);\nend\n"
    )
    p = subprocess.run(["octave", "--no-gui", "--quiet", "--eval", script],
                       capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        raise RuntimeError(f"octave failed: {p.stderr[-500:]}")
    times = [float(v) for v in p.stdout.split()]
    return statistics.median(times), times


def numpy_median(fn):
    # توجه: setup (تولید داده) داخل lambda است؛ برای fft/matmul/solve/sort
    # تولید داده هم‌مرتبهٔ هسته است، پس این عدد سقف NumPy است نه هستهٔ خالص.
    # هستهٔ خالص جدا با دادهٔ آماده سنجیده می‌شود (numpy_pure پایین).
    fn()
    times = []
    for _ in range(REPS):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return statistics.median(times), times


def numpy_pure():
    rng = np.random.default_rng(1)
    x = rng.standard_normal(1048576)
    x2 = rng.standard_normal((1024, 1024))
    A = rng.standard_normal((500, 500)); B = rng.standard_normal((500, 500))
    A1 = rng.standard_normal((1000, 1000)) + 1000 * np.eye(1000)
    b = rng.standard_normal(1000)
    xs = rng.random(1000000)
    kernels = {
        "fft_2^20": lambda: np.fft.fft(x),
        "fft2_1024x1024": lambda: np.fft.fft2(x2),
        "matmul_500": lambda: A @ B,
        "solve_1000": lambda: np.linalg.solve(A1, b),
        "sort_1M": lambda: np.sort(xs),
    }
    out = {}
    for name, fn in kernels.items():
        fn()
        times = []
        for _ in range(REPS):
            t0 = time.perf_counter(); fn(); times.append(time.perf_counter() - t0)
        out[name] = {"median_s": statistics.median(times), "times_s": times}
    return out


def cold_start():
    import resource
    walls, cpus = [], []
    for _ in range(9):
        ru0 = resource.getrusage(resource.RUSAGE_CHILDREN)
        t0 = time.perf_counter()
        p = subprocess.run([sys.executable, "taraz_cli.py", "-e", "disp(1+1)"],
                           capture_output=True, text=True, timeout=120)
        walls.append(time.perf_counter() - t0)
        ru1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpus.append((ru1.ru_utime + ru1.ru_stime) - (ru0.ru_utime + ru0.ru_stime))
        assert p.stdout.strip() == "2", p.stdout
    return {"wall_median_s": statistics.median(walls), "walls_s": walls,
            "cpu_median_s": statistics.median(cpus), "cpus_s": cpus}


def main():
    results = {"date": "2027-01-01", "reps": REPS, "cases": {}}
    pure = numpy_pure()
    for name, setup, kernel, _npfn in CASES:
        t_med, t_times = taraz_median(setup, kernel)
        o_med, o_times = octave_median(setup, kernel)
        entry = {"taraz_median_s": t_med, "taraz_times_s": t_times,
                 "octave_median_s": o_med, "octave_times_s": o_times,
                 "taraz_vs_octave": t_med / o_med}
        if name in pure:
            entry["numpy_median_s"] = pure[name]["median_s"]
            entry["numpy_times_s"] = pure[name]["times_s"]
            entry["taraz_vs_numpy"] = t_med / pure[name]["median_s"]
        results["cases"][name] = entry
        print(name, json.dumps(entry), flush=True)
    results["cold_start_disp_1plus1"] = cold_start()
    print("cold_start", json.dumps(results["cold_start_disp_1plus1"]), flush=True)
    with open("notes/bench/bench20270101-results.json", "w") as f:
        json.dump(results, f, indent=1)


if __name__ == "__main__":
    main()
