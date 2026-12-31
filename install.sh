#!/bin/sh
# Install the `taraz` command for the current user.
# --no-build-isolation: build with the setuptools already on the
# machine, so installation needs no network access.  Inside a
# venv the --user flag would be wrong (and externally-managed
# system pythons refuse --user installs), so it is used only
# outside one.
set -eu
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
command -v "$PY" >/dev/null 2>&1 || {
    echo "install: $PY not found; Taraz needs Python 3.10+" >&2
    exit 1
}
"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || {
    echo "install: Taraz needs Python 3.10 or newer" >&2
    exit 1
}
if "$PY" -c 'import setuptools' >/dev/null 2>&1; then
    BUILD="--no-build-isolation"
else
    echo "install: setuptools not found for $PY; falling back to" \
         "an isolated build (needs network access)" >&2
    BUILD=""
fi
if [ -n "${VIRTUAL_ENV:-}" ]; then
    "$PY" -m pip install $BUILD .
else
    "$PY" -m pip install $BUILD --user .
fi
echo "installed: taraz --version"
