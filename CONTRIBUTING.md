# Contributing to Taraz

Welcome. Taraz is a free numerical language with MATLAB-like syntax and a
built-in Industrial Engineering toolbox. It grows by small, witnessed
steps — and your first contribution can be one of them, in minutes.

Working with an AI agent, or are one? Read [AGENTS.md](AGENTS.md)
first — branch rule, contribution lanes, and the exact verification
commands live there.

## Your first contribution

1. **Pick a small issue.** Start with
   [`good first issue`](https://github.com/alirvzv/taraz/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
   Each one is scoped to be finishable in one sitting and says exactly
   what "done" means.
2. **Set up.** You need Python 3.10+ with NumPy and SciPy — nothing else.

   ```bash
   git clone https://github.com/alirvzv/taraz.git
   cd taraz
   python3 -c "import mr; print(len(mr.BUILTINS))"   # sanity check
   ```
3. **Make the change.** See "Where things live" below.
4. **Prove it.** Run the core suite; it must stay green:

   ```bash
   python3 test_mr.py        # 1,869 tests
   ```

   If you touched a family under `ext/`, also run its guard suite
   the way CI does (test dirs are not packages, so they go on
   `PYTHONPATH`):

   ```bash
   PYTHONPATH=tests/fuzz:tests/compat:tests/core:tests/phase:tests/speed:tests/aot \
     python3 -m unittest discover -s tests/compat   # your family here
   ```
5. **Open a pull request** from a fork or topic branch — never push
   directly to `master`/`main` (maintainer development lives on
   `dev/taraz-loop`; see AGENTS.md) — describing what changed and how
   you verified it. Small and verified beats large and hopeful, every
   time.

## Two contribution lanes

Open issues carry one of two lane labels. **`human-first`** issues are
reserved for a first human contribution — agent-authored PRs on them will
be closed, however good they are. Claim one with a comment; the claim
holds for 7 days. **`agent-ok`** issues welcome agent-assisted work with
mandatory disclosure: in the PR description, name the AI tool and what it
produced, paste the witness command and its result, and be a human who
has read every line and can defend the change. One open agent-authored PR
per submitter at a time. First response to a new issue or PR: within 48
hours. Full policy: issue #25.

## The witness rule

Every change in Taraz carries a witness: a test, a reference value, or an
independent computation that would fail if the change were wrong. Numbers
in docs and README are measured, never estimated. If you add a function,
add its guard test; if you add a course workflow, add its independent
witness script next to it (see any `*_witness.py` in
`samples/ie-course/`).

## Where things live

| Path | What it is |
|---|---|
| `mr.py` | Interpreter core. Only touch it when the change is truly core. |
| `ext/<family>/ext_*.py` | Extension modules, auto-loaded by the core. New function families go in a new `ext_*.py` file under the matching family folder (`ext/phase/`, `ext/compat/`, `ext/fuzz/`, `ext/misc/`, `ext/data/`, `ext/financial/`, `ext/globalopt/`, `ext/speed/`, `ext/statistics/`, or `ext/wavelet/`) — never edit someone else's module for an unrelated change. |
| `aot.py` | Native-code compiler (`taraz build`). |
| `tests/<family>/test_*.py` | Guard tests. `test_mr.py` in the root is the core suite. |
| `samples/ie-course/` | IE course workflows (`.m`) with witness scripts. A solved course problem + witness is a perfect first PR. |
| `samples/external/` | Real-world scripts used as compatibility evidence. |
| `validation/` | NIST StRD reference validation. |
| `DOCS-fa.md` | Persian documentation; every builtin is indexed there. |

## Good first contributions

- Fix a catalogued defect from a `good first issue`.
- Add an IE course workflow with an independent witness.
- Improve help text or add a runnable example to a builtin.
- Translate a documentation section.
- Report a MATLAB script that Taraz runs wrong — with the script. A real
  failing script becomes a permanent test; that is a contribution too.

## Conduct

Be kind and concrete. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License

By contributing you agree your work is licensed under the MIT License,
same as the project. See [LICENSE](LICENSE).
