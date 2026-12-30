"""Step 1121 (speed lane): small-fft dispatch, fifth cut.

Step 1116 left the statement y=fft(x); at 20.64/22.59/30.85 us
for n=64/256/1024 (7.7x/4.6x/2.2x same-session NumPy), with the
honest remainder named: snap ~6 us, one plain-file shadow check
~3.7, statement/argument evaluation layers ~8, c2c ~2.1.
Re-measured this step before any change (fuzz/bench1116.py,
same script): post-1116 seats 20.57/22.73/31.02 us, NumPy
2.69/5.00/14.17, control y=x; ratio 1.01x. Component profile
(interleaved medians, process_time, n=64 row sin(1:n)):
statement 19.50, eval_call 15.79, _call_named 14.14,
call_named (compat guard above) 20.81, _find_plain_cached
5.11 of which os.getcwd 1.10 and os.stat(cwd) 2.78 (stat(".")
2.34), _eval_args 1.45, c2c 2.03, c2c+snap 7.96. Snap
variants measured and rejected: scratch buffers + copyto
8.59, multiply-mask 8.85 (and not bit-equal: -0.0 survives),
copyto with fresh mask 8.34, putmask 8.29, a Python list loop
33.77 -- the step-1116 snap formulation stands.

This module seats three replacements, registers no new name,
and changes no output bit on any taken path. mr.py is not
touched (the compat lane owns it this run); load order puts
this module after ext_speed1116 and before the ext_compat
guards, so the captured predecessors are exactly the
post-1116 behaviour:

1. _exec wrapped (the ext_speed1074 _exec_for precedent) so
   the common statement form target = fft(args); is answered
   in one layer instead of _exec -> _simple_scalar_value ->
   eval_child -> eval -> eval_call -> _eval_args. Taken only
   when the statement is a plain assign whose right side is
   an fft/ifft call of one to three arguments, every argument
   node is a plain variable already in the environment (not
   'end') or a numeric literal -- both pure reads, so a form
   the taken check then refuses delegates whole to the
   captured predecessor with nothing evaluated twice and no
   side effect spent -- the name is not held in the
   environment, the profiler is off, and no result echo would
   fire (echo on and no ';' delegates). The assignment store
   is env[target] = out exactly as _set_var stores, except
   that overwriting a non-ndarray old value goes through
   _set_var itself, so onCleanup/handle destruction on
   overwrite is the core's own; an ndarray or absent old value
   is never a destruction candidate (_candidate_ids). Scope
   write-through (shared nested variables, global/persistent
   links) is env.__setitem__ in both paths, unchanged.
   _exec_body above still runs its debug/echo checks and its
   own _simple_scalar_value probe before this layer, exactly
   as before; error wrapping stays _exec_body's.

2. eval_call and _call_named wrapped with the same taken
   logic as step 1116 (same taken form, same shadow order,
   same delegation: a non-taken fft/ifft with evaluated
   arguments goes to call_named so the compat layers above
   still see it), but with a leaner plain-file shadow check:
   the (cwd, path) -> dirs tuple is cached in a module dict
   (the empty-path common case keys on (cwd, ())), the first
   search folder -- always the cwd -- is stat'ed as "." (the
   same mtime_ns stamp, no path walk), a single-folder stamp
   tuple is built without a generator, and the interpreter's
   own _lookup_cache is read and written with the core's key
   (name, dirs) and stamp tuple, so entries stay coherent
   with the core and step-1116 layers. The freshness contract
   is untouched: every call still stats every search folder,
   so an fft.m appearing mid-loop takes effect on the next
   call, and a stat failure still falls back to _find_file.

Taken form and transform are step 1116's verbatim: exact 2-D
float64/complex128 (single widens and narrows back),
non-empty, padded size under 2048, optional integer n and
dim 1/2 or [], direct pocketfft c2c (probed on first use),
component-max snap, ifft real-output finish, non-finite ifft
delegated whole. Everything else delegates whole, so the
exact result or error stands.

TARAZ_NO_SPEED1121=1 disables the patch entirely. The
captured predecessors and the seated wrappers are exposed as
mr._speed1121_originals / mr._speed1121_patched so
fuzz/bench1121.py can interleave pre/post arms in one process;
the pre arm is then exactly the post-1116 behaviour, compat
guards included. The durable fix still belongs in mr.py's own
dispatch (one shadow check per call, not two, and a statement
fast path in _exec_body); this module then becomes a no-op
and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

_DIRS_CACHE = {}


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1121") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1121", False):
        return {}
    prev_exec = interp._exec
    prev_call = interp._call_named
    prev_eval_call = interp.eval_call
    ORIGINALS.update({"_exec": prev_exec,
                      "_call_named": prev_call,
                      "eval_call": prev_eval_call})

    _getcwd = os.getcwd
    _stat = os.stat
    _join = os.path.join
    _normpath = os.path.normpath
    _isabs = os.path.isabs

    def _find_plain(self, name):
        cwd = _getcwd()
        path = self._path
        key = (cwd, tuple(path)) if path else (cwd, ())
        dirs = _DIRS_CACHE.get(key)
        if dirs is None:
            first = _normpath(cwd)
            built = [first]
            seen = {first}
            for p in path:
                ap = _normpath(p) if _isabs(p) \
                    else _normpath(_join(cwd, p))
                if ap not in seen:
                    seen.add(ap)
                    built.append(ap)
            dirs = tuple(built)
            if len(_DIRS_CACHE) > 128:
                _DIRS_CACHE.clear()
            _DIRS_CACHE[key] = dirs
        try:
            if len(dirs) == 1:
                stamps = (_stat(".").st_mtime_ns,)
            else:
                stamps = (_stat(".").st_mtime_ns,) + tuple(
                    _stat(d).st_mtime_ns for d in dirs[1:])
        except OSError:
            return self._find_file(name)
        cache_key = (name, dirs)
        hit = self._lookup_cache.get(cache_key)
        if hit is not None and hit[0] == stamps:
            return hit[1]
        found = self._find_file(name)
        self._lookup_cache[cache_key] = (stamps, found)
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
        # The core _call_named resolution order, as in 1116.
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
        return _find_plain(self, name) is not None

    def _scalar_int(v, minimum):
        if type(v) is not _nd or v.size != 1 \
                or v.dtype.kind not in "fiub":
            return None
        x = float(v.ravel()[0])
        if x != x or x == _inf or x == -_inf or x < minimum \
                or x != int(x):
            return None
        return int(x)

    def _transform(name, arr, n, dim):
        # Step 1116's transform verbatim.
        single = arr.dtype is _f32 or arr.dtype is _c64
        rows, cols = arr.shape
        if dim is None:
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
            pairs = av.reshape(-1, 2)
            real_max = float(pairs[:, 0].max())
            imag_max = float(pairs[:, 1].max())
            if real_max != real_max or imag_max != imag_max \
                    or real_max == _inf or imag_max == _inf:
                return None
            comp = real_max if real_max > imag_max else imag_max
            if imag_max <= 1e-12 * (comp if comp > 1.0 else 1.0):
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

    def exec_stmt_fast(self, st):
        # _exec replacement: one-layer assign = fft/ifft form.
        if st[0] != "assign":
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call":
            return prev_exec(self, st)
        name = rhs[1]
        if name != "fft" and name != "ifft":
            return prev_exec(self, st)
        if name in self.env or self._profile_on \
                or (self._echo_results and st[-1] is not True):
            return prev_exec(self, st)
        argnodes = rhs[2]
        if not 1 <= len(argnodes) <= 3:
            return prev_exec(self, st)
        env = self.env
        args = []
        for node in argnodes:
            kind = node[0]
            if kind == "var":
                var = node[1]
                if var == "end" or var not in env:
                    return prev_exec(self, st)
                value = env[var]
                if type(value) is _nd and value.size == 1 \
                        and value.dtype.kind in "fibu":
                    # _eval_arg scalarises a 1x1 numeric/logical
                    # variable to a double (or logical) scalar
                    # before the call, so fft(single scalar)
                    # answers in double; replicate exactly.
                    if value.dtype.kind == "b":
                        scalar = np.empty((1, 1), dtype=bool)
                        scalar[0, 0] = bool(value.item())
                    else:
                        scalar = np.empty((1, 1))
                        scalar[0, 0] = value.item()
                    value = scalar
                args.append(value)
            elif kind == "num" and type(node[1]) in (float, int):
                scalar = np.empty((1, 1))
                scalar[0, 0] = node[1]
                args.append(scalar)
            else:
                return prev_exec(self, st)
        out = _try_taken(self, name, args)
        if out is None:
            return prev_exec(self, st)
        target = st[1]
        old = env.get(target)
        if old is None or type(old) is _nd:
            env[target] = out
        else:
            self._set_var(target, out)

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

    exec_stmt_fast._speed1121 = True
    call_named._speed1121 = True
    eval_call._speed1121 = True
    PATCHED.update({"_exec": exec_stmt_fast,
                    "_call_named": call_named,
                    "eval_call": eval_call})
    interp._exec = exec_stmt_fast
    interp._call_named = call_named
    interp.eval_call = eval_call
    _mr._speed1121_originals = ORIGINALS
    _mr._speed1121_patched = PATCHED
    return {}
