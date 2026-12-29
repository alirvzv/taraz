"""Step 1042 (speed lane): cold start, saxutils/urllib chain.

Measured leak, this step: a fresh ``import mr`` leaves
urllib.request, http.client, email.parser, ssl and xml.sax in
sys.modules, so every CLI start pays that chain even for
disp(1+1). Audit-hook trace of the first urllib.request import:

    mr._init_extensions -> _init_extensions_lazy (preload)
      -> _load_ext_module('ext_compat741')
      -> ext_compat741 module level, line 75:
         ``from xml.sax.saxutils import escape as xml_escape``
      -> xml.sax.saxutils: ``import os, urllib.parse,
         urllib.request`` -> http.client -> email.parser, ssl

ext_compat741 is a side-effect module, so it preloads; its
escape is only called inside sbioexport. Standalone cost of
the chain, fresh subprocesses interleaved against a bare
interpreter, CPU median of 15: ``import xml.sax.saxutils``
adds 56.9 ms over baseline (urllib.request alone 59.5 ms).

This module is itself a side-effect module and load order is
by basename with ext_compat* last, so it registers before
ext_compat741 in the preload pass. It does not touch mr.py.
It wraps mr._load_ext_module (outside step 1037's wrapper)
and, for the duration of each outermost extension load,
seats lazy stand-ins for xml.sax and xml.sax.saxutils in
sys.modules -- the same discipline steps 1005/1037 apply to
scipy. ``from xml.sax.saxutils import escape`` then binds a
_LazyAttr1042; on first actual call it evicts the stand-ins
and imports the real saxutils, so behavior is unchanged,
only deferred. The wrapper is depth-counted: nested loads
(step 1037's wrapper evicts its scipy stand-ins after every
nested load, forcing a rebuild on the next sibling) neither
install nor evict here, and an install check on every entry
re-seats the stand-ins if a proxy use evicted them mid-load.
A host that already imported xml.sax.saxutils keeps the real
module (install no-ops), as does eager mode for modules that
loaded before this one registers (ext_phase595_excelio);
correctness never depends on the stand-ins being seated.

Second, smaller waste in the same pass, profiled this step:
mr._install_lazy_scipy builds a fresh proxy class and 24
proxy modules on every call, and step 1037's per-load wrapper
calls it ~400 times per cold start (48 preloads plus the
already-loaded loads that _LazyBuiltin attribute access
triggers), each nested finally evicting so the next sibling
rebuilds. Measured install+evict is ~37 us, ~15 ms of the
cold start, for objects that are identical every cycle. This
module replaces mr._install_lazy_scipy with a version that
builds the 24 proxies once, caches them, and re-seats the
same objects on later installs; guards (scipy already in
sys.modules, proxies already seated, TARAZ_EAGER_SCIPY=1) and
the _LAZY_SCIPY_PROXIES bookkeeping mr._evict_lazy_scipy
relies on are replicated exactly, so eviction, _LazyAttr
resolution and eager mode are unchanged.

TARAZ_NO_SPEED1042=1 disables both parts entirely; it exists
so the same benchmark script can measure pre/post interleaved
in one run (notes/aot/aot1042-fa.md). The durable fix belongs
in mr.py / ext_compat741 (lazy escape import there, cached
proxies in _install_lazy_scipy); this module then becomes a
no-op and can be deleted.
"""

import os


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1042") == "1":
        return {}
    import sys
    import types

    import mr as _mr

    if getattr(_mr, "_speed1042_installed", False):
        return {}
    _mr._speed1042_installed = True

    # --- xml.sax.saxutils stand-ins -------------------------
    _sax_cache = {}

    class _LazyAttr1042:
        """Callable proxy; evicts stand-ins, imports real attr."""

        __slots__ = ("_mod", "_attr", "_obj")

        def __init__(self, mod, attr):
            self._mod = mod
            self._attr = attr
            self._obj = None

        def _load(self):
            obj = self._obj
            if obj is None:
                _evict_sax()
                import importlib

                obj = getattr(
                    importlib.import_module(self._mod),
                    self._attr)
                self._obj = obj
            return obj

        def __call__(self, *args, **kwargs):
            return self._load()(*args, **kwargs)

        def __getattr__(self, item):
            return getattr(self._load(), item)

        def __repr__(self):
            return f"<lazy {self._mod}.{self._attr}>"

    class _LazySaxModule(types.ModuleType):
        def __getattr__(self, item):
            if item.startswith("__"):
                raise AttributeError(item)
            return _LazyAttr1042(self.__name__, item)

    def _install_sax():
        if "xml.sax.saxutils" in sys.modules:
            return  # real module, or stand-ins already seated
        for name in ("xml.sax", "xml.sax.saxutils"):
            if name in sys.modules:
                continue  # real xml.sax; seat saxutils alone
            proxy = _sax_cache.get(name)
            if proxy is None:
                proxy = _LazySaxModule(name)
                proxy.__path__ = []
                proxy.__package__ = name.rpartition(".")[0]
                _sax_cache[name] = proxy
            sys.modules[name] = proxy
        sax = sys.modules.get("xml.sax")
        if sax is _sax_cache.get("xml.sax"):
            sax.saxutils = sys.modules["xml.sax.saxutils"]

    def _evict_sax():
        for name, proxy in _sax_cache.items():
            if sys.modules.get(name) is proxy:
                del sys.modules[name]

    _depth = [0]
    _orig_load = _mr._load_ext_module

    def _load_ext_module(mod, _orig=_orig_load):
        _depth[0] += 1
        try:
            _install_sax()
            return _orig(mod)
        finally:
            _depth[0] -= 1
            if _depth[0] == 0:
                _evict_sax()

    _load_ext_module._speed1042 = True
    _mr._load_ext_module = _load_ext_module

    # --- cached scipy proxies -------------------------------
    _scipy_cache = [None]

    def _install_lazy_scipy_cached():
        if "scipy" in sys.modules or _mr._LAZY_SCIPY_PROXIES:
            return
        if os.environ.get("TARAZ_EAGER_SCIPY") == "1":
            return
        proxies = _scipy_cache[0]
        if proxies is None:

            class _LazyScipyModule(types.ModuleType):
                def __getattr__(self, item):
                    if item.startswith("__"):
                        raise AttributeError(item)
                    return _mr._lazy_attr(self.__name__, item)

            proxies = {}
            for name in _mr._SCIPY_SUBMODULES:
                proxy = _LazyScipyModule(name)
                proxy.__path__ = []
                proxy.__package__ = name.rpartition(".")[0]
                proxies[name] = proxy
            for name, proxy in proxies.items():
                parent, _, child = name.rpartition(".")
                if parent in proxies:
                    setattr(proxies[parent], child, proxy)
            _scipy_cache[0] = proxies
        _mr._LAZY_SCIPY_PROXIES.update(proxies)
        sys.modules.update(proxies)

    _install_lazy_scipy_cached._speed1042 = True
    _mr._install_lazy_scipy = _install_lazy_scipy_cached
    return {}
