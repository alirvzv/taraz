<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo.svg" alt="Taraz logo" width="150">
</picture>

<img src="assets/banner.svg" alt="Taraz — MATLAB syntax, Industrial Engineering brain" width="100%">

# Taraz (تراز)

### The toolbox MATLAB sells separately is one function call here — and free.

[![PyPI](https://img.shields.io/pypi/v/taraz-ie.svg)](https://pypi.org/project/taraz-ie/)
[![License: MIT](https://img.shields.io/badge/license-MIT-f59e0b.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab.svg)](https://www.python.org/)
[![Core tests](https://img.shields.io/badge/core%20tests-1%2C867%20passing-22c55e.svg)](#proof-not-promises)
[![NIST StRD](https://img.shields.io/badge/NIST%20StRD-58%2F58-22c55e.svg)](#proof-not-promises)
[![External scripts](https://img.shields.io/badge/external%20scripts-141%2F141-22c55e.svg)](#proof-not-promises)

**Taraz is a free, open-source numerical computing language with MATLAB-like
syntax** — matrix-first, 1-based indexing — **and a full Industrial
Engineering / Operations Research toolbox built in**, not sold separately.
Queueing, inventory, scheduling, simulation, quality control and production
planning are one function call away, next to linear algebra, optimization,
statistics, signal processing and control.

```bash
pip install taraz-ie
taraz -e "disp(eoq(10000, 50, 2))"     # → 707.107
```

<sub>Published on PyPI as [`taraz-ie`](https://pypi.org/project/taraz-ie/) (2.0.0a2). Requires Python 3.10+ with NumPy and SciPy.</sub>

<img src="assets/terminal.svg" alt="A Taraz terminal session: EOQ, M/M/1 queue and matrix arithmetic" width="92%">

[![Try in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/alirvzv/taraz/blob/main/examples/taraz_colab.ipynb)

</div>

## Why Taraz

Python is a great general-purpose language. MATLAB is a great numerical
language behind a license. Octave is a free MATLAB clone without the
toolboxes an industrial engineer actually opens every day. Taraz exists
because none of them gives you all of this in one install:

- **You already know the syntax.** MATLAB-style, matrix-first, 1-based —
  course scripts and habits carry over, no relearning, no translation layer.
- **The IE toolbox is built in, not sold.** EOQ, queueing, CPM/PERT,
  scheduling, facility location, SPC, simulation — in MATLAB these are
  separate paid toolboxes; in Taraz they are one function call away, free.
- **Hot loops compile to native code.** The interpreter is honest about
  being an interpreter; `taraz build` turns the numeric subset into a
  standalone binary whose hot loop measured **≈400× faster than Octave**
  on the same script.
- **One line to install, zero license.** Free and open source under MIT,
  for students first — that is the point.

| What you get in one install | Taraz | MATLAB | Octave | Python + NumPy |
|---|:---:|:---:|:---:|:---:|
| MATLAB syntax, 1-based matrices | ✅ | ✅ | ✅ | ❌ |
| IE / OR toolbox included | ✅ free | 💲 paid add-ons | ❌ | ❌ assemble it yourself |
| Native binary from your script | ✅ `taraz build` | 💲 Compiler add-on | ❌ | ❌ |
| Free and open source | ✅ MIT | ❌ | ✅ | ✅ |
| Help per function, example for most | ✅ 7,236 builtins | partial | partial | varies |

## Proof, not promises

Every number below is measured, and the evidence lives in this repository.
One command re-runs the core tests, the NIST StRD validation and a
benchmark subset, and prints the table:

```bash
python verify.py
```

| KPI | Result | Evidence |
|---|---:|---|
| Built-in functions | **7,236** | help text for every one; an example line for most of them |
| Core test suite | **1,868 passing** | `python3 test_mr.py` |
| NIST StRD reference datasets | **58 / 58** | `validation/` |
| External real-world scripts | **141 / 141 passing** | `samples/external/` |
| Zero to first correct result | **54 seconds** | fresh venv, docs only — [USER-SIM-fa.md](USER-SIM-fa.md) |
| Cold start (`--version`) | **31–55 ms** | version banner only, no script run |
| Cold start, real script (`-e "disp(1+1)"`) | **≈376 ms CPU** | median of 9 interleaved, 2026-12-30 step 1106 (was 465.7 ms before deferred side-module loading); NumPy import is most of the remainder |
| Hot loop, compiled vs Octave | **≈400× faster** | [BENCHMARK-fa.md](BENCHMARK-fa.md) |

## Speed, measured against GNU Octave 8.4

Same scripts on both engines, median of 5 runs. Read this table the way it
was measured: on matrix work Taraz already stands next to Octave, and where
raw interpreter speed matters, Taraz's answer is not a faster interpreter —
it is compiling the hot part to native code, where the same loop runs
≈400× faster than Octave. The remaining gaps are named, measured, and on
the roadmap below with the plan that closes them.

<img src="assets/benchmark.svg" alt="Taraz speed versus GNU Octave 8.4" width="92%">

| Workload | Taraz | Octave 8.4 | Python + NumPy |
|---|---:|---:|---:|
| Scalar loop, 1M iterations | 3.189 s · **0.004 s compiled** | 1.669 s | 0.050 s |
| Matrix multiply 500×500 | **0.198 s** | 0.199 s | 0.091 s |
| Linear solve 1000×1000 | 0.446 s | 0.392 s | 0.259 s |
| FFT, 1M points | 0.032 s | **0.029 s** | 0.063 s |
| Sort, 1M values | **0.305 s** | 0.322 s | 0.014 s |

The interpreter loop is Taraz's honest weak spot — so Taraz compiles it.
`taraz build hot.m -o hot` turns the numeric subset (scalars, 2-D arrays,
loops, user functions) into a **single native binary with no Python at run
time**. Anything outside the subset fails the build with the construct named,
never silently changing behaviour.

## Sixty seconds of Taraz

```matlab
A = [1 2; 3 4];
disp(inv(A))                    % -2  1 / 1.5  -0.5

Q = eoq(10000, 50, 2);          % economic order quantity → 707.107
r = mm1(8, 10);                 % M/M/1 queue → [0.8  4  3.2  0.5  0.4]
x = linprog([-3;-5], [1 0; 0 2; 3 2], [4; 12; 18]);
disp(x')                        % LP optimum → 2  6

help eoq                        % help text for all 7,236 builtins, example for most
```

```bash
taraz                # interactive REPL
taraz demo.m         # run a script
taraz build hot.m    # native binary, no Python at run time
```

## What's inside

| | |
|---|---|
| **Language** | Matrix literals, 1-based indexing, cells, structs, function handles, classes, string arrays, tables — MATLAB semantics, pinned by tests |
| **Numerics** | Linear algebra, sparse matrices, optimization (`linprog`, `fmincon`, …), ODEs, FFT, statistics, curve fitting, control systems |
| **IE / OR toolbox** | EOQ & inventory, queueing (M/M/1 …), CPM/PERT, scheduling, facility location, SPC, reliability, simulation, forecasting, transportation |
| **Course-ready** | hundreds of complete Industrial Engineering workflows in [`samples/ie-course/`](samples/ie-course/), each checked against an independent computation |
| **Honest edges** | Known differences from MATLAB are documented and test-pinned in [COMPAT-fa.md](COMPAT-fa.md) — Taraz is broad and heavily tested, not yet a drop-in MATLAB replacement |

## Documentation

- [DOCS-fa.md](DOCS-fa.md) — Persian documentation with runnable IE course examples
- [OR-EXAMPLES-fa.md](OR-EXAMPLES-fa.md) — solved operations-research examples, chapter by chapter
- [MIGRATION-fa.md](MIGRATION-fa.md) — migrating MATLAB code to Taraz
- [COMPAT-fa.md](COMPAT-fa.md) — known differences from MATLAB, each pinned by a test
- [BENCHMARK-fa.md](BENCHMARK-fa.md) — full benchmark method and numbers
- [README-fa.md](README-fa.md) — Persian readme

## Roadmap — where this goes

The goal is stated plainly: **the most complete free numerical language for
industrial engineering** — MATLAB's syntax, the toolboxes MATLAB sells,
and speed that does not ask you to leave. The plan, in order:

- [x] Language + IE toolbox, 7,236 builtins, NIST-validated
- [x] Native AOT compiler for the numeric subset (`taraz build`)
- [x] Benchmarked head-to-head against GNU Octave
- [x] **PyPI release `taraz-ie`** — published via Trusted Publishing; `pip install taraz-ie`
- [ ] **X — close the measured gaps.** FFT fast path (gap closed 2026-12-28: 5.6× → ~1.1× behind Octave, re-measured; Octave figure from 2026-12-23) and wider AOT coverage, so more of a real script compiles instead of interprets
- [ ] **Y — switch the engine to Rust.** The language and its 1,868-test core stay; the interpreter core moves to a compiled Rust engine, which is how the scalar-loop gap closes for good instead of being worked around
- [ ] **Z — standalone distribution.** Single-binary releases for Windows, macOS and Linux, so a student installs Taraz like an app, not a Python package
- [ ] First external users and their scripts in the test suite — every real script that fails becomes a permanent test


## Repository map — start here

The root holds the engine and its extension modules; everything else is
grouped. If you are new, you only need four things:

| Path | What it is |
|---|---|
| `mr.py` | The interpreter core — start here to understand Taraz |
| `aot.py` | The native-code compiler behind `taraz build` |
| `ext/<family>/ext_*.py` | Extension modules, one per function family, auto-loaded by the core |
| `tests/<family>/test_*.py` | Guard tests; `python3 test_mr.py` runs the 1,868-test core suite |
| [`samples/ie-course/`](samples/ie-course/) | Complete IE course workflows, each with an independent witness script |
| [`samples/external/`](samples/external/) | Real-world external scripts Taraz is tested against |
| [`validation/`](validation/) | NIST StRD reference validation |
| [`assets/`](assets/) | Logo and README artwork |

## Contributing — your first change in minutes

Taraz grows by small, witnessed steps, and a first contribution is
deliberately tiny: pick a
[`good first issue`](https://github.com/alirvzv/taraz/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22),
make the change, run `python3 test_mr.py`, and open a pull request.
[CONTRIBUTING.md](CONTRIBUTING.md) walks the whole path — setup, the
witness rule every change follows, and where new functions and samples
live. Students are especially welcome: a course workflow you solved,
turned into a sample with an independent check, is a perfect first PR.

## License

MIT — see [LICENSE](LICENSE). Free for students, forever: that is the point.
