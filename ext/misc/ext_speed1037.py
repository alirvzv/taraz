"""Step 1037 (speed lane): cold start, scipy leak in lazy preload.

Measured leak (issue #15, probe step 1024, re-verified this
step): a fresh ``import mr`` leaves 154 scipy modules in
sys.modules, so every CLI start pays scipy even for disp(1+1).
Audit-hook trace of the first scipy import, this step:

    mr._init_extensions -> _init_extensions_lazy
      -> _load_ext_module('ext_compat449')
      -> ext_compat449.register, line 226:
         ``from scipy.special import erf as _erf``

Root cause: step 1005 seated lazy scipy stand-ins
(_install_lazy_scipy/_evict_lazy_scipy in mr.py) around the
EAGER extension load (_load_extensions), but the lazy registry
(step 1001) preloads side-effect modules through
_load_ext_module, which never installs the stand-ins. So the
first preloaded register() that names scipy eagerly --
ext_compat449's erf, captured into its formula FUNCS table --
imports real scipy.special and, with it, 154 modules.

This module is itself a side-effect module (it writes no
builtin, but patches mr state, so the index records it for
preload) and load order is by basename with ext_compat* last,
so it registers before ext_compat449 in the preload pass. It
does not touch mr.py; it seats the same discipline mr.py
already applies to eager load, per module, on the lazy path:

- register() installs the lazy scipy stand-ins immediately,
  covering the remaining preloads of this pass
  (ext_compat449 binds a _LazyAttr for erf instead of
  importing scipy.special), and wraps mr._load_ext_module so
  every later load -- remaining preloads and on-demand first
  use alike -- runs register() under the stand-ins and evicts
  them in a finally, exactly as _load_extensions does for the
  eager path. No user or core code ever sees a stand-in.
- A closure that captured a _LazyAttr resolves it on first
  actual use: _LazyAttr._load evicts any stand-ins and imports
  real scipy then, so behavior is unchanged, only deferred.
  Nested loads may evict an outer load's stand-ins early; a
  later ``from scipy...`` in that outer register then imports
  real scipy -- correctness unchanged, only eagerness returns
  for that one register.
- A host that already imported scipy, and TARAZ_EAGER_SCIPY=1,
  keep real scipy throughout: _install_lazy_scipy no-ops in
  both cases, as designed in step 1005.
- TARAZ_NO_SPEED1037=1 disables the patch entirely; it exists
  so the same benchmark script can measure pre/post
  interleaved in one run (notes/aot/speed1037-fa.md).

If this module ever becomes the last preloaded side module,
the stand-ins installed by register() would linger until the
first on-demand load or lazy-attr use; the guard test
(tests/aot/test_speed1037.py) counts scipy modules after a
fresh import and fails loudly in that case. The durable fix
belongs in mr.py (wrap _load_ext_module there, lane 1's file);
this module then becomes a no-op and can be deleted.
"""

import os


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1037") == "1":
        return {}
    import mr as _mr

    if getattr(_mr, "_speed1037_installed", False):
        return {}
    _mr._speed1037_installed = True

    _orig_load = _mr._load_ext_module

    def _load_ext_module(mod, _orig=_orig_load):
        _mr._install_lazy_scipy()
        try:
            return _orig(mod)
        finally:
            _mr._evict_lazy_scipy()

    _load_ext_module._speed1037 = True
    _mr._load_ext_module = _load_ext_module
    # Cover the remaining preloads of the pass already running;
    # the wrapper's finally evicts after the next module load.
    _mr._install_lazy_scipy()
    return {}
