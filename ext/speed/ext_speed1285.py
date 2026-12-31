"""Step 1285 (speed lane): unary complex-part dispatch.

The assigned gap was FFT n=16 in a loop, 4.58x NumPy at
step 1282. Re-measured this step (interleaved medians,
process_time, load ~2.1-2.7; Julia and Octave absent this
boot, not measured): NumPy fft 2.27 us/call, Taraz loop
11.57 us/call (5.10x), A/A arm 11.54. That gap cannot be
closed further from ext without a behaviour change, by
measurement: step 1206 already intercepts the statement,
and the remainder decomposes as pocketfft c2c 1.69 us,
the tiny-component snap 5.5-5.7 us (four NumPy passes;
pure-Python scan, preallocated buffers, putmask and
copyto variants all measured equal or worse this step),
the fft.m shadow access 1.15 us (re-tested per call by
contract, pinned by tests/aot/test_aot1206.py), and
gate/loop/assign the rest. Removing the snap changes
stored values and caching the shadow check breaks the
pinned contract; both are product decisions, not taken
here. See notes/speed/speed1285-fa.md.

The next measured hot dispatch closable in ext is the
general builtin call: at n=16 in a loop, abs(x) 42.5 us,
real(x) 35.2, imag(x) 35.1, conj(x) 34.1 (same script,
medians; fft(x) 11.9 for scale), against ~1-2 us of
actual NumPy work. This module seats one _exec
replacement above step 1206's (load order by basename;
compat _exec wrappers still run first) taking exactly
the narrow form step 1206 takes for fft: a top-level
assign whose right side is name(var), name one of
abs/real/imag/conj, one plain variable argument holding
an exact 2-D float64/complex128 ndarray. The shadow
order is 1206's: env, functions, classes, imports, then
<name>.m existence in the current folder and each _path
entry, re-tested on every call so a shadowing .m file
appearing mid-loop takes effect on the next call exactly
as before. Anything wider -- inside a function frame,
profile on, echo pending, imports present, extra
arguments, single/integer/logical/char/sparse/struct
input, a shadowed name -- delegates whole to the
captured predecessor, so the exact result or error
stands.

The answers are core's verbatim for this input class:
abs is np.abs(as_array(x)) with as_array the identity on
a non-bool ndarray; real/imag are np.real/np.imag then
astype(float), a fresh copy, replicated as .real.copy()
/ .imag.copy() for complex and copy / zeros for real
(never an alias of the input, matching astype);
conj is np.conj. No domain promotion and no floating
warning can arise for these four on float64/complex128,
unlike the elementary family. Output is bit-identical
to the pre-step statement on every taken form (guard in
tests/speed/test_speed1285.py, bench fuzz/bench1285.py).

Honesty constraint: this deletes dispatch layers, it
does not defer or approximate the call. The durable fix
belongs in core dispatch; this module then becomes a
no-op and can be deleted. mr.py is untouched this step.

Maintenance constraint, same class as steps 1136-1272:
if core _exec's assign branch or the abs/real/imag/conj
builtins grow a new effect on this form, this layer must
be re-audited, because it replicates that result.
TARAZ_NO_SPEED1285=1 disables the patch entirely. The
captured predecessor and seated wrapper are exposed as
mr._speed1285_originals / mr._speed1285_patched, and
mr._speed1285_enabled is a one-element flag list:
clearing it makes the wrapper delegate whole, which is
how fuzz/bench1285.py interleaves pre/post arms in one
process (the pre arm is the full current stack, plus one
flag check).
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]

_NAMES = frozenset(("abs", "real", "imag", "conj"))


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1285") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1285", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _c128 = np.dtype(np.complex128)
    _abs = np.abs
    _conj = np.conj
    _zeros = np.zeros

    def exec_unary(self, st):
        if not ENABLED[0] or st[0] != "assign":
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call" or rhs[1] not in _NAMES:
            return prev_exec(self, st)
        name = rhs[1]
        argnodes = rhs[2]
        if len(argnodes) != 1 or argnodes[0][0] != "var" \
                or argnodes[0][1] == "end" \
                or self._frames or self._profile_on \
                or (self._echo_results and st[-1] is not True):
            return prev_exec(self, st)
        env = self.env
        var = argnodes[0][1]
        if name in env or var not in env \
                or name in self.functions \
                or name in self.classes \
                or self._imports or self._import_wildcards \
                or _access(name + ".m", _F_OK) \
                or (self._path and any(
                    _access(_join(entry, name + ".m"), _F_OK)
                    for entry in self._path)):
            return prev_exec(self, st)
        arr = env[var]
        if type(arr) is not _nd or arr.ndim != 2 \
                or (arr.dtype is not _f64
                    and arr.dtype is not _c128):
            return prev_exec(self, st)
        if name == "abs":
            out = _abs(arr)
        elif name == "conj":
            out = _conj(arr)
        elif arr.dtype is _c128:
            out = arr.real.copy() if name == "real" \
                else arr.imag.copy()
        elif name == "real":
            out = arr.copy()
        else:
            out = _zeros(arr.shape)
        target = st[1]
        old = env.get(target)
        if old is None or type(old) is _nd:
            env[target] = out
        else:
            self._set_var(target, out)
        return None

    exec_unary._speed1285 = True
    PATCHED.update({"_exec": exec_unary})
    interp._exec = exec_unary
    _mr._speed1285_originals = ORIGINALS
    _mr._speed1285_patched = PATCHED
    _mr._speed1285_enabled = ENABLED
    return {}
