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
[![Core tests](https://img.shields.io/badge/core%20tests-1%2C869%20passing-22c55e.svg)](#proof-not-promises)
[![NIST StRD](https://img.shields.io/badge/NIST%20StRD-58%2F58-22c55e.svg)](#proof-not-promises)
[![External scripts](https://img.shields.io/badge/external%20scripts-144%2F144-22c55e.svg)](#proof-not-promises)

<a href="README-fa.md"><img src="https://commons.wikimedia.org/wiki/Special:FilePath/State_flag_of_Iran_(1964%E2%80%931980).svg?width=60" alt="Lion and Sun flag" height="18"> نسخهٔ فارسی</a>

</div>

MATLAB gives industrial engineers the right syntax, then sells the toolboxes separately. Octave is free, but the IE toolbox is not in it. Python is free, but matrix code reads nothing like the course script.

Taraz is a free, open-source numerical language with MATLAB-like syntax, matrix-first and 1-based, with the Industrial Engineering and Operations Research toolbox built in: queueing, inventory, scheduling, simulation, quality control and production planning sit next to linear algebra, optimization, statistics, signal processing and control. 7,530 builtins, help text for every one.

```bash
pip install taraz-ie
taraz -e "disp(eoq(10000, 50, 2))"     # 707.107
```

<sub>On PyPI as [`taraz-ie`](https://pypi.org/project/taraz-ie/).
Requires Python 3.10+ with NumPy and SciPy.</sub>

Working in this repo with an AI agent? Start with [AGENTS.md](AGENTS.md)
(branch rule, verification commands, structure rules) and
[llms.txt](llms.txt) (measured numbers and limits).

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
| Help per function | All 7,530 builtins | Partial | Partial | Varies |
| Scalar loop speed | 19x Octave on a general 1M loop, 417x compiled | Not measured here | Baseline | Not measured here |
| Drop-in MATLAB replacement | Not yet, differences documented | Reference | Partial | No |
| Maturity and ecosystem | Young, growing by witnessed steps | Large | Mature | Large |

## Proof, not promises

Every number here is measured, and the evidence is in this repository. One command re-runs the core tests, the NIST StRD validation and a benchmark subset, and prints the table:

```bash
python verify.py
```

| KPI | Result | Evidence |
|---|---:|---|
| Built-in functions | **7,530** | Help text for every one, an example line for most |
| Core test suite | **1,869 passing** | `python3 test_mr.py` |
| NIST StRD reference datasets | **58 / 58** | `validation/` |
| External real-world scripts | **144 / 144 passing** | `samples/external/` |
| Unmodified MATLAB course scripts (fixed corpus) | **41 / 48 passing** | `notes/corpus48/`; the 7 non-passes are verified non-gaps (2 upstream author typos, 1 interactive `input()` script, 1 hardcoded Windows path, 3 assuming their data directory is on the path); pass = exit code 0, numeric correctness unchecked |
| Zero to first correct result | **61 seconds** | Fresh venv, PyPI install, docs only, 2027-01-01, [notes/usersim/usersim-2027-01-01-fa.md](notes/usersim/usersim-2027-01-01-fa.md) |
| Cold start, real script | **about 463 ms CPU** | `taraz -e "disp(1+1)"`, median of 9 runs, 2027-01-01 |
| Hot loop, compiled vs Octave | **417x faster** | 0.004 s vs 1.669 s, [BENCHMARK-fa.md](BENCHMARK-fa.md) |

## Speed, measured against GNU Octave 8.4

Same scripts on both engines, median of 5 warmed runs, kernel time, measured 2027-01-01 (FFT: median of 15, Octave FFTW at steady state). Taraz wins the loop, sort and matrix rows and loses FFT to FFTW, stated plainly. For a hot numeric subset Taraz also compiles it: `taraz build hot.m -o hot` turns the numeric subset (scalars, 2-D arrays, loops, user functions) into one native binary with no Python at run time. Anything outside the subset fails the build with the construct named, never silently changing behaviour.

<div align="center">
<img src="assets/benchmark.svg" alt="Taraz speed versus GNU Octave 8.4, log scale, wins and losses" width="92%">
</div>

| Workload | Taraz | Octave 8.4 | Python + NumPy |
|---|---:|---:|---:|
| General scalar loop, 1M iterations (`s=s+mod(i,7)`) | **0.169 s** | 3.254 s | — |
| Matrix multiply 500x500 | **0.016 s** | 0.085 s | 0.085 s |
| Linear solve 1000x1000 | **0.225 s** | 0.240 s | 0.259 s |
| FFT, 1M points | 0.042 s | **0.008 s** | 0.026 s |
| Sort, 1M values | **0.015 s** | 0.228 s | 0.014 s |

A closed-form loop (`s=s+i`, 1M iterations) runs in about 0.00005 s; the general loop above is the honest interpreter number.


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

help eoq                        % help for all 7,530 builtins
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

- [x] Language and IE toolbox, 7,530 builtins, NIST-validated
- [x] Native AOT compiler for the numeric subset (`taraz build`)
- [x] Benchmarked head to head against GNU Octave, losses included
- [x] PyPI releases via Trusted Publishing, gated by CI and a wheel smoke test
- [ ] Close the measured gaps: FFT about 5x behind Octave's FFTW, small FFT about 1.1x NumPy
- [ ] Wider AOT coverage, so more of a real script compiles instead of interpreting
- [ ] Rust engine: language and 1,869-test core stay, interpreter core moves to compiled Rust, closing the scalar-loop gap instead of working around it
- [ ] Standalone distribution: single-binary releases for Windows, macOS and Linux, installed like an app, not a Python package
- [ ] First external users and their scripts in the test suite; every real script that fails becomes a permanent test

## Repository map

| Path | What it is |
|---|---|
| `mr.py` | The interpreter core, start here |
| `aot.py` | The native-code compiler behind `taraz build` |
| `ext/<family>/ext_*.py` | Extension modules, one per function family, auto-loaded |
| `tests/<family>/test_*.py` | Guard tests; `python3 test_mr.py` runs the 1,869-test core |
| [`samples/ie-course/`](samples/ie-course/) | IE course workflows, each with an independent witness |
| [`samples/external/`](samples/external/) | External scripts Taraz is tested against |
| [`validation/`](validation/) | NIST StRD reference validation |
| [`assets/`](assets/) | Logo and README artwork |

## Contributing

Small, witnessed steps. Pick a [`good first issue`](https://github.com/alirvzv/taraz/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22), make the change, run `python3 test_mr.py`, open a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) walks the whole path. A course workflow you solved, turned into a sample with an independent check, is a perfect first PR.

## License

MIT, copyright Alireza Bozorgi. See [LICENSE](LICENSE). Free for students, forever: that is the point.
