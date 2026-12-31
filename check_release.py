#!/usr/bin/env python3
"""Release consistency gate (run in CI and before tagging).

One version, one builtin count, everywhere:

* taraz_version.VERSION is the single source; mr.VERSION,
  taraz_cli.VERSION, the pyproject dynamic-version attr and
  CITATION.cff (PEP 440 spelling) must agree with it.
* README.md / README-public.md / the pyproject description must
  not carry a stale exact builtin count or a stale aN release
  spelling -- both drifted silently before (7,439 claimed vs
  7,426 registered; 2.0.0a2 badged over 2.0.0-alpha.3 code).

Exit 1 with one line per problem.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def pep440(version):
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)-alpha\.(\d+)", version)
    if m:
        return f"{m.group(1)}.{m.group(2)}.{m.group(3)}a{m.group(4)}"
    return version


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
        return fh.read()


def main():
    import mr
    import taraz_cli
    import taraz_version

    version = taraz_version.VERSION
    problems = []
    for label, got in (("mr.VERSION", mr.VERSION),
                       ("taraz_cli.VERSION", taraz_cli.VERSION)):
        if got != version:
            problems.append(f"{label} is {got!r}, taraz_version "
                            f"is {version!r}")
    pyproject = read("pyproject.toml")
    if 'dynamic = ["version"]' not in pyproject or \
            'attr = "taraz_version.VERSION"' not in pyproject:
        problems.append("pyproject.toml does not take its version "
                        "from taraz_version.VERSION")
    citation = re.search(r'^version:\s*"([^"]+)"', read("CITATION.cff"),
                         re.M)
    if not citation or citation.group(1) != pep440(version):
        problems.append(
            f"CITATION.cff version is not {pep440(version)!r}")
    count = len(mr.BUILTINS)
    for name in ("README.md", "README-public.md", "pyproject.toml"):
        text = read(name)
        for m in re.finditer(r"([\d,]+) builtins", text):
            claimed = int(m.group(1).replace(",", ""))
            if claimed != count:
                problems.append(
                    f"{name} claims {claimed} builtins, "
                    f"{count} registered")
        for m in re.finditer(r"\b\d+\.\d+\.\d+a\d+\b", text):
            if m.group(0) != pep440(version):
                problems.append(
                    f"{name} mentions release {m.group(0)}, "
                    f"code is {pep440(version)}")
    if problems:
        for problem in problems:
            print("release check FAIL:", problem, file=sys.stderr)
        return 1
    print(f"release check OK: version {version}, {count} builtins")
    return 0


if __name__ == "__main__":
    sys.exit(main())
