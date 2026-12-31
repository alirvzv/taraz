<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo.svg" alt="Taraz logo" width="120">
</picture>

# Taraz (تراز)

### MATLAB syntax. Industrial Engineering toolbox built in. Free.

[![PyPI](https://img.shields.io/pypi/v/taraz-ie.svg)](https://pypi.org/project/taraz-ie/)
[![License: MIT](https://img.shields.io/badge/license-MIT-f59e0b.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![Core tests](https://img.shields.io/badge/core%20tests-1%2C868%20passing-22c55e.svg)](#proof-not-promises)
[![NIST StRD](https://img.shields.io/badge/NIST%20StRD-58%2F58-22c55e.svg)](#proof-not-promises)
[![External scripts](https://img.shields.io/badge/external%20scripts-144%2F144-22c55e.svg)](#proof-not-promises)

<a href="README-fa.md"><img src="https://commons.wikimedia.org/wiki/Special:FilePath/State_flag_of_Iran_(1964%E2%80%931980).svg?width=60" alt="Lion and Sun flag" height="18"> نسخهٔ فارسی</a>

</div>

MATLAB gives industrial engineers the right syntax, then sells the toolboxes separately. Octave is free, but the IE toolbox is not in it. Python is free, but matrix code reads nothing like the course script.

Taraz is a free, open-source numerical language with MATLAB-like syntax, matrix-first and 1-based, with the Industrial Engineering and Operations Research toolbox built in: queueing, inventory, scheduling, simulation, quality control and production planning sit next to linear algebra, optimization, statistics, signal processing and control. 7,439 builtins, help text for every one.

```bash
pip install taraz-ie
taraz -e "disp(eoq(10000, 50, 2))"     # 707.107
```

<sub>On PyPI as [`taraz-ie`](https://pypi.org/project/taraz-ie/) 2.0.0a2.
Requires Python 3.10+ with NumPy and SciPy.</sub>

<div align="center">

<img src="assets/taraz-demo.gif" alt="Taraz demo: EOQ, queueing and optimization in one session" width="92%">

<img src="assets/terminal-demo.svg" alt="Taraz terminal session: EOQ, M/M/1 queue and a linear program, with printed output" width="92%">

[![Try in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/alirvzv/taraz/blob/main/examples/taraz_colab.ipynb)

</div>

## Taraz against the alternatives

Wins and losses in the same table. Where Taraz loses, it says so.

| | Taraz | MATLAB | Octave | Python + NumPy |
|---|---|---|---|---|
| Price | Free, MIT | Paid license | Free | Free |
| MATLAB syntax, 1-based matrices | Yes | Yes | Yes | No |
| IE / OR toolbox included | Yes, free | Paid add-ons | No | Assemble it yourself |
| Native binary from your script | Yes, `taraz build` | Paid Compiler add-on | No | Not built in |
| Help per function | All 7,439 builtins | Partial | Partial | Varies |
| Scalar loop speed | 0.52x Octave interpreted, 417x compiled | Not measured here | Baseline | Not measured here |
| Drop-in MATLAB replacement | Not yet, differences documented | Reference | Partial | No |
| Maturity and ecosystem | Young, growing by witnessed steps | Large | Mature | Large |

## Proof, not promises

Every number here is measured, and the evidence is in this repository. One command re-runs the core tests, the NIST StRD validation and a benchmark subset, and prints the table:

```bash
python verify.py
```

| KPI | Result | Evidence |
|---|---:|---|
| Built-in functions | **7,439** | Help text for every one, an example line for most |
| Core test suite | **1,868 passing** | `python3 test_mr.py` |
| NIST StRD reference datasets | **58 / 58** | `validation/` |
| External real-world scripts | **144 / 144 passing** | `samples/external/` |
| Zero to first correct result | **54 seconds** | Fresh venv, docs only, [USER-SIM-fa.md](USER-SIM-fa.md) |
| Cold start, real script | **about 376 ms CPU** | `taraz -e "disp(1+1)"`, median of 9 interleaved runs, 2026-12-30 |
| Hot loop, compiled vs Octave | **417x faster** | 0.004 s vs 1.669 s, table below |

## Speed, measured against GNU Octave 8.4

Same scripts on both engines, median of 5 runs. On matrix work Taraz stands next to Octave. The interpreter loop is the honest weak spot, so Taraz compiles it: `taraz build hot.m -o hot` turns the numeric subset (scalars, 2-D arrays, loops, user functions) into one native binary with no Python at run time. Anything outside the subset fails the build with the construct named, never silently changing behaviour.

<div align="center">
<img src="assets/benchmark.svg" alt="Taraz speed versus GNU Octave 8.4, log scale, wins and losses" width="92%">
</div>

| Workload | Taraz | Octave 8.4 | Python + NumPy |
|---|---:|---:|---:|
| Scalar loop, 1M iterations | 3.189 s, **0.004 s compiled** | 1.669 s | 0.050 s |
| Matrix multiply 500x500 | **0.198 s** | 0.199 s | 0.091 s |
| Linear solve 1000x1000 | 0.446 s | 0.392 s | 0.259 s |
| FFT, 1M points | 0.032 s | **0.029 s** | 0.063 s |
| Sort, 1M values | **0.305 s** | 0.322 s | 0.014 s |


### Small kernels against NumPy, warmed

The calls a course script makes thousands of times. Warmed, same script, median runs; lower ratio is faster, below 1.00x means Taraz wins.

| Kernel | Taraz vs NumPy | Note |
|---|---:|---|
| `mean` ready vector | **0.79-0.83x** | Faster than NumPy |
| `sum` ready vector | **0.97-1.00x** | Level with NumPy, long-double accumulation |
| `fft` n=16 | 1.08-1.12x | Was 3.5x; C run seat, most of the rest is the shadow probe |
| Struct field read, vector | **0.49 us** | Was 26 us before the seat kernels |
| Scalar loop, compiled | **417x faster than Octave** | `taraz build`, native binary |

Full method and numbers: [BENCHMARK-fa.md](BENCHMARK-fa.md).

## Quick start

```matlab
Q = eoq(10000, 50, 2);          % economic order quantity: 707.107
r = mm1(8, 10);                 % M/M/1 queue, rho L Lq W Wq: [0.8 4 3.2 0.5 0.4]
x = linprog([-3;-5], [1 0; 0 2; 3 2], [4; 12; 18]);
disp(x')                        % LP optimum: 2  6

A = [1 2; 3 4];
disp(inv(A))                    % -2  1 / 1.5  -0.5

help eoq                        % help for all 7,439 builtins
```

```bash
taraz                # interactive REPL
taraz demo.m         # run a script
taraz build hot.m    # native binary, no Python at run time
```

## What is inside

| | |
|---|---|
| **Language** | Matrix literals, 1-based indexing, cells, structs, function handles, classes, string arrays, tables. MATLAB semantics, pinned by tests |
| **Numerics** | Linear algebra, sparse matrices, optimization (`linprog`, `fmincon`), ODEs, FFT, statistics, curve fitting, control systems |
| **IE / OR toolbox** | EOQ and inventory, queueing (M/M/1 and beyond), CPM/PERT, scheduling, facility location, SPC, reliability, simulation, forecasting, transportation |
| **Course-ready** | Complete Industrial Engineering workflows in [`samples/ie-course/`](samples/ie-course/), each checked against an independent computation |
| **Honest edges** | Known differences from MATLAB are documented and test-pinned in [COMPAT-fa.md](COMPAT-fa.md). Broad and heavily tested, not yet a drop-in replacement |


### Toolbox coverage

| Family | Inside |
|---|---|
| Industrial Engineering | EOQ, inventory, queueing, CPM/PERT, scheduling, facility location, SPC, reliability, simulation, forecasting, transportation |
| Statistics | Distributions, fitdist/fitlm, hypothesis tests, ANOVA, regression, bootstrap, control charts |
| Optimization | linprog, fmincon, intlinprog, genetic algorithm, simulated annealing |
| Signal & control | FFT, filters, transfer functions, step response, PID |
| Language | Classes, tables, string arrays, datetime, function handles, file I/O |

Documentation: [DOCS-fa.md](DOCS-fa.md) (Persian docs, runnable IE examples), [OR-EXAMPLES-fa.md](OR-EXAMPLES-fa.md) (solved OR examples), [MIGRATION-fa.md](MIGRATION-fa.md), [COMPAT-fa.md](COMPAT-fa.md), [BENCHMARK-fa.md](BENCHMARK-fa.md), [README-fa.md](README-fa.md).

## Roadmap

Goal, stated plainly: the most complete free numerical language for industrial engineering. Done so far, and the measured gaps still open:

- [x] Language and IE toolbox, 7,439 builtins, NIST-validated
- [x] Native AOT compiler for the numeric subset (`taraz build`)
- [x] Benchmarked head to head against GNU Octave, losses included
- [x] PyPI release `taraz-ie` 2.0.0a2, published via Trusted Publishing
- [ ] Close the measured gaps: small FFT about 1.1x NumPy, scalar interpreter loop (compiled path already 417x Octave), real-script pass rate on a clean HEAD
- [ ] Wider AOT coverage, so more of a real script compiles instead of interpreting
- [ ] Rust engine: language and 1,868-test core stay, interpreter core moves to compiled Rust, closing the scalar-loop gap instead of working around it
- [ ] Standalone distribution: single-binary releases for Windows, macOS and Linux, installed like an app, not a Python package
- [ ] First external users and their scripts in the test suite; every real script that fails becomes a permanent test

## Repository map

| Path | What it is |
|---|---|
| `mr.py` | The interpreter core, start here |
| `aot.py` | The native-code compiler behind `taraz build` |
| `ext/<family>/ext_*.py` | Extension modules, one per function family, auto-loaded |
| `tests/<family>/test_*.py` | Guard tests; `python3 test_mr.py` runs the 1,868-test core |
| [`samples/ie-course/`](samples/ie-course/) | IE course workflows, each with an independent witness |
| [`samples/external/`](samples/external/) | External scripts Taraz is tested against |
| [`validation/`](validation/) | NIST StRD reference validation |
| [`assets/`](assets/) | Logo and README artwork |

## Contributing

Small, witnessed steps. Pick a [`good first issue`](https://github.com/alirvzv/taraz/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22), make the change, run `python3 test_mr.py`, open a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) walks the whole path. A course workflow you solved, turned into a sample with an independent check, is a perfect first PR.

## License

MIT, copyright Alireza Bozorgi. See [LICENSE](LICENSE). Free for students, forever: that is the point.
