# -*- coding: utf-8 -*-
"""گام ۱۱۰۴ — خانوادهٔ ماتریس تنک: بستن رده‌های واقعی
فازینگ ۱۰۹۹ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). mr.py دست نخورد
(لاین سرعت مالک آن است)؛ اصلاح‌ها پچ و رهگیری در همین
فایل‌اند، چون ext_compat1104 در ترتیب الفبایی بارگذاری پیش
از بیشتر ماژول‌های compat می‌نشیند و override بازگشتی برای
نام‌هایی چون double و floor زیر overrideهای بعدی می‌ماند.
شاهد پیش از اصلاح، همان اسکریپت fuzz/fuzz1099.py با بذر
10991099 روی همین ماشین: ۹٬۰۲۶ مورد، ۱۱۲٬۶۸۷ عنصر، ۹۴
ناهمخوانی در ۱۰ رده (D01 تا D10).

داوری هر رده در برابر معنای مستند MATLAB (صفحات MathWorks
در همین اجرا خوانده شد؛ Octave روی این ماشین نیست و عددی
از آن ساخته نشد):

بسته‌شده (واقعی):
- D01 انتساب مختلط در تنک حقیقی: ریشه در
  Interpreter._assign_values بود که اسکالر را با float()
  می‌ساخت و بخش موهومی بی‌صدا می‌افتاد؛ اکنون اسکالر با
  نوع خودش تکثیر می‌شود و dense مقصد از result_type
  مختلط می‌شود. اثر جانبی درست: انتساب اسکالر مختلط در
  ماتریس پر نیز دیگر بخش موهومی را نمی‌اندازد.
- D02 double(تنک مختلط): سند double می‌گوید تبدیل به
  دقت مضاعف و پیچیدگی ورودی مختلط حفظ می‌شود و double
  روی ورودی double بی‌اثر است؛ رهگیری فقط برای ورودی
  تنک است: double/logical تنک به double تنک و بقیه
  بی‌تغییر (کپی) برمی‌گردد.
- D03 complex(S,S): سند complex صریح است که خروجی فقط
  وقتی تنک است که هر دو ورودی تنک باشند؛ صورت یک‌ورودی
  تنک نیز تنک مختلط می‌ماند.
- D04 مقایسه با اسکالر و ~S: قاعدهٔ مستند انتشار
  ذخیره‌سازی (Sparse Matrix Operations) و نمونهٔ «تنک
  بزرگ» S>=0؛ مقایسهٔ تنک با اسکالر و تنک با تنک، تنک
  منطقی است حتی اگر صفرها پاسخ درست باشند (S==0 و ~S).
  مقایسهٔ تنک با ماتریس پر دست نخورد (پر می‌ماند؛
  فازینگ آن را نسنجیده بود).
- D05 floor/round/ceil/fix/sign/isfinite/isinf: تابع
  یکانی ذخیره‌سازی را نگه می‌دارد (همان قاعدهٔ مستند)؛
  مقدار از مسیر اصلی گرفته و فقط ذخیره‌سازی اصلاح
  می‌شود، پس isfinite(S) تنک منطقی بزرگ است.
- D06 mod/rem با اسکالر: mod(0,b)=0 و rem(0,b)=0 برای
  b ناصفر، پس الگو حفظ می‌شود و نتیجه تنک است؛
  rem(S,0) چون rem(0,0)=NaN است پر می‌ماند و
  mod(S,0)=S تنک است. صورت ماتریس پر دست نخورد.
- D07 عنصری چگال‌کننده: F./S و 2./S و S./S و S.^0 و
  S.^-1 و 2.^S و S.^S و F.^S و S|F پرند (عملگر آمیخته
  پر است مگر آن‌که تنکی را نگه دارد)؛ فقط تقسیم بر
  اسکالر ناصفر و توان اسکالر با بخش حقیقی مثبت تنک
  می‌ماند و S&T و S|T و S|اسکالر تنک‌اند.
- D09 تنک صحیح: سند sparse نوع ورودی A و v را
  double/logical (و single از R2025a) می‌داند و
  sparse(int32(...)) در MATLAB خطای تابع تعریف‌نشده
  برای int32 است؛ اکنون همان خطا داده می‌شود. اندیس
  صحیح سه‌تایی دست نخورد (سند جاری آن را می‌پذیرد).
- D10 sprandsym با rc و kind: صورت‌های مستند
  sprandsym(n,density,rc) و (...,rc,kind) با kind
  یک تا سه پیاده شد؛ پیش از این ورودی سوم kind پنداشته
  می‌شد. kind=1 چرخش ژاکوبی تصادفی روی قطر با
  مقدارهای ویژهٔ هندسی rc تا ۱ است (شرط دقیق)،
  kind=2 جمع برون‌ضرب بردارهای تنک با نگاشت آفین طیف
  به [rc,1] (مثبت‌معین، شرط تقریبی)، kind=3 الگوی S
  (اگر ورودی نخست ماتریس باشد) یا الگوی چگالی با همان
  نگاشت آفین. rc برداری طول n مقدارهای ویژهٔ دقیق
  می‌دهد (ژاکوبی). مقادیر صورت بی‌rc نرمال‌اند، چنان‌که
  سند می‌گوید، نه یکنواختِ پیشین.

ردشده (اوراکل فازینگ نادرست بود؛ رفتار مستند نگه داشته
شد و در نگهبان با همان صورت مستند سنجاق شد):
- D08 onenormest تابع MATLAB نیست: در سند MathWorks
  نیست و فهرست جبر خطی آن normest (برآورد ۲-نرم) و
  condest (برآورد شرط ۱-نرم) را دارد، که هر دو در تراز
  هستند؛ onenormest تابع GNU Octave (منسوخ به سود
  normest1) و SciPy است. پس exist('onenormest') صفر
  می‌ماند و بیلتین تازه‌ای افزوده نشد.
- D09 در اسکریپت فازینگ یک بررسی ناسازگار با اوراکل
  خودش دارد: پس از چهار check_err برای نوع‌های صحیح،
  class(sparse(int32(...))) را «double» می‌خواهد؛ با
  خطای مستند، آن بررسی ذاتاً ناهمخوان می‌ماند و عددش
  ساخته نشد. پین تست D09 بسته شد چون خطا واقعی است.

محدودیت‌های صادقانه: رهگیری call_named فقط مسیر فراخوانی
نام‌دار را می‌گیرد (دستگیرهٔ @floor نیز از همین مسیر
می‌گذرد)؛ فراخوانی مستقیم BUILTINS درون هسته از آن
نمی‌گذرد. sprandsym برای n بزرگ‌تر از ۵۱۲ به‌جای چرخش
ژاکوبی چگال، نگاشت آفین با کران گرشگورین می‌زند و شرط
تقریبی است؛ چگالی در همهٔ صورت‌ها تقریبی است و قطرِ
افزوده در نگاشت آفین می‌تواند nnz را از هدف چگالی
بیشتر کند. وابستگی تازه جز numpy نیست.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    SparseArray = H["SparseArray"]
    scalar = H["scalar"]

    import mr as _mr

    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for nm in names:
            CATEGORY[nm] = title
    CAT = CATEGORY.get("sprandsym", "جبر خطی")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def is_scalar_dense(v):
        return type(v) is np.ndarray and v.size == 1

    # -------------------------------------------------- patches
    def install_patches():
        if getattr(_mr, "_compat1104_installed", False):
            return
        _mr._compat1104_installed = True
        Interp = _mr.Interpreter

        # D01: scalar assignment values keep their own type;
        # float() here silently dropped imaginary parts.
        def assign_values(val, shape):
            if val.size == 1:
                return np.full(shape, val.ravel()[0])
            if _mr._matlab_shape(val.shape) == \
                    _mr._matlab_shape(shape) \
                    and val.size == _mr._shape_numel(shape):
                return val.reshape(shape)
            if val.size == _mr._shape_numel(shape) \
                    and 1 in shape and len(shape) <= 2:
                return val.reshape(shape)
            raise EvalError(
                "ابعاد مقدار با برش انتخاب‌شده نمی‌خواند")

        Interp._assign_values = staticmethod(assign_values)

        # D04 (~S): unary not on sparse is sparse logical
        # (big sparse), not dense.
        _orig_eval = Interp.eval

        def eval_node(self, node):
            if node[0] == "un" and node[1] == "~":
                val = self.eval_child(node[2])
                if isinstance(val, SparseArray):
                    return SparseArray(val.full() == 0)
                return _orig_eval(
                    self, ("un", "~", ("value", val)))
            return _orig_eval(self, node)

        Interp.eval = eval_node

        # D04/D07: storage class of binary operators.  Values
        # come from the core path; only the storage wrapper
        # is corrected where the documented rule differs.
        _orig_binop = _mr._sparse_binop

        def sparse_binop(it, op, lv, rv):
            out = _orig_binop(it, op, lv, rv)
            ls = isinstance(lv, SparseArray)
            rs = isinstance(rv, SparseArray)
            lsc = is_scalar_dense(lv)
            rsc = is_scalar_dense(rv)
            if op in ("==", "~=", "<", ">", "<=", ">="):
                # sparse vs sparse and sparse vs scalar are
                # sparse logical, even when zeros answer true
                if (ls and rs) or (ls and rsc) or (rs and lsc):
                    if type(out) is np.ndarray:
                        return SparseArray(out.astype(bool))
                return out
            if op == "|":
                # mixed sparse|full densifies; sparse|sparse
                # and sparse|scalar stay sparse
                if isinstance(out, SparseArray) and ls != rs \
                        and not lsc and not rsc:
                    return out.full().astype(bool)
                return out
            if op in ("./", ".\\"):
                # only division by a nonzero scalar keeps the
                # pattern; every other quotient densifies
                denom = rv if op == "./" else lv
                if is_scalar_dense(denom) \
                        and denom.ravel()[0] != 0:
                    return out
                if isinstance(out, SparseArray):
                    return out.full()
                return out
            if op == ".^":
                # only sparse base to a scalar power with
                # positive real part keeps the pattern
                if ls and rsc:
                    power = rv.ravel()[0]
                    if np.isfinite(power) \
                            and float(np.real(power)) > 0:
                        return out
                if isinstance(out, SparseArray):
                    return out.full()
                return out
            return out

        _mr._sparse_binop = sparse_binop

        # D02/D03/D05/D06/D09: named-call interception for
        # sparse arguments (returned overrides would be
        # replaced by later compat modules).
        _orig_call_named = Interp.call_named
        unary_keep = ("floor", "round", "ceil", "fix", "sign",
                      "isfinite", "isinf")

        def guarded(self, name):
            return name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if requested <= 1 and args \
                    and guarded(self, name):
                if name == "double" and len(args) == 1 \
                        and isinstance(args[0], SparseArray):
                    v = args[0]
                    if v.dtype == bool:
                        return SparseArray(
                            v.full().astype(float))
                    if v.dtype.kind in "iu" \
                            or v.dtype in (np.float32,
                                           np.complex64):
                        target = complex \
                            if v.dtype.kind == "c" else float
                        return SparseArray(
                            v.full().astype(target))
                    return v.copy()
                if name == "complex" and any(
                        isinstance(x, SparseArray)
                        for x in args):
                    return complex_sparse(
                        self, args, requested,
                        _orig_call_named)
                if name in unary_keep \
                        and isinstance(args[0], SparseArray):
                    out = _orig_call_named(
                        self, name, args, requested)
                    if type(out) is np.ndarray \
                            and out.shape == args[0].shape:
                        return SparseArray(out)
                    return out
                if name in ("mod", "rem") and len(args) == 2 \
                        and isinstance(args[0], SparseArray) \
                        and (isinstance(args[1], SparseArray)
                             or is_scalar_dense(args[1])):
                    if name == "rem" and not (
                            is_scalar_dense(args[1])
                            and args[1].ravel()[0] != 0):
                        # rem(0,0) is NaN: densifies
                        return _orig_call_named(
                            self, name, args, requested)
                    out = _orig_call_named(
                        self, name, args, requested)
                    if type(out) is np.ndarray \
                            and out.shape == args[0].shape:
                        return SparseArray(out)
                    return out
                if name == "sparse":
                    bad = integer_sparse_arg(args)
                    if bad is not None:
                        err("sparse",
                            "تابع برای ورودی "
                            f"{bad} تعریف نشده است (undefined "
                            "function 'sparse' for input "
                            f"arguments of type '{bad}')")
            return _orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    def integer_sparse_arg(args):
        # sparse(A) and sparse(i,j,v,...): A and v are
        # double/logical (single since R2025a), never integer
        cand = None
        if len(args) == 1:
            cand = args[0]
        elif len(args) in (3, 5, 6):
            cand = args[2]
        if type(cand) is np.ndarray \
                and cand.dtype.kind in "iu":
            return cand.dtype.name
        return None

    def dense_of(v):
        if isinstance(v, SparseArray):
            return v.full()
        return v if type(v) is np.ndarray else None

    def complex_sparse(it, args, requested, orig):
        if len(args) == 1:
            v = args[0]
            return SparseArray(v.full().astype(complex))
        if len(args) != 2:
            return orig(it, "complex", args, requested)
        a, b = dense_of(args[0]), dense_of(args[1])
        if a is None or b is None \
                or np.iscomplexobj(a) or np.iscomplexobj(b):
            return orig(it, "complex", args, requested)
        try:
            out = np.broadcast_to(a, np.broadcast(a, b).shape) \
                + 1j * np.broadcast_to(
                    b, np.broadcast(a, b).shape)
        except ValueError:
            return orig(it, "complex", args, requested)
        out = np.array(out, dtype=complex)
        if isinstance(args[0], SparseArray) \
                and isinstance(args[1], SparseArray):
            return SparseArray(out)
        return out

    # ------------------------------------------------ sprandsym
    def pattern_base(it, n, density):
        """Symmetric normal-valued sparse base at about the
        requested density (upper positions drawn once)."""
        from scipy import sparse as _sp
        total = n * (n + 1) // 2
        count = min(total,
                    int(round(density * n * (n + 1) / 2)))
        if count == 0 or n == 0:
            return _sp.csc_matrix((n, n), dtype=float)
        pos = _mr._rng_permutation(it, total)[:count]
        starts = np.cumsum(np.arange(1, n + 1)) \
            - np.arange(1, n + 1)
        cols = np.searchsorted(starts, pos, side="right") - 1
        rows = pos - starts[cols]
        vals = _mr._rng_draw(it, count, normal=True)
        off = rows != cols
        return _sp.coo_matrix(
            (np.concatenate([vals, vals[off]]),
             (np.concatenate([rows, cols[off]]),
              np.concatenate([cols, rows[off]]))),
            shape=(n, n)).tocsc()

    def outer_base(it, n, density):
        """Shifted-sum-of-outer-products base (kind 2):
        sparse random vectors, A = X X'."""
        from scipy import sparse as _sp
        if n == 0 or density == 0:
            return _sp.csc_matrix((n, n), dtype=float)
        s = min(n, max(2, int(round(n * np.sqrt(density) / 3))))
        k = max(1, int(round(density * n * n / (s * s))))
        rows, cols, vals = [], [], []
        for c in range(k):
            picks = _mr._rng_permutation(it, n)[:s]
            rows.extend(int(x) for x in picks)
            cols.extend([c] * s)
            vals.extend(_mr._rng_draw(it, s, normal=True))
        x = _sp.coo_matrix((vals, (rows, cols)),
                           shape=(n, k)).tocsc()
        return (x @ x.T).tocsc()

    def affine_spectrum(base, rc):
        """Map the spectrum of a symmetric base onto
        [rc, 1] exactly (dense, n <= 512) or inside it by a
        Gershgorin bound (larger n, approximate)."""
        from scipy import sparse as _sp
        n = base.shape[0]
        if n == 0:
            return base
        if rc >= 1:
            return _sp.eye(n, format="csc")
        if n <= 512:
            dense = base.toarray()
            lo = float(np.linalg.eigvalsh(dense)[0])
            hi = float(np.linalg.eigvalsh(dense)[-1])
            if hi <= lo:
                return _sp.eye(n, format="csc")
            alpha = (1.0 - rc) / (hi - lo)
            beta = rc - alpha * lo
            return _sp.csc_matrix(alpha * dense
                                  + beta * np.eye(n))
        g = float(np.asarray(abs(base).sum(axis=1)).max()) \
            if base.nnz else 0.0
        if g == 0:
            return _sp.eye(n, format="csc")
        alpha = (1.0 - rc) / (2.0 * g)
        return (alpha * base
                + ((1.0 + rc) / 2.0)
                * _sp.eye(n, format="csc")).tocsc()

    def jacobi(eigs, density, it):
        """Random Jacobi rotations of diag(eigs): eigenvalues
        exact, density approximate (documented kind 1)."""
        from scipy import sparse as _sp
        n = len(eigs)
        if n == 0:
            return _sp.csc_matrix((0, 0), dtype=float)
        target = density * n * n
        if n > 512:
            # sparse rotations, capped; density approximate
            mat = _sp.diags(eigs, format="csc").astype(float)
            cap = 2000
            for _ in range(cap):
                if mat.nnz >= target:
                    break
                i, j = sorted(int(x) for x in
                              _mr._rng_permutation(it, n)[:2])
                if i == j:
                    continue
                ang = float(_mr._rng_draw(it, 1)[0] - 0.5) \
                    * np.pi / 2
                c, s = np.cos(ang), np.sin(ang)
                g = _sp.eye(n, format="lil")
                g[i, i], g[j, j] = c, c
                g[i, j], g[j, i] = s, -s
                mat = (g.T @ mat @ g).tocsc()
                mat.eliminate_zeros()
            return mat
        dense = np.diag(np.asarray(eigs, dtype=float))
        pairs = [(i, j) for j in range(n) for i in range(j)]
        if not pairs:
            return _sp.csc_matrix(dense)
        cap = max(20 * n, int(5 * target) + 20)
        order = _mr._rng_permutation(it, len(pairs))
        step = 0
        while np.count_nonzero(dense) < target and step < cap:
            i, j = pairs[int(order[step % len(pairs)])]
            if step and step % len(pairs) == 0:
                order = _mr._rng_permutation(it, len(pairs))
            step += 1
            ang = float(_mr._rng_draw(it, 1)[0] - 0.5) \
                * np.pi / 2
            c, s = np.cos(ang), np.sin(ang)
            ri = c * dense[i] - s * dense[j]
            rj = s * dense[i] + c * dense[j]
            dense[i], dense[j] = ri, rj
            ci = c * dense[:, i] - s * dense[:, j]
            cj = s * dense[:, i] + c * dense[:, j]
            dense[:, i], dense[:, j] = ci, cj
        return _sp.csc_matrix(dense)

    def sprandsym(it, a):
        from scipy import sparse as _sp
        # sprandsym(S): pattern of the lower triangle and
        # diagonal of S, normal values, symmetrized
        if len(a) == 1 and (isinstance(a[0], SparseArray)
                            or (type(a[0]) is np.ndarray
                                and a[0].size != 1)):
            pat = _mr._pattern_csc("sprandsym", a[0])
            if pat.shape[0] != pat.shape[1]:
                err("sprandsym", "S باید مربعی باشد")
            sym = (pat + pat.T).tocoo()
            upper = [(int(i), int(j))
                     for i, j in zip(sym.row, sym.col) if i <= j]
            vals = _mr._rng_draw(it, len(upper), normal=True)
            rows = [i for i, _ in upper] \
                + [j for i, j in upper if i != j]
            cols = [j for _, j in upper] \
                + [i for i, j in upper if i != j]
            data = list(vals) + [v for (i, j), v
                                 in zip(upper, vals) if i != j]
            return SparseArray(_sp.coo_matrix(
                (data, (rows, cols)), shape=pat.shape).tocsc())
        if len(a) not in (2, 3, 4):
            err("sprandsym",
                "یک تا چهار ورودی می‌خواهد: R = sprandsym(S)، "
                "sprandsym(n, density)، sprandsym(n, density, "
                "rc) یا sprandsym(n, density, rc, kind)")
        kind = None
        if len(a) == 4:
            karr = dense_of(a[3])
            if karr is None or karr.size != 1 \
                    or int(karr.ravel()[0]) not in (1, 2, 3):
                err("sprandsym", "kind یک یا دو یا سه باشد")
            kind = int(karr.ravel()[0])
        # kind 3 with a matrix first argument: structure of S
        if kind == 3 and (isinstance(a[0], SparseArray)
                          or (type(a[0]) is np.ndarray
                              and a[0].size != 1)):
            pat = _mr._pattern_csc("sprandsym", a[0])
            if pat.shape[0] != pat.shape[1]:
                err("sprandsym", "S باید مربعی باشد")
            rc = rc_scalar(a[2], pat.shape[0])
            if rc is None:
                err("sprandsym",
                    "با kind سه و ماتریس S، rc اسکالر باشد")
            sym = (pat + pat.T).tocoo()
            upper = [(int(i), int(j))
                     for i, j in zip(sym.row, sym.col) if i <= j]
            vals = _mr._rng_draw(it, len(upper), normal=True)
            rows = [i for i, _ in upper] \
                + [j for i, j in upper if i != j]
            cols = [j for _, j in upper] \
                + [i for i, j in upper if i != j]
            data = list(vals) + [v for (i, j), v
                                 in zip(upper, vals) if i != j]
            base = _sp.coo_matrix((data, (rows, cols)),
                                  shape=pat.shape).tocsc()
            return SparseArray(affine_spectrum(base, rc))
        n = int(scalar(a[0]))
        density = float(scalar(a[1]))
        if n < 0 or not 0 <= density <= 1:
            err("sprandsym",
                "n نامنفی و density میان 0 و 1 باشد")
        if len(a) == 2:
            return SparseArray(pattern_base(it, n, density))
        rcv = dense_of(a[2])
        if rcv is None or np.iscomplexobj(rcv) \
                or not np.all(np.isfinite(rcv)):
            err("sprandsym", "rc حقیقی و متناهی باشد")
        if rcv.size == 1:
            rc = float(rcv.ravel()[0])
            if not 0 <= rc <= 1:
                err("sprandsym", "rc میان 0 و 1 باشد")
            if kind == 2:
                return SparseArray(affine_spectrum(
                    outer_base(it, n, density), rc))
            if kind == 3:
                return SparseArray(affine_spectrum(
                    pattern_base(it, n, density), rc))
            if n == 0:
                return SparseArray(np.zeros((0, 0)))
            if n == 1:
                return SparseArray(np.array([[1.0]]))
            eigs = np.geomspace(rc, 1.0, n) if rc > 0 \
                else np.linspace(0.0, 1.0, n)
            return SparseArray(jacobi(eigs, density, it))
        eigs = np.asarray(rcv, dtype=float).ravel(order="F")
        if eigs.size != n:
            err("sprandsym",
                "rc یا اسکالر است یا بردار طول n "
                "(مقدارهای ویژه)")
        if kind == 3:
            lo, hi = float(eigs.min()), float(eigs.max())
            rc = lo / hi if hi > 0 else 0.0
            return SparseArray(affine_spectrum(
                pattern_base(it, n, density), rc))
        return SparseArray(jacobi(eigs, density, it))

    def rc_scalar(v, n):
        arr = dense_of(v)
        if arr is None or arr.size != 1 \
                or np.iscomplexobj(arr):
            return None
        rc = float(arr.ravel()[0])
        return rc if 0 <= rc <= 1 else None

    install_patches()

    return {
        "sprandsym": (
            sprandsym,
            "R = sprandsym(S) یا sprandsym(n, density) یا "
            "sprandsym(n, density, rc) یا sprandsym(n, density, "
            "rc, kind)\n"
            "ماتریس sparse تصادفی متقارن با حدود density*n*n "
            "ناصفر و مقادیر نرمال؛ rc وارون عدد شرط است (kind "
            "یک چرخش ژاکوبی با شرط دقیق، دو جمع برون‌ضرب با "
            "شرط تقریبی، سه الگوی S یا چگالی) و rc برداری "
            "طول n مقدارهای ویژه را می‌دهد؛ صورت‌های rc "
            "مثبت‌معین‌اند و قرعه‌ها از جریان rng می‌آیند.\n"
            "مثال: R = sprandsym(10, 0.2, 0.1, 1)",
            (-1, 1), CAT),
    }
