"""Step 1136 (speed lane): small-fft dispatch, sixth cut.

Step 1121 left the statement y=fft(x); at 15.8/18.2/25.3 us
per call for n=64/256/1024 in this step's re-measure
(interleaved medians, process_time, row sin(1:n), parallel
lanes running; competitor re-measure 2026-12-30c read
20/22/32 us and 7.4x/4.5x/2.3x same-session NumPy). The
honest remainder at n=64: c2c ~2.0, snap ~5.9, the plain-file
shadow check ~3.9 (os.getcwd ~1.0 plus os.stat(".") ~2.3
plus cache bookkeeping, step 1121's leaner form), statement
and argument layers the rest.

This module seats four replacements, registers no new name,
and changes no output bit on any taken path. mr.py is not
touched (lane 1 owns it); load order puts this module after
ext_speed1131 and before the ext_compat guards, so the
captured predecessors are exactly the current behaviour:

1. _find_plain_cached answered by existence, not folder
   stamps: the only file that can shadow a plain name is
   <name>.m in the current folder or a _path folder, so
   os.access(<name>.m, F_OK) in the current folder (relative,
   no getcwd) and os.path.join(entry, <name>.m) per _path
   entry decides; any hit delegates to the core _find_file
   for the exact path and isfile test, so a directory, FIFO
   or broken symlink named fft.m resolves exactly as before.
   No hit anywhere returns None. The freshness contract is
   untouched and in fact direct: every call re-tests
   existence, so an fft.m appearing or vanishing mid-loop
   takes effect on the next call, in the current folder or
   on the path. Measured this step: access('fft.m') ~1.2 us
   against ~5.2 for the seated _find_plain_cached and ~3.9
   for step 1121's internal check. Every builtin call that
   pays the shadow check benefits, not only fft. A name with
   a dot or slash delegates to the captured predecessor.

2. _exec, eval_call and _call_named wrapped with step
   1121's taken logic verbatim (same taken form, same shadow
   order, same delegation), except the shadow check reads
   the seated _find_plain_cached above and the fft snap
   works on the ravelled component view when it is
   C-contiguous (interleaved this step at n=1024: snap
   8.53 us ravelled against 9.93 two-dimensional, bit-equal;
   a non-contiguous view keeps the two-dimensional form, so
   the snap always writes through to the result). Seating
   _exec above ext_speed1131 also skips its cell-form probe
   for a taken fft assign; that probe is side-effect free
   for this form.

Taken form and transform are step 1116/1121's: exact 2-D
float64/complex128 (single widens and narrows back),
non-empty, padded size under 2048, optional integer n and
dim 1/2 or [], direct pocketfft c2c (probed on first use),
component-max snap, ifft real-output finish, non-finite
ifft delegated whole. Everything else delegates whole, so
the exact result or error stands.

TARAZ_NO_SPEED1136=1 disables the patch entirely. The
captured predecessors and the seated wrappers are exposed as
mr._speed1136_originals / mr._speed1136_patched so
fuzz/bench1136.py can interleave pre/post arms in one
process; the pre arm is then exactly the behaviour before
this step, compat guards included. The durable fix still
belongs in mr.py's own dispatch and in the snap scan, which
remains a product decision since step 1012; this module
then becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}



def register(H):
    if os.environ.get("TARAZ_NO_SPEED1136") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1136", False):
        return {}
    prev_exec = interp._exec
    prev_call = interp._call_named
    prev_eval_call = interp.eval_call
    prev_find = interp._find_plain_cached
    ORIGINALS.update({"_exec": prev_exec,
                      "_call_named": prev_call,
                      "eval_call": prev_eval_call,
                      "_find_plain_cached": prev_find})

    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join

    def find_plain_cached(self, name):
        if "." in name or "/" in name:
            return prev_find(self, name)
        rel = name + ".m"
        if _access(rel, _F_OK):
            return self._find_file(name)
        for entry in self._path:
            if _access(_join(entry, rel), _F_OK):
                return self._find_file(name)
        return None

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
        return self._find_plain_cached(name) is not None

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
            if v.flags.c_contiguous:
                v = v.ravel()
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
                if v.flags.c_contiguous:
                    v = v.ravel()
                    av = av.ravel()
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

    exec_stmt_fast._speed1136 = True
    call_named._speed1136 = True
    eval_call._speed1136 = True
    find_plain_cached._speed1136 = True
    PATCHED.update({"_exec": exec_stmt_fast,
                    "_call_named": call_named,
                    "eval_call": eval_call,
                    "_find_plain_cached": find_plain_cached})
    interp._exec = exec_stmt_fast
    interp._call_named = call_named
    interp.eval_call = eval_call
    interp._find_plain_cached = find_plain_cached
    _mr._speed1136_originals = ORIGINALS
    _mr._speed1136_patched = PATCHED
    return {}
