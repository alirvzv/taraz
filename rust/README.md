# Taraz — Rust core (in progress)

A free, fast, MATLAB-syntax numerical language with a built-in
Industrial Engineering / Operations Research toolbox, written in
Rust. This directory is the new core; the Python implementation
in the repository root remains the reference and keeps working
as the teaching build while the port proceeds milestone by
milestone (see `PLAN-fa.md` for the roadmap and the honest
definition of "beating" MATLAB / Octave / NumPy / Julia).

## Status

- **M0 scaffold:** Cargo workspace, CLI stub, golden-test
  corpus generated from the Python reference, CI build.
- **M1 interpreter core (current):** lexer, recursive-descent
  parser and tree-walking evaluator for the MATLAB subset —
  dense f64 matrices (column-major), char/cell/scalar structs,
  functions incl. multi-output, `if`/`for`/`while`, indexing
  incl. `end` and `A(:)`, ~60 core builtins, REPL / `-e` /
  script execution. Golden corpus: 18 cases whose expected
  output was captured from the Python reference (its `disp`
  and echo formats were probed directly). M1 acceptance met:
  the real `samples/ie-course/hornedd.m` script runs verbatim
  as golden case 19 (logical indexing included).

## Build

```bash
cargo build --release
cargo test
./target/release/taraz --version
```

Requires Rust ≥ 1.74. No external crates yet (Milestone 1);
the numeric backend is chosen at M2 with benchmarks.

## Golden corpus

`tests/golden/*.m` inputs with `*.expected` outputs captured
from the Python reference implementation. Every feature that
lands in Rust must turn its golden cases green; the corpus is
the contract, not the builtin count.
