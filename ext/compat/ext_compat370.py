"""Plan-2 step 370 (Lane 2): array-manipulation fuzz fixes.

Differential fuzz fuzz370_scratch.py (NumPy/SciPy reference plus
the documented MathWorks contract, 3 seeds) read 804/19956
elements mismatched over 2085 cases before this module.  The
classes, each checked against the documented contract:

- D1 (363 elements) the page family was missing seven names:
  pagetranspose, pagectranspose, pagemtimes (with the
  'none'/'transpose'/'ctranspose' flag form and page-dimension
  implicit expansion), pagenorm (2-norm default, p, 'fro',
  result 1x1xpages), pageinv, pagesvd ([U,S,V] and 'econ';
  one output is the singular values column per page) and
  pageeig ([V,D], generalised pageeig(A,B); one output is the
  eigenvalue column per page).  Implemented here.
- D2 (180) padarray 'symmetric' mirrored without repeating the
  edge element (NumPy 'reflect': padarray([1 2 3],[0 1],
  'symmetric') gave [2 1 2 3 2]); the documented symmetric
  padding mirrors about the border and repeats the edge
  ([1 1 2 3 3]).  Only the symmetric form is recomputed here;
  every other padarray form delegates unchanged.
- D3 (57) magic rejected n<3 and non-integer n; the magic page
  states a non-integer/complex/non-scalar n is converted with
  floor(real(double(n(1)))) and n<3 returns the nonmagic
  [1 3;4 2], the degenerate 1, or [].  Negative n keeps the
  core error (unverified either way).
- D4 (51) ones/zeros/eye rejected the documented classname
  argument; 'logical' (and a no-op 'double') now work.  Other
  classnames still delegate to the core error.
- D5 (84) toeplitz/hankel errored when r(1) clashed with
  c(1)/c(end); the documented contract warns and uses the
  column element.  The clash element is corrected before
  delegating.
- D6 (12) flip rejected a char row; flip('abc') is 'cba'
  (fliplr likewise, flipud/flip(...,1) leave a char row).
- D7 (9) squeeze turned a 2-D row vector into a column; the
  squeeze page states 2-D arrays are unaffected so row vectors
  remain rows (squeeze(1x1x3) is still 3x1 via the core).
- D9 (12) diag([]) gave 0x1 instead of the documented [];
  ind2sub with one output returned the linear index instead
  of the first subscript; isvector(1x1x3) was true although a
  vector is two-dimensional; rot90(A,0.5) silently acted as
  k=0 instead of erroring on a non-integer k.

Not fixed: D8 (27) repmat('ab',2,2) needs a multi-row char
matrix, which the core cannot represent (char is a row string);
catalogued in fuzz370-fa.md.  Two fuzz reference claims were
rejected on the docs and are not defects: [r,c]=size(A) puts
the product of the remaining dimensions in c, and length of
any empty array is 0.

Invalid input raises EvalError, never a raw Python error.
New builtin names: pagetranspose, pagectranspose, pagemtimes,
pagenorm, pageinv, pagesvd, pageeig.
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title
    CAT = CATEGORY.get("permute", "آرایهٔ چندبعدی")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def as_pages(name, v):
        if not isinstance(v, np.ndarray):
            err(name, "آرایهٔ عددی می‌خواهد")
        A = v.astype(float) if v.dtype == bool else v
        if A.ndim < 2:
            A = A.reshape(1, -1)
        return A

    def page_shape(A):
        return A.shape[2:]

    def broadcast_pages(name, A, B):
        pa, pb = page_shape(A), page_shape(B)
        nd = max(len(pa), len(pb))
        pa = pa + (1,) * (nd - len(pa))
        pb = pb + (1,) * (nd - len(pb))
        out = []
        for x, y in zip(pa, pb):
            if x == y or x == 1 or y == 1:
                out.append(max(x, y))
            else:
                err(name, "بعدهای صفحه‌ای سازگار نیستند")
        return tuple(out)

    def expand(A, pages):
        shape = A.shape[:2] + page_shape(A) \
            + (1,) * (len(pages) - len(page_shape(A)))
        return np.broadcast_to(A.reshape(shape),
                               A.shape[:2] + pages)

    def flat_pages(A, pages):
        """A expanded to `pages`, as a list of 2-D pages (first
        page dimension fastest, matching MATLAB page order)."""
        E = expand(A, pages)
        if not pages:
            return [E]
        return _pages_f(E, pages)

    def _pages_f(E, pages):
        # iterate page subscripts with the first page dim fastest
        out = []
        for lin in range(int(np.prod(pages)) if pages else 1):
            idx, rem = [], lin
            for d in pages:
                idx.append(rem % d)
                rem //= d
            out.append(E[(slice(None), slice(None)) + tuple(idx)])
        return out

    def stack_pages(pages_list, pages):
        if not pages:
            return pages_list[0]
        shape = pages_list[0].shape + pages
        out = np.empty(shape, dtype=np.result_type(
            *[p.dtype for p in pages_list]))
        for lin, P in enumerate(pages_list):
            idx, rem = [], lin
            for d in pages:
                idx.append(rem % d)
                rem //= d
            out[(slice(None), slice(None)) + tuple(idx)] = P
        return out

    # ------------------------------------------------------ page family
    def pagetranspose(it, a):
        if len(a) != 1:
            err("pagetranspose", "یک ورودی می‌خواهد")
        A = as_pages("pagetranspose", a[0])
        return np.swapaxes(A, 0, 1).copy()

    def pagectranspose(it, a):
        if len(a) != 1:
            err("pagectranspose", "یک ورودی می‌خواهد")
        A = as_pages("pagectranspose", a[0])
        return np.swapaxes(A.conj(), 0, 1).copy()

    def _flag(name, v):
        t = text_of(v)
        if t not in ("none", "transpose", "ctranspose"):
            err(name, "پرچم باید 'none' یا 'transpose' یا "
                      "'ctranspose' باشد")
        return t

    def _apply_flag(P, flag):
        if flag == "transpose":
            return P.T
        if flag == "ctranspose":
            return P.conj().T
        return P

    def pagemtimes(it, a):
        if len(a) == 2:
            A, fa, B, fb = a[0], "none", a[1], "none"
        elif len(a) == 4:
            A, fa, B, fb = a[0], _flag("pagemtimes", a[1]), \
                a[2], _flag("pagemtimes", a[3])
        else:
            err("pagemtimes", "دو یا چهار ورودی می‌خواهد")
        A = as_pages("pagemtimes", A)
        B = as_pages("pagemtimes", B)
        pages = broadcast_pages("pagemtimes", A, B)
        out = []
        for PA, PB in zip(flat_pages(A, pages),
                          flat_pages(B, pages)):
            X, Y = _apply_flag(PA, fa), _apply_flag(PB, fb)
            if X.shape[1] != Y.shape[0]:
                err("pagemtimes", "بعدهای درونی سازگار نیستند")
            out.append(X @ Y)
        return stack_pages(out, pages)

    def pagenorm(it, a):
        if len(a) not in (1, 2):
            err("pagenorm", "یک یا دو ورودی می‌خواهد")
        A = as_pages("pagenorm", a[0])
        p = 2
        if len(a) == 2:
            t = text_of(a[1])
            if t is not None:
                if t != "fro":
                    err("pagenorm", "p باید عدد یا 'fro' باشد")
                p = "fro"
            elif isinstance(a[1], np.ndarray) and a[1].size == 1:
                p = float(a[1].ravel()[0])
                if math.isinf(p):
                    p = np.inf
            else:
                err("pagenorm", "p باید عدد یا 'fro' باشد")
        pages = page_shape(A)
        vals = [np.linalg.norm(P, p) for P in flat_pages(A, pages)]
        return stack_pages([np.array([[v]]) for v in vals], pages)

    def pageinv(it, a):
        if len(a) != 1:
            err("pageinv", "یک ورودی می‌خواهد")
        A = as_pages("pageinv", a[0])
        if A.shape[0] != A.shape[1]:
            err("pageinv", "صفحه‌ها باید مربعی باشند")
        pages = page_shape(A)
        out = []
        for P in flat_pages(A, pages):
            try:
                out.append(np.linalg.inv(P))
            except np.linalg.LinAlgError:
                out.append(np.full(P.shape, np.inf))
        return stack_pages(out, pages)

    def pagesvd(it, a):
        if len(a) not in (1, 2):
            err("pagesvd", "یک یا دو ورودی می‌خواهد")
        econ = False
        if len(a) == 2:
            if text_of(a[1]) != "econ":
                err("pagesvd", "گزینه فقط 'econ' است")
            econ = True
        A = as_pages("pagesvd", a[0])
        pages = page_shape(A)
        Us, Ss, Vs, svs = [], [], [], []
        for P in flat_pages(A, pages):
            U, s, Vt = np.linalg.svd(P, full_matrices=not econ)
            S = np.zeros((U.shape[1] if econ else P.shape[0],
                          Vt.shape[0] if econ else P.shape[1]),
                         dtype=float)
            for i, v in enumerate(s):
                S[i, i] = v
            Us.append(U)
            Ss.append(S)
            Vs.append(Vt.conj().T)
            svs.append(s.reshape(-1, 1))
        if it._nout_stack[-1] <= 1:
            return stack_pages(svs, pages)
        return multi_out(it, [stack_pages(Us, pages),
                              stack_pages(Ss, pages),
                              stack_pages(Vs, pages)])

    def pageeig(it, a):
        if len(a) not in (1, 2):
            err("pageeig", "یک یا دو ورودی می‌خواهد")
        A = as_pages("pageeig", a[0])
        if A.shape[0] != A.shape[1]:
            err("pageeig", "صفحه‌ها باید مربعی باشند")
        B = as_pages("pageeig", a[1]) if len(a) == 2 else None
        pages = page_shape(A) if B is None else \
            broadcast_pages("pageeig", A, B)
        Vs, Ds, ds = [], [], []
        bpages = flat_pages(B, pages) if B is not None \
            else [None] * max(1, int(np.prod(pages)) if pages else 1)
        for P, Q in zip(flat_pages(A, pages), bpages):
            if Q is None:
                w, V = np.linalg.eig(P)
            else:
                from scipy.linalg import eig as _eig
                w, V = _eig(P, Q)
            Vs.append(V)
            Ds.append(np.diag(w))
            ds.append(w.reshape(-1, 1))
        if it._nout_stack[-1] <= 1:
            return stack_pages(ds, pages)
        return multi_out(it, [stack_pages(Vs, pages),
                              stack_pages(Ds, pages)])

    # ------------------------------------------------------ wrappers
    def padarray(it, a):
        # only the documented 'symmetric' (edge repeated) form is
        # recomputed; everything else delegates unchanged
        mode_at = None
        for i, v in enumerate(a):
            if text_of(v) == "symmetric":
                mode_at = i
        if mode_at is None or len(a) < 2 \
                or not isinstance(a[0], np.ndarray):
            return ORIG["padarray"](it, a)
        A, pad = a[0], a[1]
        if not isinstance(pad, np.ndarray) or pad.size == 0:
            return ORIG["padarray"](it, a)
        direction = "both"
        for v in a[mode_at + 1:]:
            t = text_of(v)
            if t in ("pre", "post", "both"):
                direction = t
            elif t is not None:
                err("padarray", "جهت نامعتبر است")
        pads = [int(round(float(x))) for x in pad.ravel()]
        if any(p < 0 for p in pads):
            err("padarray", "اندازهٔ پد نامنفی است")
        nd = max(A.ndim, len(pads))
        pads = pads + [0] * (nd - len(pads))
        B = A.reshape(A.shape + (1,) * (nd - A.ndim))
        pw = []
        for p in pads:
            if direction == "pre":
                pw.append((p, 0))
            elif direction == "post":
                pw.append((0, p))
            else:
                pw.append((p, p))
        return np.pad(B, pw, mode="symmetric")

    def magic(it, a):
        if len(a) != 1 or not isinstance(a[0], np.ndarray) \
                or a[0].size == 0:
            return ORIG["magic"](it, a)
        n = math.floor(float(np.real(a[0].ravel(order="F")[0])))
        if n < 0:
            err("magic", "n عدد صحیح نامنفی است")
        if n == 0:
            return np.zeros((0, 0))
        if n == 1:
            return np.array([[1.0]])
        if n == 2:
            return np.array([[1.0, 3.0], [4.0, 2.0]])
        return ORIG["magic"](it, [np.array([[float(n)]])])

    def _ctor(name):
        def fn(it, a):
            if a and text_of(a[-1]) in ("logical", "double"):
                cls = text_of(a[-1])
                out = ORIG[name](it, list(a[:-1]))
                if cls == "logical" and isinstance(out, np.ndarray):
                    return out.astype(bool)
                return out
            return ORIG[name](it, a)
        return fn

    def _clash(name, at_end):
        def fn(it, a):
            a = list(a)
            if len(a) == 2 and all(isinstance(v, np.ndarray)
                                   and v.size for v in a):
                c, r = a[0].astype(object), a[1].copy()
                want = c.ravel(order="F")[-1 if at_end else 0]
                flat = r.ravel(order="F")
                if flat[0] != want:
                    flat[0] = want
                    a[1] = flat.reshape(r.shape, order="F") \
                        .astype(r.dtype) \
                        if not np.iscomplexobj(r) else \
                        flat.reshape(r.shape, order="F")
            return ORIG[name](it, a)
        return fn

    def flip(it, a):
        if a and isinstance(a[0], str):
            dim = 2
            if len(a) == 2 and isinstance(a[1], np.ndarray) \
                    and a[1].size == 1:
                dim = int(a[1].ravel()[0])
            if dim < 1:
                err("flip", "dim مثبت است")
            return a[0][::-1] if dim == 2 else a[0]
        return ORIG["flip"](it, a)

    def fliplr(it, a):
        if a and isinstance(a[0], str):
            return a[0][::-1]
        return ORIG["fliplr"](it, a)

    def flipud(it, a):
        if a and isinstance(a[0], str):
            return a[0]
        return ORIG["flipud"](it, a)

    def squeeze(it, a):
        if len(a) == 1 and isinstance(a[0], np.ndarray) \
                and a[0].ndim <= 2:
            return a[0].copy()
        if len(a) == 1 and isinstance(a[0], str):
            return a[0]
        return ORIG["squeeze"](it, a)

    def diag(it, a):
        if len(a) >= 1 and isinstance(a[0], np.ndarray) \
                and a[0].shape == (0, 0):
            return np.zeros((0, 0))
        return ORIG["diag"](it, a)

    def ind2sub(it, a):
        if it._nout_stack[-1] > 1 or len(a) != 2:
            return ORIG["ind2sub"](it, a)
        sz, idx = a
        if not (isinstance(sz, np.ndarray)
                and isinstance(idx, np.ndarray)):
            return ORIG["ind2sub"](it, a)
        dims = [int(round(float(x))) for x in sz.ravel()]
        if not dims or dims[0] <= 0:
            return ORIG["ind2sub"](it, a)
        total = 1
        for dimension in dims:
            total *= dimension
        if idx.size and (idx.min() < 1 or idx.max() > total):
            return ORIG["ind2sub"](it, a)
        rows = (idx.astype(float) - 1) % dims[0] + 1
        return rows

    def isvector(it, a):
        if len(a) == 1 and isinstance(a[0], np.ndarray):
            shape = list(a[0].shape)
            while len(shape) > 2 and shape[-1] == 1:
                shape.pop()
            if len(shape) > 2:
                return np.array([[False]])
        return ORIG["isvector"](it, a)

    def rot90(it, a):
        if len(a) == 2 and isinstance(a[1], np.ndarray) \
                and a[1].size == 1:
            k = float(a[1].ravel()[0])
            if k != int(k):
                err("rot90", "k عدد صحیح است")
        return ORIG["rot90"](it, a)

    def entry(name, fn, note, arity=None):
        help_text = HELP.get(name)
        if help_text:
            help_text = help_text + "\n" + note
        else:
            help_text = note
        return (fn, help_text,
                arity or ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, CAT))

    return {
        "pagetranspose": entry(
            "pagetranspose", pagetranspose,
            "B = pagetranspose(A)\nترانهادهٔ هر صفحهٔ A(:,:,k) "
            "بدون مزدوج.\nمثال: B = pagetranspose(ones(2, 3, 2))",
            arity=(1, 1)),
        "pagectranspose": entry(
            "pagectranspose", pagectranspose,
            "B = pagectranspose(A)\nترانهادهٔ مزدوج هر صفحهٔ "
            "A(:,:,k).\nمثال: B = pagectranspose(ones(2, 3, 2))",
            arity=(1, 1)),
        "pagemtimes": entry(
            "pagemtimes", pagemtimes,
            "C = pagemtimes(A, B)  یا  pagemtimes(A, transA, B, "
            "transB)\nضرب ماتریسی صفحه‌به‌صفحه؛ بعدهای صفحه‌ای "
            "پخش می‌شوند و trans یکی از 'none' و 'transpose' و "
            "'ctranspose' است.\nمثال: C = pagemtimes(ones(2, 3, 2), "
            "ones(3, 2))",
            arity=(-1, 1)),
        "pagenorm": entry(
            "pagenorm", pagenorm,
            "n = pagenorm(A)  یا  pagenorm(A, p)  یا  "
            "pagenorm(A, 'fro')\nنرم هر صفحه؛ خروجی 1x1xصفحه‌ها و "
            "پیش‌فرض نرم 2 است.\nمثال: n = pagenorm(ones(2, 3, 2))",
            arity=(-1, 1)),
        "pageinv": entry(
            "pageinv", pageinv,
            "B = pageinv(A)\nوارون هر صفحهٔ مربعی A(:,:,k).\n"
            "مثال: B = pageinv(2*ones(2, 2, 2) + eye(2))",
            arity=(1, 1)),
        "pagesvd": entry(
            "pagesvd", pagesvd,
            "[U, S, V] = pagesvd(A)  یا  pagesvd(A, 'econ')\n"
            "تجزیهٔ مقدار تکین هر صفحه؛ با یک خروجی مقادیر تکین "
            "ستونی هر صفحه است.\nمثال: [U, S, V] = "
            "pagesvd(ones(2, 3, 2))",
            arity=(-1, 3)),
        "pageeig": entry(
            "pageeig", pageeig,
            "[V, D] = pageeig(A)  یا  pageeig(A, B)\nمقادیر و "
            "بردارهای ویژهٔ هر صفحهٔ مربعی؛ با یک خروجی مقادیر "
            "ویژهٔ ستونی هر صفحه است.\nمثال: [V, D] = "
            "pageeig(diag([1 2]))",
            arity=(-1, 2)),
        "padarray": entry(
            "padarray", padarray,
            "اصلاح گام 370: 'symmetric' آینهٔ دور مرز است و عنصر "
            "لبه تکرار می‌شود: padarray([1 2 3], [0 1], "
            "'symmetric') برابر [1 1 2 3 3] است."),
        "magic": entry(
            "magic", magic,
            "اصلاح گام 370: n غیرصحیح با floor(real(n(1))) بدل "
            "می‌شود و magic(2) برابر [1 3; 4 2] و magic(0) "
            "برابر [] است."),
        "ones": entry(
            "ones", _ctor("ones"),
            "نام کلاس پایانی پذیرفته است: ones(2, 2, 'logical')."),
        "zeros": entry(
            "zeros", _ctor("zeros"),
            "نام کلاس پایانی پذیرفته است: zeros(1, 3, 'logical')."),
        "eye": entry(
            "eye", _ctor("eye"),
            "نام کلاس پایانی پذیرفته است: eye(2, 'logical')."),
        "toeplitz": entry(
            "toeplitz", _clash("toeplitz", at_end=False),
            "اگر r(1) با c(1) ناسازگار باشد، مقدار c(1) "
            "می‌نشیند و خطا نیست."),
        "hankel": entry(
            "hankel", _clash("hankel", at_end=True),
            "اگر r(1) با c(end) ناسازگار باشد، مقدار c(end) "
            "می‌نشیند و خطا نیست."),
        "flip": entry(
            "flip", flip, "روی char سطری هم کار می‌کند: "
            "flip('abc') برابر 'cba' است."),
        "fliplr": entry(
            "fliplr", fliplr, "روی char سطری هم کار می‌کند."),
        "flipud": entry(
            "flipud", flipud, "روی char سطری بی‌تغییر است."),
        "squeeze": entry(
            "squeeze", squeeze,
            "اصلاح گام 370: آرایهٔ دوبعدی دست نمی‌خورد و بردار "
            "سطری سطری می‌ماند."),
        "diag": entry(
            "diag", diag, "diag([]) برابر [] است."),
        "ind2sub": entry(
            "ind2sub", ind2sub,
            "با یک خروجی، زیرنویس نخست (سطر) داده می‌شود."),
        "isvector": entry(
            "isvector", isvector,
            "آرایهٔ بیش از دوبعدی بردار نیست: isvector(ones(1, "
            "1, 3)) نادرست است."),
        "rot90": entry(
            "rot90", rot90, "k غیرصحیح خطاست."),
    }
