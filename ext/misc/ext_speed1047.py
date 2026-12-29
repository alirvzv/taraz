"""Step 1047 (speed lane): cold start, ext preload import chains.

Measured leak, this step: after steps 1037+1042 a fresh
``import mr`` still leaves copy, socket, sqlite3 and
xml.etree.ElementTree (with xml.etree, ElementPath,
_elementtree, pyexpat, sqlite3.dbapi2, _sqlite3, selectors,
select, array) in sys.modules, so every CLI start pays them
even for disp(1+1). Audit-hook trace of the first import of
each, fresh process:

    copy                  <- ext_compat293 module level, line 55
                             (also ~30 other ext modules)
    xml.etree.ElementTree <- ext_compat561 module level, line 112
                             (also ext_compat565/577/741)
    sqlite3               <- ext_compat653 module level, line 54
    socket                <- ext_compat689 module level, line 77

All four are side-effect (preload) modules, but every use is
attribute access inside a builtin body (copy.copy in the
mldivide shim, _ET.parse / except _ET.ParseError,
sqlite3.connect / except sqlite3.Error, socket.socket /
socket.AF_INET). Standalone cost, fresh subprocesses
interleaved against a bare interpreter, CPU median of 15:
ElementTree +12.2 ms, socket +6.8 ms, sqlite3 +2.8 ms,
copy +1.7 ms, all four together +18.9 ms over baseline.

This module is itself a side-effect module and load order is
by basename with ext_compat* last, so it registers before
every importer above in the preload pass. It does not touch
mr.py. It wraps mr._load_ext_module (outside step 1042's
wrapper) and, for the duration of each outermost extension
load, seats lazy stand-ins for copy, socket, sqlite3,
xml.etree and xml.etree.ElementTree in sys.modules -- the
same discipline steps 1005/1037/1042 apply to scipy and
xml.sax.saxutils. ``import socket`` then binds the stand-in;
the first attribute access evicts all stand-ins and imports
the real module, so behavior is unchanged, only deferred
(except-clause attributes such as sqlite3.Error resolve to
the real class at that point). The wrapper is depth-counted:
nested loads neither install nor evict, and an install check
on every entry re-seats the stand-ins if a proxy use evicted
them mid-load.

Only xml.etree and its leaf are proxied, never xml itself:
seating an xml stand-in breaks a real xml.sax.saxutils import
(step 1042's escape, first use inside an extension load)
with ModuleNotFoundError, while the real xml/__init__ is a
few lines and imports nothing heavy. Verified in a bare
interpreter: with xml.etree + leaf + xml.sax + saxutils
stand-ins seated, ``import xml.etree.ElementTree as _ET``
and ``from xml.sax.saxutils import escape`` both bind the
stand-ins, and evicting either family then importing the
real module works with the other family still seated.

A host that already imported any target keeps the real module
(install no-ops per name), as does eager mode for modules
that loaded before this one registers; correctness never
depends on the stand-ins being seated.

TARAZ_NO_SPEED1047=1 disables the patch entirely; it exists
so the same benchmark script can measure pre/post interleaved
in one run (notes/aot/aot1047-fa.md). The durable fix belongs
in the importing ext_compat modules (lazy import inside the
builtin bodies); this module then becomes a no-op and can be
deleted.
"""

import os

_TARGETS = ("copy", "socket", "sqlite3",
            "xml.etree", "xml.etree.ElementTree")


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1047") == "1":
        return {}
    import sys
    import types

    import mr as _mr

    if getattr(_mr, "_speed1047_installed", False):
        return {}
    _mr._speed1047_installed = True

    _cache = {}

    class _LazyModule1047(types.ModuleType):
        # Attribute access is first real use: evict the
        # stand-ins, import the real module, return the real
        # attribute. Returning a lazy attribute proxy instead
        # (step 1042's shape, enough for a lone callable)
        # breaks constant arguments evaluated before the call
        # resolves, e.g. socket.socket(socket.AF_INET, ...)
        # passes the proxy itself as the family integer --
        # caught by this step's guard test.
        def __getattr__(self, item):
            if item.startswith("__"):
                raise AttributeError(item)
            _evict()
            import importlib

            return getattr(
                importlib.import_module(self.__name__), item)

    def _install():
        for name in _TARGETS:
            if name in sys.modules:
                continue  # real module, or stand-in seated
            proxy = _cache.get(name)
            if proxy is None:
                proxy = _LazyModule1047(name)
                proxy.__path__ = []
                proxy.__package__ = name.rpartition(".")[0]
                _cache[name] = proxy
            sys.modules[name] = proxy
        etree = sys.modules.get("xml.etree")
        if etree is _cache.get("xml.etree"):
            etree.ElementTree = \
                sys.modules["xml.etree.ElementTree"]

    def _evict():
        for name, proxy in _cache.items():
            if sys.modules.get(name) is proxy:
                del sys.modules[name]

    _depth = [0]
    _orig_load = _mr._load_ext_module

    def _load_ext_module(mod, _orig=_orig_load):
        _depth[0] += 1
        try:
            _install()
            return _orig(mod)
        finally:
            _depth[0] -= 1
            if _depth[0] == 0:
                _evict()

    _load_ext_module._speed1047 = True
    _mr._load_ext_module = _load_ext_module
    return {}
