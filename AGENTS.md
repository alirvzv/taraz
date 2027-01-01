# AGENTS.md — working in the Taraz repository

Taraz (تراز) is a free, open-source (MIT) numerical computing
language with MATLAB-like syntax — matrix-first, 1-based indexing —
and a built-in Industrial Engineering / Operations Research toolbox.
Author and copyright holder: **Alireza Bozorgi**. Credit him; do not
name any AI assistant or vendor as an author of this project, in
code, docs, commits, or release notes. If an AI tool produced part
of a change, disclose that in the pull-request description (see
`CONTRIBUTING.md`), never as authorship.

Read first: `README.md` (proof table), `CONTRIBUTING.md` (lanes and
witness rule), `llms.txt` (measured numbers and limits),
`COMPAT-fa.md` (known differences from MATLAB). Do not guess
function names or signatures — every builtin has help text:
`taraz -e "help <name>"`.

## Branch rule

Maintainer development happens on the branch **`dev/taraz-loop`**.
Before any change, check the current branch (`git branch
--show-current`). Never commit or push directly to `master` or
`main`; merging to the main line happens only when the maintainer
coordinates it. External contributors work from a fork or topic
branch and open a pull request — the same rule applies: no direct
pushes to the main line.

Contribution lanes (`CONTRIBUTING.md`): `human-first` issues are
reserved for a first human contribution — do not open agent-authored
PRs on them. `agent-ok` issues welcome agent-assisted work with
mandatory disclosure: name the AI tool and what it produced, paste
the witness command and its result, one open agent-authored PR per
submitter at a time.

## Setup and first result

Requires Python 3.10+ with NumPy and SciPy (`pyproject.toml`:
dependencies are exactly `numpy` and `scipy`; do not add new
runtime dependencies).

```bash
pip install taraz-ie
taraz -e "disp(eoq(10000, 50, 2))"     # → 707.107
taraz -e "disp(mm1(8, 10))"            # → 0.8  4  3.2  0.5  0.4
```

From a checkout, the sanity check is:

```bash
python3 -c "import mr; print(len(mr.BUILTINS))"
```

CLI surface (from `taraz_cli.py`): `taraz` (REPL), `taraz file.m`,
`taraz -e "<code>"`, `taraz build file.m [-o <prog>]` (native binary
for the numeric subset), `taraz --help`, `taraz --version`.

## Verify every change (witness rule)

Every change carries a witness: a test, a reference value, or an
independent computation that would fail if the change were wrong.
Numbers in docs are measured, never estimated. Before calling work
done, run what applies and paste the command and result in the PR:

```bash
python3 test_mr.py        # core suite, must stay green
python3 verify.py         # core tests + NIST StRD + benchmark subset
python3 check_release.py  # version + builtin-count consistency
ruff check .              # syntax / undefined names only (pyproject)
```

Guard tests live in `tests/<family>/test_*.py` and are not packages;
CI runs them per directory with every test dir on `PYTHONPATH`.
Mirror CI for the family you touched, e.g.:

```bash
PYTHONPATH=tests/fuzz:tests/compat:tests/core:tests/phase:tests/speed:tests/aot \
  python3 -m unittest discover -s tests/compat
```

(CI currently discovers only `tests/compat`, `tests/core`,
`tests/fuzz`, `tests/phase`, `tests/aot`. The other suites on disk —
`tests/control`, `tests/curvefit`, `tests/financial`,
`tests/geometry`, `tests/globalopt`, `tests/image`,
`tests/optimization`, `tests/signal`, `tests/speed`,
`tests/statistics`, `tests/wavelet` — are **not** run by CI, so a
green CI does not cover them; run the one for your family the same
way before calling work done.)

### Compatibility corpus (corpus48)

The fixed corpus of 48 real third-party MATLAB course scripts is
the compatibility yardstick. The scripts themselves are third-party
code and are **not** committed to this repo; the runner and manifest
are in `notes/corpus48/`. With a local checkout of the corpus:

```bash
TARAZ_CORPUS48=/path/to/corpus48 \
  python3 notes/corpus48/run48.py notes/corpus48/results-<step>.json
```

It prints `PASS n /48` (exit code 0 per script; numeric correctness
of outputs is not checked, so the rate is a ceiling). Known limit:
the runner currently resolves `mr.py` from the maintainer's checkout
path (`~/workspace/matlab-revival/mr.py`), so from a differently
located clone it will not find the interpreter — that is a runner
bug to fix, not a corpus result. Do not copy
third-party corpus code, or MATLAB code, into this repo; semantics
are reconstructed from documentation and differential tests.

## Where things live

| Path | What it is |
|---|---|
| `mr.py` | Interpreter core. Touch only for truly core changes. |
| `aot.py` | Native-code compiler behind `taraz build`. |
| `taraz_cli.py` | Light CLI entry; `--help`/`--version` answer without importing `mr`. |
| `ext/<family>/ext_*.py` | Extension modules, auto-loaded. Families: `compat`, `data`, `financial`, `fuzz`, `globalopt`, `misc`, `phase`, `speed`, `statistics`, `wavelet`. New function families go in a new `ext_*.py` under the matching family folder — never edit someone else's module for an unrelated change. |
| `tests/<family>/test_*.py` | Guard tests; `test_mr.py` in the root is the core suite. |
| `notes/<family>/` | Working notes and measurements. |
| `fuzz/` | Fuzz scripts. |
| `samples/ie-course/` | IE course workflows (`.m`) with `*_witness.py` independent checks. |
| `samples/external/` | Real-world scripts used as compatibility evidence. |
| `validation/` | NIST StRD reference validation. |
| `llms.txt`, `benchmarks.json`, `verify.py`, `CITATION.cff` | Public/agent surfaces; keep in the root. |

Structure rules:

- **No new files in the repo root** unless they are core or a public
  surface like the ones above. Extensions go in `ext/<family>/`,
  tests in `tests/<family>/`, notes in `notes/<family>/`, fuzz
  scripts in `fuzz/`.
- One change, one verification. Small witnessed steps beat large
  hopeful ones; never stack a patch on a broken patch — fix the
  cause or roll back.
- Presence of a function name is not depth: implement documented
  semantics and pin them with a guard test against a reference
  value or an independent computation.
- When a headline number changes (builtin count, test count, corpus
  rate, benchmark), update every surface that carries it in the
  same change — `README.md`, `README-fa.md`, `README-public.md`,
  `index.html`, `pyproject.toml`, `llms.txt`, `benchmarks.json`,
  and `FUNCTIONS-en.md` when the builtin set changes — with the same
  measured value, and run `python3 check_release.py`.
- Quote speed only from `benchmarks.json` with its date and method;
  never extrapolate the compiled-loop number to interpreted code.
- No fake activity: no invented users, testimonials, stars, or
  contributor accounts. Report only what was measured.

## License

MIT, copyright Alireza Bozorgi. See `LICENSE`.
