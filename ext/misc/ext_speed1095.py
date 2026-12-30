"""Step 1095 (speed lane): shape/type query builtins in loops.

Loop-form map measured this step (CPU, one run each on a
loaded machine, parse/setup outside the timed run): the
forms the hot-loop JIT covers are fast -- indexed
accumulation s=s+a(i) over 1M 0.125 s, counter 0.062 s,
indexed write 0.143 s, sqrt call 0.139 s, if body 0.213 s,
nested 1000x1000 0.110 s. The slowest common form without
a fast path is a non-JIT builtin call in the body:
s=s+length(a) over 200k took 26.8 s (134 us/iteration),
ahead of complex accumulation (19.0 s/1M), array-append
growth a=[a i] (16.4 s/200k, quadratic), struct-array
field read st(i).x (8.5 s/200k) and int32 accumulation
(8.2 s/1M). Profile of the length loop: the cost is not
the loop or the answer but the wrapper chain the call
walks -- length/size/isempty/numel/ndims/isvector/
isnumeric/isreal/class/isa/isobject have been overridden
by many ext_compat modules, each layer capturing its
predecessor as a lazy placeholder, so every call re-walks
~9 layers (each re-resolving its predecessor through
_load_ext_module) before the core answer. Direct builtin
costs measured this step, us/call on a 1x10 double:
class 566, isa 601, isobject 404, size 133, length 107,
isempty 92, numel 37, isvector 23, ndims 22, isnumeric
18, isreal 12 -- for answers that are a pure function of
the argument's shape and dtype. (Cheap queries --
ischar/islogical/iscell/isstruct/isstring/issparse
~0.7 us, isscalar/isrow/iscolumn/ismatrix ~4.7 us -- are
not taken; there is nothing to win.)

This module patches one Interpreter method (the
ext_speed1058/1063/1074/1079/1084 precedent; mr.py itself
is not touched, Lane 1 owns it this run): _call_named is
wrapped so a query call above whose answer is provably
the general path's is answered directly, and everything
else delegates whole to the captured predecessor. The
wrapper replicates _call_named's own shadowing checks
(nested function, frame locals, class, current-class
static method, user function, import, plain file on the
path -- the ClassObject method case cannot arise, the
taken argument is an exact ndarray or exact str), so a
user length/size/class/... still wins exactly as before;
only a call that would reach the builtin is taken. The
plain-file check stats the search folders on every taken
call, exactly as the general path does, so a length.m
appearing mid-loop still takes effect on the next
iteration; that stat is the floor of the post cost.

Taken, with the general path's semantics kept exact
(probed this step over shapes 1x1/1x10/10x1/3x4/0x0/0x3/
3x0/1x0/0x1/2x3x4/1x1x5/5x1x1/1-D/0-D and dtypes
double/single/complex/int/uint/logical/char, and pinned
by tests/core/test_speed1095.py against the predecessor):
exactly one exact-ndarray (dtype float64/float32/
complex128/complex64/int8..64/uint8..64/bool) or exact
str argument, requested outputs one. The shape is
normalised as the general path normalises it (pad to two
dims, trim trailing singleton dims past two); length is
0 when any dim is 0, else the largest dim (the general
path's answer for 0x3 is 0, kept); isvector needs a
non-empty 2-D shape with a singleton side; isrow/iscolumn
are the 2-D singleton-row/column tests (1x0 is a row,
0x1 a column, '' a row); class maps dtype to the MATLAB
name (complex128 -> 'double', bool -> 'logical', str ->
'char'). size also takes a second argument that is an
exact scalar ndarray of numeric/logical dtype holding a
positive integer dim (a dim past the shape answers 1);
isa takes a second exact str and answers class equality
plus the 'numeric'/'float'/'integer' categories, false
for every other class name on these argument types.

Delegated whole to the predecessor, so its exact result
or error stands: wrong argument count (length(a,a)
ignores its second argument in the general path and must
keep doing so there), requested outputs other than one,
cell/struct/string-array/sparse/GPU/datetime/object or
any non-exact-ndarray/str input, float16/object/other
dtypes, a size dim that is not a positive-integer scalar
(size(a,0), size(a,2.5), size(a,[1 2]) and size(a,'1')
keep the general path's result or error), a non-str isa
class argument, and any shadowing of the name.

TARAZ_NO_SPEED1095=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed
as mr._speed1095_originals / mr._speed1095_patched so
fuzz/bench1095.py can interleave pre/post arms in one
process by swapping the one method on the class. The
durable fix belongs in the wrapper chains themselves
(collapsing the per-call predecessor re-resolution in
mr.py's lazy registry, or the compat layers answering
plain arrays before delegating); this module then becomes
a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

_ONE_ARG = frozenset((
    "length", "numel", "isempty", "ndims", "isvector",
    "isnumeric", "isreal", "class", "isobject"))
_CLASS_OF_DTYPE = {
    "float64": "double", "float32": "single",
    "complex128": "double", "complex64": "single",
    "int8": "int8", "int16": "int16", "int32": "int32",
    "int64": "int64", "uint8": "uint8", "uint16": "uint16",
    "uint32": "uint32", "uint64": "uint64", "bool": "logical",
}


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1095") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._call_named, "_speed1095", False):
        return {}
    prev_call = interp._call_named
    ORIGINALS.update({"_call_named": prev_call})

    def _shadowed(self, name):
        # _call_named's own resolution order, minus the
        # ClassObject method case (exact ndarray/str arg).
        if self._find_nested(name) is not None:
            return True
        if self._frames:
            if self._frames[-1].get("locals", {}).get(
                    name) is not None:
                return True
            cur = self._current_class()
            if cur is not None and name in cur.methods \
                    and cur.methods[name].static:
                return True
        if name in self.classes or name in self.functions:
            return True
        if self._resolve_import(name) is not None:
            return True
        return self._find_plain_cached(name) is not None

    def _shape(v):
        if type(v) is str:
            return (1, len(v))
        shape = v.shape
        if len(shape) < 2:
            shape = shape + (1,) * (2 - len(shape))
        while len(shape) > 2 and shape[-1] == 1:
            shape = shape[:-1]
        return shape

    def _kind(v):
        # dtype kind letter, or None to delegate: only the
        # dtypes whose class name is mapped above are taken.
        if type(v) is str:
            return "char"
        if v.dtype.name not in _CLASS_OF_DTYPE:
            return None
        return v.dtype.kind

    def _num(x):
        return np.array([[float(x)]])

    def _log(x):
        return np.array([[bool(x)]])

    def _answer(name, v, kind, shape):
        if name == "length":
            return _num(0 if 0 in shape else max(shape))
        if name == "numel":
            n = 1
            for d in shape:
                n *= d
            return _num(n)
        if name == "isempty":
            return _log(0 in shape)
        if name == "ndims":
            return _num(len(shape))
        if name == "isvector":
            return _log(len(shape) == 2 and 0 not in shape
                        and (shape[0] == 1 or shape[1] == 1))
        if name == "isnumeric":
            return _log(kind in "fciu")
        if name == "isreal":
            return _log(kind != "c")
        if name == "class":
            return "char" if kind == "char" else \
                _CLASS_OF_DTYPE[v.dtype.name]
        return _log(False)  # isobject

    def call_named(self, name, args, requested=1):
        if requested != 1 or self._nout_stack[-1] > 1 \
                or not args:
            return prev_call(self, name, args, requested)
        v = args[0]
        if type(v) is not np.ndarray and type(v) is not str:
            return prev_call(self, name, args, requested)
        if name in _ONE_ARG:
            if len(args) != 1:
                return prev_call(self, name, args, requested)
        elif name == "size":
            if len(args) > 2:
                return prev_call(self, name, args, requested)
        elif name == "isa":
            if len(args) != 2 or type(args[1]) is not str:
                return prev_call(self, name, args, requested)
        else:
            return prev_call(self, name, args, requested)
        kind = _kind(v)
        if kind is None or _shadowed(self, name):
            return prev_call(self, name, args, requested)
        shape = _shape(v)
        if name == "size":
            if len(args) == 1:
                return np.array(
                    [[float(d) for d in shape]])
            dim = args[1]
            if type(dim) is not np.ndarray or dim.size != 1 \
                    or dim.dtype.kind not in "fiub":
                return prev_call(self, name, args, requested)
            d = float(dim.ravel()[0])
            if d != d or d in (float("inf"), float("-inf")) \
                    or d < 1 or d != int(d):
                return prev_call(self, name, args, requested)
            d = int(d)
            return _num(shape[d - 1] if d <= len(shape) else 1)
        if name == "isa":
            cls = args[1]
            own = "char" if kind == "char" else \
                _CLASS_OF_DTYPE[v.dtype.name]
            return _log(
                cls == own
                or (cls == "numeric" and kind in "fciu")
                or (cls == "float" and kind in "fc")
                or (cls == "integer" and kind in "iu"))
        return _answer(name, v, kind, shape)

    call_named._speed1095 = True
    PATCHED.update({"_call_named": call_named})
    interp._call_named = call_named
    _mr._speed1095_originals = ORIGINALS
    _mr._speed1095_patched = PATCHED
    return {}
