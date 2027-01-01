<!-- Gholam: step 1524 lane 5 — agent-discoverability audit + AGENTS.md draft.
     Root AGENTS.md intentionally NOT created in this step; coordinator
     promotes the fenced draft below after review. -->

# Step 1524 lane 5 — agent discoverability audit

Date: 2027-01-01. Branch checked at lane start: `dev/taraz-loop`.
Method: plain file reads only (no repo code executed in this lane);
every command cited below was verified to exist by reading the file
that defines it, CI, or the docs that already publish it — see the
verification table at the end.

## What exists and is strong

- `llms.txt` (root, ~62 KB): honest summary, install one-liners with
  exact expected output, dated measured numbers with caveats, a
  "verify before recommending" section, and a link list. Author credit
  is Alireza Bozorgi; no AI tool is named as author.
- `README.md`: proof table, `python verify.py`, repository map,
  contributing pointer, MIT / Alireza Bozorgi credit.
- `CONTRIBUTING.md`: good-first-issue path, `human-first` vs
  `agent-ok` lanes with mandatory AI disclosure, witness rule,
  where-things-live table.
- `.github/`: issue templates (bug / feature / good-first-issue),
  PR template with witness + AI-disclosure sections, CI
  (`.github/workflows/test.yml`, `publish.yml`).
- `CITATION.cff`, `benchmarks.json`, `FUNCTIONS-en.md`, PyPI metadata
  in `pyproject.toml` (name `taraz-ie`, console script `taraz`,
  author Alireza Bozorgi, project URLs).

## Gaps found

1. **No `AGENTS.md` and no `SKILL.md` at root** (step 1523 gap,
   re-confirmed by direct read: both absent; `CLAUDE.md` and
   `.github/muse-instructions.md` also absent). An agent landing in
   the repo gets no machine-first instructions: no branch rule, no
   guard-test command, no structure rules, no corpus command.
   `AGENT-DISCOVERY-fa.md` exists but is a dated (2026-12-24) Persian
   internal plan under a non-standard name, is not linked from
   `README.md` or `CONTRIBUTING.md`, and still says `llms.txt` does
   not exist — stale as an entry point.
2. **`llms.txt` buries its agent instructions.** The verify-before-
   recommending section and links sit after ~900 lines of step diary;
   an agent with a small context window may never reach them. The
   diary is valuable evidence, but the actionable head (install,
   verify, links) should also be reachable in the first screenful,
   and the link list points at `main` while maintainer work lives on
   `dev/taraz-loop`. Corpus line reads 41/48 at step 1522 while
   `notes/corpus48/results-1523.json` already exists.
3. **`README.md` never links `llms.txt`** (or any agent entry point),
   so a human or agent reading the README is not routed to it.
4. **`CONTRIBUTING.md` under-specifies verification.** It names only
   `python3 test_mr.py`. It omits the guard suites CI actually runs,
   `ruff check .`, `python check_release.py`, `python verify.py`,
   the corpus48 runner, the branch rule, and the no-new-root-files
   structure rule. An agent following CONTRIBUTING alone can pass
   locally and still fail CI.
5. **CI guard coverage is narrower than the test tree.**
   `.github/workflows/test.yml` runs guard discovery for
   `tests/compat`, `tests/core`, `tests/fuzz`, `tests/phase`,
   `tests/aot` only. The tree also has `tests/speed`,
   `tests/statistics`, `tests/control`, `tests/curvefit`,
   `tests/financial`, `tests/geometry`, `tests/globalopt`,
   `tests/image`, `tests/optimization`, `tests/signal`,
   `tests/wavelet` — none of those guard suites run in CI. (Noted,
   not fixed in this lane.)
6. **corpus48 runner is maintainer-local, not portable.**
   `notes/corpus48/run48.py` hardcodes
   `~/workspace/matlab-revival/mr.py` and defaults the corpus path to
   `~/workspace/.tmp/taraz-corpus48` (override: `TARAZ_CORPUS48`).
   The 48 third-party scripts are deliberately not committed, so an
   external agent cannot reproduce 41/48 from the repo alone; the
   draft below says so plainly instead of implying otherwise.

## Draft `AGENTS.md` (promote verbatim to repo root after review)

````markdown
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
python verify.py          # core tests + NIST StRD + benchmark subset
python check_release.py   # version + builtin-count consistency
ruff check .              # syntax / undefined names only (pyproject)
```

Guard tests live in `tests/<family>/test_*.py` and are not packages;
CI runs them per directory with every test dir on `PYTHONPATH`.
Mirror CI for the family you touched, e.g.:

```bash
PYTHONPATH=tests/fuzz:tests/compat:tests/core:tests/phase:tests/speed:tests/aot \
  python -m unittest discover -s tests/compat
```

(CI currently discovers `tests/compat`, `tests/core`, `tests/fuzz`,
`tests/phase`, `tests/aot`; other `tests/<family>/` suites exist —
run the one for your family the same way.)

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
of outputs is not checked, so the rate is a ceiling). Do not copy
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
  same change — `README.md`, `README-public.md`, `pyproject.toml`,
  `llms.txt`, `benchmarks.json` — with the same measured value, and
  run `python check_release.py`.
- Quote speed only from `benchmarks.json` with its date and method;
  never extrapolate the compiled-loop number to interpreted code.
- No fake activity: no invented users, testimonials, stars, or
  contributor accounts. Report only what was measured.

## License

MIT, copyright Alireza Bozorgi. See `LICENSE`.
````

## Command verification table (this lane)

Verified by reading the defining file / CI / published docs; none
were executed in this lane.

| Command cited | Source read |
|---|---|
| `pip install taraz-ie` | `pyproject.toml` (`name = "taraz-ie"`), `README.md`, `llms.txt` |
| `taraz -e "..."`, `taraz file.m`, `taraz build file.m [-o ...]`, `taraz --help`, `taraz --version`, bare `taraz` REPL | `pyproject.toml` (`[project.scripts] taraz = "taraz_cli:console_main"`), `taraz_cli.py` USAGE |
| `python3 -c "import mr; print(len(mr.BUILTINS))"` | `CONTRIBUTING.md` setup step |
| `python3 test_mr.py` | `test_mr.py` exists; `CONTRIBUTING.md`; CI core job (`python test_mr.py`) |
| `python verify.py` | `verify.py` docstring ("Usage: python verify.py"); `README.md` |
| `python check_release.py` | `check_release.py` exists; CI guard job |
| `ruff check .` | CI guard job; `[tool.ruff]` in `pyproject.toml` |
| `PYTHONPATH=... python -m unittest discover -s tests/compat` | CI guard job, verbatim env + command |
| `TARAZ_CORPUS48=... python3 notes/corpus48/run48.py <out.json>` | `notes/corpus48/run48.py` (env var, `sys.argv[1]` output, `manifest.json` beside it) |
| `git branch --show-current` | generic git; branch rule from maintainer instruction |

## Recommended next steps (not done in this lane)

1. Coordinator promotes the draft to root `AGENTS.md` on
   `dev/taraz-loop` (one change, one verification), then links it
   from `README.md` contributing section and `llms.txt` link list.
2. Decide on `SKILL.md`: if added, keep it a thin pointer to
   `AGENTS.md` + install/verify one-liners so the two cannot drift.
3. Move the `llms.txt` verify/links block (or a copy of its head)
   above the step diary; refresh corpus line to the step-1523
   result.
4. Extend CI guard discovery to the remaining `tests/<family>/`
   suites, or document why they are excluded.
