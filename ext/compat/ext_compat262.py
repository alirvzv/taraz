"""Plan-2 step 262 (Lane 2 coordinator fix): sparse defects.

Closes classes D1-D8, D10, D12 and D13 catalogued in
ext_fuzz262.py (seeded differential fuzz fuzz262_scratch.py,
seeds 262262/2718/42: 2,668 mismatches / 13,080 cases before
this module) by overriding the defective names; every
override delegates to the captured original for the forms
the fuzz proved exact, so no exact behaviour is
reimplemented.  Witnesses are the MathWorks reference
contracts:

- D1 sparse: v and/or one of i, j may be scalar and expands
  to the common length (including expansion against an
  empty partner, giving an empty triplet).
- D2 find(X, 0) / find(X, 0, 'last') return empty 0-by-1
  outputs instead of erroring.
- D3 spdiags build/replace with duplicate offsets: the
  columns for one offset sum onto that diagonal (built by
  delegating each single-offset column to the original and
  adding, so alignment stays the original's).
- D4 spdiags with a logical B builds a sparse logical
  matrix (replace keeps the class of A, assignment-style).
- D5 spdiags build/replace with an offset that has no
  diagonal in the m-by-n matrix contributes nothing.
- D6 speye documented forms: speye() (sparse scalar 1),
  speye(sz), negative sizes treated as 0, and the typename
  form speye(..., 'logical'/'double').
- D7 sparse(m, n, typename) and negative sizes treated as 0
  (also empty-triplet sparse(i, j, v, m, n) with a negative
  size).
- D8 xor preserves sparse storage when either operand is
  sparse, like & and |.
- D10 bandwidth(A) matrix forms: [lower, upper] =
  bandwidth(A) and bandwidth(A, 'lower'/'upper'); the
  single-output matrix form and the control-system form
  delegate to the original.
- D12 unary/columnwise storage propagation: sort, cumsum,
  diff, isnan, double, mean, prod, any and all on a sparse
  matrix return sparse (values delegate; sort's index output
  stays full).
- D13 find [i, j, v] on a complex matrix returns the complex
  values (i, j delegate; v is read back from X).

Left catalogued, not faked: D9 (sparse A\\b singular square
warning/Inf-NaN semantics and the empty system) is the
mldivide operator, not an overridable builtin name, and
D11's remaining names (etreeplot, gplot, treeplot) are
display-only plot functions with no exact headless contract.
"""
import copy
import warnings


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    text_of = H["text_of"]
    SparseArray = H["SparseArray"]
    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def shim(it, nout):
        c = copy.copy(it)
        c._nout_stack = [nout]
        return c

    def nout_of(it):
        stack = getattr(it, "_nout_stack", [1])
        return stack[-1] if stack else 1

    def raw(v):
        """ndarray view preserving bool/complex, or None."""
        if isinstance(v, SparseArray):
            return v.full()
        if isinstance(v, np.ndarray):
            return v
        return None

    def scalar_num(v):
        A = raw(v)
        if A is None or A.size != 1 or A.dtype == bool \
                or np.iscomplexobj(A):
            return None
        return float(A.ravel()[0])

    def typename_of(v):
        t = text_of(v)
        if t is None:
            return None
        t = t.strip().lower()
        return t if t in ("logical", "double") else False

    def size_of(name, v):
        """A size argument: negative treated as 0 (MathWorks),
        fractional truncated like the originals."""
        x = scalar_num(v)
        if x is None:
            err(name, "اندازه اسکالر عددی است")
        return max(0, int(x))

    # ---------------------------------------------------------- D1/D7 sparse
    def sparse(it, a):
        a = list(a)
        # sparse(m, n, typename) / sparse(m, n) with a negative size
        if len(a) in (2, 3) and text_of(a[-1]) is not None \
                or len(a) == 2:
            m = scalar_num(a[0]) if a else None
            n = scalar_num(a[1]) if len(a) >= 2 else None
            if m is not None and n is not None:
                if len(a) == 3:
                    tn = typename_of(a[2])
                    if tn is None:
                        return ORIG["sparse"](it, a)
                    if tn is False:
                        err("sparse",
                            "typename برابر 'logical' یا "
                            "'double' است")
                    dtype = bool if tn == "logical" else float
                    return SparseArray(np.zeros(
                        (size_of("sparse", a[0]),
                         size_of("sparse", a[1])), dtype))
                if m < 0 or n < 0:
                    return SparseArray(np.zeros(
                        (size_of("sparse", a[0]),
                         size_of("sparse", a[1]))))
                return ORIG["sparse"](it, a)
            if len(a) == 3:
                return ORIG["sparse"](it, a)
        if len(a) >= 3:
            parts = [raw(x) for x in a[:3]]
            if all(p is not None for p in parts):
                lens = [p.size for p in parts]
                big = max(lens)
                if big == 1 and min(lens) == 0:
                    # scalar against empty partners expands
                    # to empty: an empty triplet
                    a = [np.empty((0, 1), dtype=p.dtype)
                         if p.size == 1 else a[k]
                         for k, p in enumerate(parts)] + a[3:]
                    if len(a) >= 5:
                        m, n = scalar_num(a[3]), scalar_num(a[4])
                        if m is not None and n is not None \
                                and (m < 0 or n < 0):
                            dtype = bool \
                                if parts[2].dtype == bool \
                                else float
                            return SparseArray(np.zeros(
                                (size_of("sparse", a[3]),
                                 size_of("sparse", a[4])), dtype))
                    return ORIG["sparse"](it, a)
                # expand scalars when every non-scalar agrees
                if any(x == 1 for x in lens) and all(
                        x in (1, big) for x in lens) \
                        and not all(x == 1 for x in lens):
                    a = [np.full(big, p.ravel()[0],
                                 dtype=p.dtype).reshape(-1, 1)
                         if p.size == 1 else a[k]
                         for k, p in enumerate(parts)] + a[3:]
                    # empty triplet with a negative explicit size
                    if big == 0 and len(a) >= 5:
                        m, n = scalar_num(a[3]), scalar_num(a[4])
                        if m is not None and n is not None \
                                and (m < 0 or n < 0):
                            dtype = bool if parts[2].dtype == bool \
                                else float
                            return SparseArray(np.zeros(
                                (size_of("sparse", a[3]),
                                 size_of("sparse", a[4])), dtype))
                    return ORIG["sparse"](it, a)
                # empty triplet, negative explicit size (D7)
                if big == 0 and len(a) >= 5:
                    m, n = scalar_num(a[3]), scalar_num(a[4])
                    if m is not None and n is not None \
                            and (m < 0 or n < 0):
                        dtype = bool if parts[2].dtype == bool \
                            else float
                        return SparseArray(np.zeros(
                            (size_of("sparse", a[3]),
                             size_of("sparse", a[4])), dtype))
        return ORIG["sparse"](it, a)

    # ---------------------------------------------------------- D6 speye
    def speye(it, a):
        a = list(a)
        dtype = float
        if a and text_of(a[-1]) is not None:
            tn = typename_of(a[-1])
            if tn is None or tn is False:
                err("speye",
                    "typename برابر 'logical' یا 'double' است")
            dtype = bool if tn == "logical" else float
            a = a[:-1]
            if not a:
                return SparseArray(np.eye(1, dtype=dtype))
        if not a:
            return SparseArray(np.eye(1))
        if len(a) == 1:
            A = raw(a[0])
            if A is not None and A.size == 2:
                m, n = (size_of("speye", np.array([[x]]))
                        for x in A.ravel())
                return SparseArray(np.eye(m, n, dtype=dtype))
            x = scalar_num(a[0])
            if x is not None and (x < 0 or dtype == bool):
                k = size_of("speye", a[0])
                return SparseArray(np.eye(k, dtype=dtype))
            return ORIG["speye"](it, a)
        if len(a) == 2:
            m, n = scalar_num(a[0]), scalar_num(a[1])
            if m is not None and n is not None and (
                    m < 0 or n < 0 or dtype == bool):
                return SparseArray(np.eye(
                    size_of("speye", a[0]),
                    size_of("speye", a[1]), dtype=dtype))
            return ORIG["speye"](it, a)
        return ORIG["speye"](it, list(a))

    # ---------------------------------------------------------- D2/D13 find
    def find(it, a):
        a = list(a)
        if len(a) >= 2:
            k = scalar_num(a[1])
            if k is not None and k == 0:
                if len(a) >= 3:
                    t = text_of(a[2])
                    if t is None or t.strip().lower() not in (
                            "first", "last"):
                        return ORIG["find"](it, a)
                empty = np.empty((0, 1))
                return multi_out(it, [empty, empty.copy(),
                                      empty.copy()])
        nout = nout_of(it)
        if nout >= 3:
            A = raw(a[0]) if a else None
            if A is not None and np.iscomplexobj(A):
                with warnings.catch_warnings():
                    # original casts values to float for its
                    # (discarded) v; i, j are exact
                    warnings.simplefilter(
                        "ignore", np.ComplexWarning)
                    i, j, _v = ORIG["find"](shim(it, 3), a)
                i = np.asarray(i, dtype=float)
                j = np.asarray(j, dtype=float)
                # Gholam: جهت v باید جهت i/j باشد (بردار سطری سطری
                # می‌ماند، گام ۱۰۳۵)؛ reshape(-1,1) ثابت آن را ستونی
                # می‌کرد و compat265 را قرمز نگه داشته بود.
                v = A[i.ravel().astype(int) - 1,
                      j.ravel().astype(int) - 1].reshape(i.shape)
                return multi_out(it, [i, j, v])
        return ORIG["find"](it, a)

    # ---------------------------------------------------------- D3/D4/D5 spdiags
    def spdiags(it, a):
        a = list(a)
        if len(a) not in (3, 4):
            return ORIG["spdiags"](it, a)
        B = raw(a[0])
        d = raw(a[1])
        if B is None or d is None or B.ndim != 2 \
                or np.iscomplexobj(d):
            return ORIG["spdiags"](it, a)
        ds = [int(x) for x in np.asarray(d, dtype=float).ravel()]
        if B.shape[1] != len(ds):
            return ORIG["spdiags"](it, a)  # original's error
        if len(a) == 4:
            m, n = scalar_num(a[2]), scalar_num(a[3])
            if m is None or n is None:
                return ORIG["spdiags"](it, a)
            m, n = int(m), int(n)
            target = None
        else:
            A = raw(a[2])
            if A is None or A.ndim != 2:
                return ORIG["spdiags"](it, a)
            m, n = A.shape
            target = A
        logical = B.dtype == bool
        dup = len(set(ds)) != len(ds)
        oor = any(not (-(m - 1) <= x <= n - 1) for x in ds) \
            if m and n else bool(ds)
        if not (dup or logical or oor):
            return ORIG["spdiags"](it, a)
        # Build by delegating each in-range single-offset column
        # to the original (alignment exact) and summing; an
        # out-of-range offset contributes nothing.
        built = np.zeros((m, n),
                         dtype=complex if np.iscomplexobj(B)
                         else float)
        for col, off in enumerate(ds):
            if m and n and not (-(m - 1) <= off <= n - 1):
                continue
            if not m or not n:
                continue
            one = np.asarray(B[:, col:col + 1], dtype=float) \
                if logical else B[:, col:col + 1]
            S = ORIG["spdiags"](it, [one, np.array([float(off)]),
                                     np.array([[float(m)]]),
                                     np.array([[float(n)]])])
            built = built + S.full()
        if target is None:
            if logical:
                built = built != 0
            return SparseArray(built)
        out = np.array(target, copy=True)
        for off in set(ds):
            if m and n and -(m - 1) <= off <= n - 1:
                ii = np.arange(max(0, -off),
                               min(m, n - off))
                out[ii, ii + off] = built[ii, ii + off]
        return SparseArray(out)

    # ---------------------------------------------------------- D8 xor
    def xor(it, a):
        out = ORIG["xor"](it, list(a))
        if any(isinstance(x, SparseArray) for x in a) \
                and isinstance(out, np.ndarray) and out.ndim == 2:
            return SparseArray(out)
        return out

    # ---------------------------------------------------------- D10 bandwidth
    def bandwidth(it, a):
        a = list(a)
        A = raw(a[0]) if a else None
        is_matrix = A is not None and A.ndim == 2 \
            and A.dtype != object
        if is_matrix and len(a) == 2 \
                and text_of(a[1]) is not None:
            which = text_of(a[1]).strip().lower()
            if which not in ("lower", "upper"):
                err("bandwidth",
                    "گزینه برابر 'lower' یا 'upper' است")
            lower, upper = _band(A)
            return np.array([[float(lower if which == "lower"
                                     else upper)]])
        if is_matrix and len(a) == 1 and nout_of(it) >= 2:
            lower, upper = _band(A)
            return multi_out(it, [np.array([[float(lower)]]),
                                  np.array([[float(upper)]])])
        return ORIG["bandwidth"](it, a)

    def _band(A):
        ii, jj = np.nonzero(A)
        if ii.size == 0:
            return 0, 0
        return (max(0, int(np.max(ii - jj))),
                max(0, int(np.max(jj - ii))))

    # ---------------------------------------------------------- D12 unary storage
    def wrap_sparse(name):
        def fn(it, a):
            a = list(a)
            out = ORIG[name](it, a)
            if a and isinstance(a[0], SparseArray) \
                    and isinstance(out, np.ndarray) \
                    and out.ndim == 2:
                return SparseArray(out)
            return out
        return fn

    def sort(it, a):
        a = list(a)
        if a and isinstance(a[0], SparseArray) \
                and nout_of(it) >= 2:
            B, I = ORIG["sort"](shim(it, 2), a)
            if isinstance(B, np.ndarray) and B.ndim == 2:
                B = SparseArray(B)
            return multi_out(it, [B, I])
        return wrap_sparse("sort")(it, a)

    def entry(name, fn, help_text=None, arity=None):
        return (fn, help_text if help_text is not None
                else HELP.get(name, name),
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "ماتریس تنک"))

    out = {
        "sparse": entry("sparse", sparse,
                        HELP.get("sparse", "") +
                        "\nدر sparse(i, j, v) هر یک از i و j و v "
                        "می‌تواند اسکالر باشد و گسترش می‌یابد؛ "
                        "sparse(m, n, 'logical') ماتریس تنک "
                        "منطقی می‌سازد و اندازهٔ منفی صفر است."),
        "speye": entry("speye", speye,
                       "S = speye(n)  یا  S = speye(m, n)  یا  "
                       "S = speye(sz)  یا  S = speye()\n"
                       "ماتریس همانی sparse؛ speye() اسکالر "
                       "تنک 1 است، اندازهٔ منفی صفر شمرده "
                       "می‌شود و typename پایانی ('logical' یا "
                       "'double') رده را می‌گوید.\n"
                       "مثال: S = speye([2 3], 'logical')"),
        "find": entry("find", find),
        "spdiags": entry("spdiags", spdiags,
                         HELP.get("spdiags", "") +
                         "\nجابه‌جایی تکراری در ساخت جمع "
                         "می‌شود، B منطقی ماتریس تنک منطقی "
                         "می‌سازد و جابه‌جایی بیرون از محدوده "
                         "چیزی نمی‌افزاید."),
        "xor": entry("xor", xor),
        "bandwidth": entry(
            "bandwidth", bandwidth,
            "bw = bandwidth(A)  یا  [lower, upper] = "
            "bandwidth(A)  یا  bandwidth(A, 'lower')\n"
            "پهنای باند ماتریس: lower بیشینهٔ فاصلهٔ ناصفرها "
            "زیر قطر اصلی و upper بالای آن است و صورت "
            "تک‌خروجی بیشینهٔ آن دو است؛ برای سامانهٔ کنترل "
            "پهنای باند ‎-3dB‎ است.\n"
            "مثال: [l, u] = bandwidth(sparse([1 0; 1 1]))",
            arity=(-1, 2)),
        "sort": entry("sort", sort),
    }
    for name in ("cumsum", "diff", "isnan", "double", "mean",
                 "prod", "any", "all"):
        out[name] = entry(name, wrap_sparse(name))
    return out
