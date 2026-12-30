"""Step 1116 (speed lane): small-fft dispatch, fourth cut.

The competitor re-measure 2026-12-30b (step 1108) left the
per-call cost of y=fft(x) at 27/27/35 us for n=64/256/1024,
9.9x/5.5x/2.5x bare NumPy. Profiled this step (interleaved
medians, process_time, row sin(1:n), loaded machine): the
statement costs ~32 us at n=64, of which the transform plus
snap is ~9 (pocketfft c2c 2.1, snap scan ~6, the step-1012
component-max formula) and the rest is dispatch. The single
largest dispatch item is the plain-file shadow check,
_find_plain_cached at ~6.4 us, and a statement call pays it
twice: once in ext_compat1104's call_named guard (which
loads after every ext_speed module, so no speed layer can
sit above it) and once in the core _call_named. Inside that
6.4 us, _search_dirs is ~2.8 (os.getcwd plus os.path.abspath
per folder, abspath re-deriving the cwd) and the folder
mtime stat ~2.3; the cache lookup itself is the remainder.

This module seats four replacements, registers no new name,
and changes no output bit on any taken path:

1. _search_dirs / _find_plain_cached, same semantics, cheaper
   folder list: the cwd is taken once from os.getcwd (already
   absolute, so normpath is the whole of abspath for it) and
   each _path entry is normpath'd, joined to the cwd first
   when relative -- exactly abspath's result -- with the
   dedup order kept. The (cwd, path) -> dirs tuple is cached
   in a small module dict, so a repeat call pays getcwd plus
   the folder stats and nothing else. The freshness contract
   is untouched: every call still stats every search folder
   and compares mtime_ns against the interpreter's own
   _lookup_cache, so an fft.m appearing mid-loop still takes
   effect on the next call, and a stat failure still falls
   back to _find_file. Every builtin call benefits, not only
   fft; that is the point, since the double payment above is
   per call, not per fft.

2. eval_call and _call_named wrapped (the ext_speed1095
   precedent) so an
   fft/ifft call in the taken form is answered in one layer:
   the shadow checks are replicated in the core's order
   (nested function, frame locals, class, current-class
   static method, user function, import, plain file -- the
   ClassObject method case cannot arise, the taken argument
   is an exact ndarray), with the import check short-circuited
   only when no import table, wildcard or package exists that
   could resolve the name, and everything else delegates whole
   to the captured predecessor. A user fft/ifft therefore
   still wins exactly as before, by every route. The
   eval_call layer is what a statement call reaches first: it
   takes only a name not held in the environment (a variable,
   handle or indexing target delegates whole, before any
   argument is evaluated, exactly as the core orders it), one
   requested output, and the profiler off (a profiled call
   delegates so the count is recorded); arguments are then
   evaluated by the core _eval_args, and a form the taken
   check refuses delegates to call_named with those evaluated
   arguments, so the compat call_named layers above still see
   every non-taken fft/ifft call. Taken calls skip those
   layers: neither compat1104's sparse guard nor compat1109's
   wrapped names include fft/ifft, and the shadow check here
   is the core's own, so nothing they would have done is
   lost.

Taken form: requested outputs one; one to three arguments,
no string argument (the ifft symflag delegates); first
argument an exact 2-D ndarray of float64/complex128 (single
float32/complex64 widens to double for the transform and
narrows back, as the general path plus the single-preserving
boundary do), non-empty, padded size under 2048 (below the
general path's real-input rfft threshold, so the direct c2c
result is bit-identical to the scipy.fft call the general
path makes); optional n an exact scalar ndarray of
numeric/logical dtype holding a non-negative integer (0 and
[] keep the general path's empty/default answers, replicated
here) and optional dim an exact scalar positive integer 1 or
2 (or [] for the default first-non-singleton dimension).
Padding/truncation copies into a zero array exactly as
_fft_pad does. fft then snaps inline with the established
component-max formula; ifft divides by n and finishes with
the general path's real-output test, reusing one abs pass
for both maxima and, on the complex branch, the snap mask,
and the already-known real maximum as _fft_real's scale.
Non-finite ifft results delegate whole before any answer is
returned, so the conjugate-symmetry fallback and its exact
Inf/NaN behaviour stay the predecessor's.

Delegated whole, so the exact result or error stands: every
other shape/dtype/argument form (ND, empty, int, logical,
char, cell, sparse, GPU, object), n or dim that is not a
plain non-negative/positive integer scalar, dim past 2, a
string argument, wrong argument count, requested outputs
other than one, any shadowing of the name, and any failure
of the lazy c2c probe (private scipy API, probed on first
use against two known DFTs exactly as ext_speed_fft1024
does; cold start untouched).

TARAZ_NO_SPEED1116=1 disables the patch entirely. The
captured predecessors and the seated wrappers are exposed as
mr._speed1116_originals / mr._speed1116_patched so
fuzz/bench1116.py can interleave pre/post arms in one process
by swapping the four methods on the class; the pre arm is
then exactly the behaviour before this step, compat guards
included. The durable fix belongs in mr.py's own dispatch
(one shadow check per call, not two) and in the snap scan,
which remains a product decision; this module then becomes
a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

_DIRS_CACHE = {}


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1116") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._call_named, "_speed1116", False):
        return {}
    prev_call = interp._call_named
    prev_find = interp._find_plain_cached
    prev_dirs = interp._search_dirs
    prev_eval_call = interp.eval_call
    ORIGINALS.update({"_call_named": prev_call,
                      "_find_plain_cached": prev_find,
                      "_search_dirs": prev_dirs,
                      "eval_call": prev_eval_call})

    _getcwd = os.getcwd
    _stat = os.stat
    _join = os.path.join
    _normpath = os.path.normpath
    _isabs = os.path.isabs

    def _dirs(self):
        cwd = _getcwd()
        key = (cwd, tuple(self._path))
        hit = _DIRS_CACHE.get(key)
        if hit is not None:
            return hit
        first = _normpath(cwd)
        dirs = [first]
        seen = {first}
        for p in self._path:
            ap = _normpath(p) if _isabs(p) \
                else _normpath(_join(cwd, p))
            if ap not in seen:
                seen.add(ap)
                dirs.append(ap)
        dirs = tuple(dirs)
        if len(_DIRS_CACHE) > 128:
            _DIRS_CACHE.clear()
        _DIRS_CACHE[key] = dirs
        return dirs

    def search_dirs(self):
        return list(_dirs(self))

    def find_plain_cached(self, name):
        dirs = _dirs(self)
        key = (name, dirs)
        try:
            stamps = tuple(_stat(d).st_mtime_ns for d in dirs)
        except OSError:
            return self._find_file(name)
        hit = self._lookup_cache.get(key)
        if hit is not None and hit[0] == stamps:
            return hit[1]
        found = self._find_file(name)
        self._lookup_cache[key] = (stamps, found)
        return found

    _c2c = [None]  # None = unprobed, False = unavailable

    def _probe_c2c():
        try:
            from scipy.fft._pocketfft import pypocketfft
            c2c = pypocketfft.c2c
            ones = c2c(np.array([[1.0, 0.0, 0.0, 0.0]]), (1,),
                       True, 0)
            pair = c2c(np.array([[1j, 0j]]), (1,), True, 0)
            if not (np.array_equal(ones, np.ones((1, 4),
                                                 dtype=complex))
                    and np.array_equal(pair,
                                       np.array([[1j, 1j]]))):
                return False
            return c2c
        except Exception:
            return False

    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _c128 = np.dtype(np.complex128)
    _f32 = np.dtype(np.float32)
    _c64 = np.dtype(np.complex64)
    _abs = np.abs
    _inf = float("inf")
    _vf = np.float64

    def _shadowed(self, name):
        # The core _call_named resolution order; the import
        # step is skipped only when nothing could resolve.
        frames = self._frames
        if frames:
            if self._find_nested(name) is not None:
                return True
            frame = frames[-1]
            if frame.get("locals", {}).get(name) is not None:
                return True
        if name in self.classes:
            return True
        if frames:
            cur = self._current_class()
            if cur is not None and name in cur.methods \
                    and cur.methods[name].static:
                return True
        if name in self.functions:
            return True
        if frames:
            frame = frames[-1]
            imports = frame.get("imports") or {}
            wildcards = frame.get("import_wildcards") or ()
            package = frame.get("package")
            if package is None:
                cls = frame.get("class_ctx")
                package = cls.package if cls is not None \
                    else None
        else:
            imports = self._imports
            wildcards = self._import_wildcards
            package = None
        if name in imports or wildcards or package:
            return True
        return self._find_plain_cached(name) is not None

    def _scalar_int(v, minimum):
        # Exact scalar ndarray holding an integer >= minimum,
        # else None (delegate: the general path's result or
        # error stands). [] is the caller's absent case.
        if type(v) is not _nd or v.size != 1 \
                or v.dtype.kind not in "fiub":
            return None
        x = float(v.ravel()[0])
        if x != x or x == _inf or x == -_inf or x < minimum \
                or x != int(x):
            return None
        return int(x)

    def _transform(name, arr, n, dim):
        # arr: exact 2-D float64/complex128/float32/complex64,
        # non-empty; n: None (absent/[]) or int >= 0; dim:
        # None (default) or 0/1. Returns the finished array, or
        # None to delegate (c2c unavailable, non-finite ifft).
        single = arr.dtype is _f32 or arr.dtype is _c64
        rows, cols = arr.shape
        if dim is None:
            # _first_nonsingleton: scalar 1x1 transforms on dim 1
            dim = 1 if rows == 1 and cols != 1 else 0
        if n is None:
            n = rows if dim == 0 else cols
        shape = (n, cols) if dim == 0 else (rows, n)
        if n == 0:
            out = np.zeros(shape, dtype=complex)
            return out.astype(np.complex64) if single else out
        if shape[0] * shape[1] >= 2048:
            return None
        c2c = _c2c[0]
        if c2c is None:
            c2c = _c2c[0] = _probe_c2c()
        if not c2c:
            return None
        if single:
            work = arr.astype(complex if arr.dtype is _c64
                              else float)
        else:
            work = arr
        if shape != work.shape:
            padded = np.zeros(
                shape,
                dtype=complex if work.dtype is _c128 else float)
            sr = min(rows, shape[0])
            sc = min(cols, shape[1])
            padded[:sr, :sc] = work[:sr, :sc]
            work = padded
        z = c2c(work, (dim,), name == "fft", 0)
        if name == "fft":
            v = z.view(_vf)
            av = _abs(v)
            m = av.max()
            if 0.0 < m < _inf:
                v[av <= 1e-12 * m] = 0.0
            else:
                v[v == 0.0] = 0.0
            out = z
        else:
            with np.errstate(invalid="ignore", over="ignore"):
                z /= n
            v = z.view(_vf)
            av = _abs(v)
            # av is (rows, 2*cols) C-contiguous; column pairs
            # are the real/imaginary parts of each entry.
            pairs = av.reshape(-1, 2)
            real_max = float(pairs[:, 0].max())
            imag_max = float(pairs[:, 1].max())
            if real_max != real_max or imag_max != imag_max \
                    or real_max == _inf or imag_max == _inf:
                return None  # predecessor's Inf/NaN fallback
            comp = real_max if real_max > imag_max else imag_max
            if imag_max <= 1e-12 * (comp if comp > 1.0 else 1.0):
                # _fft_real, with real_max as its scale.
                real = np.array(z.real, dtype=float)
                if real_max:
                    np.copyto(
                        real, 0.0,
                        where=av[:, 0::2] <= 1e-12 * real_max)
                out = real
            else:
                m = comp
                if 0.0 < m < _inf:
                    v[av <= 1e-12 * m] = 0.0
                else:
                    v[v == 0.0] = 0.0
                out = z
        if single:
            with np.errstate(over="ignore", invalid="ignore"):
                out = out.astype(
                    np.complex64 if out.dtype is _c128
                    else np.float32)
        return out

    def _try_taken(self, name, args):
        # The taken fft/ifft answer, or None to delegate whole.
        if not 1 <= len(args) <= 3:
            return None
        arr = args[0]
        if type(arr) is not _nd or arr.ndim != 2 \
                or arr.size == 0 or arr.dtype not in (
                    _f64, _c128, _f32, _c64):
            return None
        n = None
        dim = None
        if len(args) >= 2:
            if type(args[1]) is _nd and args[1].size == 0:
                pass
            else:
                n = _scalar_int(args[1], 0)
                if n is None:
                    return None
        if len(args) == 3:
            if type(args[2]) is _nd and args[2].size == 0:
                pass
            else:
                d = _scalar_int(args[2], 1)
                if d is None or d > 2:
                    return None
                dim = d - 1
        if _shadowed(self, name):
            return None
        return _transform(name, arr, n, dim)

    def call_named(self, name, args, requested=1):
        if name != "fft" and name != "ifft":
            return prev_call(self, name, args, requested)
        if requested != 1 or self._nout_stack[-1] > 1:
            return prev_call(self, name, args, requested)
        out = _try_taken(self, name, args)
        if out is None:
            return prev_call(self, name, args, requested)
        return out

    def eval_call(self, name, argnodes):
        if name != "fft" and name != "ifft":
            return prev_eval_call(self, name, argnodes)
        if name in self.env or self._nout_stack[-1] != 1 \
                or self._profile_on:
            return prev_eval_call(self, name, argnodes)
        args = self._eval_args(argnodes)
        out = _try_taken(self, name, args)
        if out is None:
            return self.call_named(name, args, 1)
        return out

    call_named._speed1116 = True
    find_plain_cached._speed1116 = True
    search_dirs._speed1116 = True
    eval_call._speed1116 = True
    PATCHED.update({"_call_named": call_named,
                    "_find_plain_cached": find_plain_cached,
                    "_search_dirs": search_dirs,
                    "eval_call": eval_call})
    interp._call_named = call_named
    interp._find_plain_cached = find_plain_cached
    interp._search_dirs = search_dirs
    interp.eval_call = eval_call
    _mr._speed1116_originals = ORIGINALS
    _mr._speed1116_patched = PATCHED
    return {}
