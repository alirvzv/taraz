"""Single source of truth for the Taraz version.

mr.py, taraz_cli.py, pyproject.toml (dynamic attr), CITATION.cff
and the READMEs all take the version from here; check_release.py
fails CI when any copy drifts.  This module imports nothing, so
taraz_cli can use it without importing the interpreter.
"""

VERSION = "2.0.0-alpha.3"
