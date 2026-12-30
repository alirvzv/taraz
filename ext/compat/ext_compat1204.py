# -*- coding: utf-8 -*-
"""گام ۱۲۰۴ — شیء decomposition متلب (لاین ۱).

تنها شکست تراز در پیکرهٔ رقبای گام ۱۲۰۱ اسکریپت adv20 بود
(notes/COMPETITOR-REMEASURE-2026-12-30l-fa.md): decomposition
تعریف نشده بود و advanced روی 19/20 ایستاد. بازتولید کمینهٔ پیش
از این گام: A=[1 2;3 4]; d=decomposition(A); out=[(d\\[5;11])'];
خطای «تابع تعریف‌نشده: decomposition» می‌داد.

قرارداد از صفحهٔ مستند MathWorks برای decomposition خوانده شد
(2026-12-30): نوع‌ها qr و cod و lu و ldl و chol و triangular و
permutedTriangular و banded و hessenberg و diagonal و auto؛
پرچم 'upper'/'lower' فقط برای ldl و chol و triangular؛ گزینهٔ
نام‌مقدار 'CheckCondition' و 'RankTolerance' (دومی فقط qr/cod)؛
ویژگی‌ها Type و MatrixSize و CheckCondition و Datatype و
IsConjugateTransposed و IsReal و IsSparse و ScaleFactor؛ عملگرها
d' و ‎-d و c*d و d/c و d\\b و b/d؛ برای نوع qr حل A'\\B و B/A
ممنوع است و cod راه آن است؛ rank(d) فقط qr/cod و rcond(d) همه
جز qr/cod؛ isIllConditioned(d) روی همان صفحه آمده است. نوع
'crout' در فهرست مستند نیست و خطا می‌دهد. انتخاب خودکار: مستطیلی
qr؛ مربعی قطری diagonal، مثلثی triangular، هرمیتی معین‌مثبت
chol، هرمیتی نامعین ldl، وگرنه lu.

پیاده‌سازی روی همان الگوی شیء ساختاری تراز است (مانند
gmdistribution در گام ۱۱۹۷): ساختار تک‌عنصری با ModelType برابر
'decomposition' و عامل‌های عددی در خانهٔ سلولی Factors؛ حل با
عامل‌ها انجام می‌شود (lu_factor/lu_solve برای lu و banded و
hessenberg و permutedTriangular، QR محورگیری‌دار برای qr با
جواب پایه‌ای کمترین مربعات، SVD برای cod با جواب کمینه‌نرم،
مثلثی برای chol و triangular و diagonal، و LDL بانچ‌ـ‌کافمن
scipy برای ldl)، نه با حل دوبارهٔ A. ماتریس تکین یا کم‌رتبه در
حل lu به جواب کمینه‌نرم lstsq می‌افتد، همان رفتار A\\b در تراز.
هشدار CheckCondition هنگام حل با عملگر صادر نمی‌شود، چون هوک
عملگر مفسر را ندارد؛ ویژگی ذخیره می‌شود و isIllConditioned و
rcond راه پرسش‌اند. آستانهٔ isIllConditioned عدد شرطی بزرگ‌تر از
1e10 است (فرض مستند؛ صفحهٔ MathWorks آستانهٔ عددی نمی‌دهد).
وابستگی تازه‌ای نیست (numpy/scipy موجود).

چرا رهگیر call_named: مالک نهایی mldivide و mrdivide در
ext_compat293 است که روی ساختار پیش از واگذاری خطا می‌دهد، پس
override سادهٔ این دو نام در این فایل مرده است؛ رهگیر باریک
همان سازوکار گام‌های ۱۱۶۵ و ۱۱۹۷ است و فقط وقتی آرگومان نخست
شیء decomposition است دخالت می‌کند (rank و rcond نیز همین‌گونه).
عملگرها از فهرست‌های هوک افزودنی _STRUCT_BINOP_HOOKS و
_STRUCT_UNOP_HOOKS و _STRUCT_TRANSPOSE_HOOKS می‌گذرند که در
همین گام به mr.py افزوده شدند: خانه‌های تک‌واگذاری قدیمی
(_SYS_BINOP_HOOK و خویشانش) را ext_compat333 و ext_compat497
بی‌زنجیره بازنویسی می‌کنند و چون در ترتیب نام فایل پس از این
ماژول می‌نشینند، ثبت عملگر از آن خانه‌ها مرده بود (سنجیده شد:
d\\b خطای ساختار می‌داد). فهرست‌ها پیش از خانهٔ قدیمی مشورت
می‌شوند و برای غیر decomposition مقدار None برمی‌گردانند، پس
رفتار شیءهای پیشین دست‌نخورده می‌ماند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    as_array = H["as_array"]

    CAT = "جبر خطی"
    S = {}

    TYPES = ("auto", "qr", "cod", "lu", "ldl", "chol",
             "triangular", "permutedtriangular", "banded",
             "hessenberg", "diagonal")
    TYPE_NAME = {"permutedtriangular": "permutedTriangular"}

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ---------------------------------------------------- object
    def d_of(v):
        """Decomposition info dict, or None if v is not one."""
        if not isinstance(v, StructArray) or v.size != 1:
            return None
        d = v.data[0][0]
        mt = d.get("ModelType")
        mt = mt if isinstance(mt, str) else text_of(mt)
        if mt is None or mt.strip().lower() != "decomposition":
            return None
        factors = d.get("Factors")
        if not isinstance(factors, CellArray) or not factors.data \
                or not factors.data[0]:
            return None
        cells = factors.data[0]
        typ = d.get("Type")
        typ = typ if isinstance(typ, str) else text_of(typ)
        if typ is None or not isinstance(cells[0], np.ndarray):
            return None
        scale = d.get("ScaleFactor")
        try:
            scale = complex(np.asarray(scale).ravel()[0])
        except (TypeError, ValueError, IndexError):
            scale = 1.0 + 0.0j
        return {"type": typ, "A": cells[0], "cells": cells,
                "scale": scale,
                "transposed": bool(np.asarray(
                    d.get("IsConjugateTransposed", False)).ravel()[0])
                if np.asarray(d.get(
                    "IsConjugateTransposed", False)).size else False,
                "check": d.get("CheckCondition"),
                "datatype": d.get("Datatype"),
                "rank_tol": cells[-1] if len(cells) > 1
                and isinstance(cells[-1], np.ndarray)
                and cells[-1].shape == (1, 1)
                and typ in ("qr", "cod") else None,
                "fields": d}

    def make_obj(typ, A, cells, datatype, is_sparse,
                 check_condition, scale=1.0, transposed=False):
        fields = {
            "ModelType": "decomposition",
            "Type": TYPE_NAME.get(typ, typ),
            "MatrixSize": np.array([[float(A.shape[0]),
                                     float(A.shape[1])]]),
            "CheckCondition": np.array([[bool(check_condition)]]),
            "Datatype": datatype,
            "DataType": datatype,
            "IsConjugateTransposed": np.array([[bool(transposed)]]),
            "IsReal": np.array([[not np.iscomplexobj(A)]]),
            "IsSparse": np.array([[bool(is_sparse)]]),
            "ScaleFactor": np.array(
                [[scale if complex(scale).imag else
                  float(complex(scale).real)]]),
            "Factors": CellArray([list(cells)]),
        }
        return StructArray(list(fields), [[fields]])

    def copy_obj(info, scale=None, transposed=None):
        d = info["fields"]
        A = info["A"]
        return make_obj(
            info["type"].lower(), A, info["cells"],
            d.get("Datatype", "double"),
            bool(np.asarray(d.get("IsSparse", False)).ravel()[0]),
            bool(np.asarray(d.get("CheckCondition", True))
                 .ravel()[0]),
            info["scale"] if scale is None else scale,
            info["transposed"] if transposed is None
            else transposed)

    # ---------------------------------------------------- factors
    def hermitian_part(A, flag):
        """Symmetrise A from the named triangle (flag) or, with
        no flag, require A itself Hermitian."""
        if flag == "upper":
            U = np.triu(A)
            return U + np.triu(A, 1).conj().T
        if flag == "lower":
            L = np.tril(A)
            return L + np.tril(A, -1).conj().T
        scale = max(1.0, float(np.max(np.abs(A))) if A.size else 1.0)
        if not np.allclose(A, A.conj().T, rtol=1e-10,
                           atol=1e-12 * scale):
            return None
        return (A + A.conj().T) / 2.0

    def is_triangular(A):
        scale = max(1.0, float(np.max(np.abs(A))) if A.size else 1.0)
        tol = 1e-12 * scale
        upper = np.max(np.abs(np.tril(A, -1))) <= tol \
            if A.size else True
        lower = np.max(np.abs(np.triu(A, 1))) <= tol \
            if A.size else True
        return upper, lower

    def factorise(name, A, typ, flag, rank_tol):
        """(resolved_type, cells) with cells[0] = effective A."""
        from scipy.linalg import lu_factor, qr as sp_qr, ldl as sp_ldl
        m, n = A.shape
        if typ == "auto":
            if m != n:
                typ = "qr"
            else:
                upper, lower = is_triangular(A)
                if upper and lower:
                    typ = "diagonal"
                elif upper or lower:
                    typ = "triangular"
                elif hermitian_part(A, None) is not None:
                    try:
                        np.linalg.cholesky(hermitian_part(A, None))
                        typ = "chol"
                    except np.linalg.LinAlgError:
                        typ = "ldl"
                else:
                    typ = "lu"
        if typ in ("lu", "ldl", "chol", "triangular",
                   "permutedtriangular", "banded", "hessenberg",
                   "diagonal") and m != n:
            err(name, f"نوع '{TYPE_NAME.get(typ, typ)}' ماتریس "
                      f"مربعی می‌خواهد؛ A اندازهٔ {m} در {n} دارد")
        if typ == "qr":
            if m == 0 or n == 0:
                cells = [A, np.zeros((m, 0)), np.zeros((0, n)),
                         np.arange(n, dtype=float).reshape(1, -1)]
            else:
                Q, R, piv = sp_qr(A, mode="economic",
                                  pivoting=True)
                cells = [A, Q, R,
                         np.asarray(piv, dtype=float).reshape(1, -1)]
            if rank_tol is not None:
                cells.append(np.array([[float(rank_tol)]]))
            return typ, cells
        if typ == "cod":
            if m == 0 or n == 0:
                U = np.zeros((m, 0))
                s = np.zeros((0,))
                Vh = np.zeros((0, n))
            else:
                U, s, Vh = np.linalg.svd(A, full_matrices=False)
            cells = [A, U, np.asarray(s).reshape(1, -1), Vh]
            if rank_tol is not None:
                cells.append(np.array([[float(rank_tol)]]))
            return typ, cells
        if typ in ("lu", "banded", "permutedtriangular",
                   "hessenberg"):
            if typ == "hessenberg" and n > 2:
                scale = max(1.0, float(np.max(np.abs(A))))
                if np.max(np.abs(np.tril(A, -2))) > 1e-12 * scale:
                    err(name, "نوع 'hessenberg' زیر قطر فرعی نخست "
                              "صفر می‌خواهد")
            lu, piv = lu_factor(A) if n else (A.copy(),
                                              np.zeros(0, dtype=int))
            return typ, [A, lu,
                         np.asarray(piv, dtype=float).reshape(1, -1)]
        if typ == "chol":
            Hm = hermitian_part(A, flag)
            if Hm is None:
                err(name, "نوع 'chol' ماتریس هرمیتی می‌خواهد؛ "
                          "برای بخش مثلثی 'upper' یا 'lower' بده")
            try:
                L = np.linalg.cholesky(Hm)
            except np.linalg.LinAlgError:
                err(name, "نوع 'chol' ماتریس معین‌مثبت می‌خواهد؛ "
                          "A معین‌مثبت نیست")
            return typ, [Hm, L]
        if typ == "ldl":
            Hm = hermitian_part(A, flag)
            if Hm is None:
                err(name, "نوع 'ldl' ماتریس هرمیتی می‌خواهد؛ "
                          "برای بخش مثلثی 'upper' یا 'lower' بده")
            if n == 0:
                return typ, [Hm, Hm.copy(), Hm.copy()]
            lu, dd, _perm = sp_ldl(Hm)
            return typ, [Hm, lu, dd]
        if typ == "triangular":
            if flag == "upper":
                T = np.triu(A)
                return typ, [T, np.array([[1.0]])]
            if flag == "lower":
                T = np.tril(A)
                return typ, [T, np.array([[0.0]])]
            upper, lower = is_triangular(A)
            if not (upper or lower):
                err(name, "نوع 'triangular' ماتریس مثلثی "
                          "می‌خواهد؛ A مثلثی نیست")
            return typ, [A, np.array([[1.0 if upper else 0.0]])]
        if typ == "diagonal":
            upper, lower = is_triangular(A)
            if not (upper and lower):
                err(name, "نوع 'diagonal' ماتریس قطری می‌خواهد؛ "
                          "A قطری نیست")
            return typ, [A]
        err(name, f"نوع decomposition ناشناخته است: '{typ}'")

    # ---------------------------------------------------- solve
    def rank_of(info):
        A = info["A"]
        m, n = A.shape
        tol = info["rank_tol"]
        tol = float(np.asarray(tol).ravel()[0]) \
            if tol is not None else None
        if info["type"] == "qr":
            R = info["cells"][2]
            diag = np.abs(np.diag(R)) if R.size else np.zeros(0)
            if tol is None:
                tol = max(m, n) * np.finfo(float).eps * \
                    (diag[0] if diag.size else 0.0)
            return int(np.sum(diag > tol)), tol
        s = np.asarray(info["cells"][2]).ravel()
        if tol is None:
            tol = max(m, n) * np.finfo(float).eps * \
                (s[0] if s.size else 0.0)
        return int(np.sum(s > tol)), tol

    def solve(info, B):
        """Solve (scale * A^H?) x = B from the stored factors."""
        from scipy.linalg import lu_solve, solve_triangular
        A = info["A"]
        m, n = A.shape
        transposed = info["transposed"]
        typ = info["type"].lower()
        if typ == "qr" and transposed:
            err("decomposition",
                "با نوع 'qr' حل A'\\B و B/A ممکن نیست؛ "
                "برای آن صورت‌ها 'cod' به کار ببر")
        rows = n if transposed else m
        if B.shape[0] != rows:
            err("decomposition",
                f"شمار سطرهای سمت راست باید {rows} باشد؛ "
                f"{B.shape[0]} است")
        scale = info["scale"]
        Ae = (A.conj().T if transposed else A) * scale
        if scale == 0 or m == 0 or n == 0:
            return np.linalg.lstsq(Ae, B, rcond=None)[0] \
                if Ae.size else np.zeros((Ae.shape[1],
                                           B.shape[1]))
        cells = info["cells"]
        try:
            if typ in ("lu", "banded", "permutedtriangular",
                       "hessenberg"):
                lu, piv = cells[1], cells[2].ravel().astype(int)
                diag = np.abs(np.diag(lu))
                if diag.size and (diag.max() == 0 or
                                  diag.min() <= diag.max() * 1e-12):
                    raise np.linalg.LinAlgError("singular")
                x = lu_solve((lu, piv), B,
                             trans=2 if transposed else 0)
            elif typ == "chol":
                L = cells[1]
                # A Hermitian: A^H = A, same factors either way
                y = solve_triangular(L, B, lower=True)
                x = solve_triangular(L.conj().T, y, lower=False)
            elif typ == "ldl":
                lu, dd = cells[1], cells[2]
                if np.min(np.abs(np.linalg.eigvalsh(
                        (dd + dd.conj().T) / 2))) == 0:
                    raise np.linalg.LinAlgError("singular")
                y = np.linalg.solve(lu, B)
                z = np.linalg.solve(dd, y)
                x = np.linalg.solve(lu.conj().T, z)
            elif typ == "triangular":
                upper = bool(cells[1].ravel()[0])
                T = A.conj().T if transposed else A
                if np.min(np.abs(np.diag(T))) == 0:
                    raise np.linalg.LinAlgError("singular")
                x = solve_triangular(
                    T, B, lower=not upper if not transposed
                    else upper)
            elif typ == "diagonal":
                dg = np.diag(A)
                if np.min(np.abs(dg)) == 0:
                    raise np.linalg.LinAlgError("singular")
                x = B / (np.conj(dg) if transposed else dg)[:, None]
            elif typ == "qr":
                Q, R = cells[1], cells[2]
                piv = cells[3].ravel().astype(int)
                k, _tol = rank_of(info)
                y = Q.conj().T @ B
                z = np.zeros((n, B.shape[1]),
                             dtype=np.result_type(A, B, float))
                if k:
                    z[:k] = np.linalg.solve(R[:k, :k], y[:k])
                x = np.empty_like(z)
                x[piv] = z
            elif typ == "cod":
                if transposed:
                    x = np.linalg.lstsq(Ae, B, rcond=None)[0]
                    return finish(info, x)
                U, s, Vh = cells[1], cells[2].ravel(), cells[3]
                _k, tol = rank_of(info)
                sinv = np.where(s > tol, 1.0 / np.where(
                    s > tol, s, 1.0), 0.0)
                x = Vh.conj().T @ (sinv[:, None] * (U.conj().T @ B))
            else:  # pragma: no cover - factorise gates types
                x = np.linalg.lstsq(Ae, B, rcond=None)[0]
                return finish(info, x)
        except np.linalg.LinAlgError:
            # singular / rank-deficient: minimum-norm least
            # squares, the same answer Taraz A\b gives
            return finish(info, np.linalg.lstsq(Ae, B,
                                                rcond=None)[0])
        return finish(info, x if scale == 1 else x / scale)

    def finish(info, x):
        if info["datatype"] == "single":
            x = x.astype(np.complex64 if np.iscomplexobj(x)
                         else np.float32)
        return x

    def numeric_rhs(name, v):
        if isinstance(v, (StructArray, CellArray, str)):
            err(name, "سمت راست ماتریس عددی است")
        try:
            B = as_array(v)
        except EvalError:
            err(name, "سمت راست ماتریس عددی است")
        if not isinstance(B, np.ndarray) or B.ndim != 2:
            err(name, "سمت راست ماتریس عددی دوبعدی است")
        return B

    def mldivide_d(info, v):
        return solve(info, numeric_rhs("mldivide", v))

    def mrdivide_d(info, v):
        """B / d: x * (scale*A) = B  <=>  (scale*A)^H x^H = B^H,
        with the conjugate-transposed orientation flipped."""
        if info["type"].lower() == "qr":
            err("decomposition",
                "با نوع 'qr' حل A'\\B و B/A ممکن نیست؛ "
                "برای آن صورت‌ها 'cod' به کار ببر")
        B = numeric_rhs("mrdivide", v)
        flipped = dict(info)
        flipped["transposed"] = not info["transposed"]
        flipped["scale"] = np.conj(info["scale"])
        return solve(flipped, B.conj().T).conj().T

    # ---------------------------------------------------- builtin
    def b_decomposition(it, a):
        if not a:
            err("decomposition", "decomposition(A) ماتریس "
                                 "ضرایب می‌خواهد")
        is_sparse = type(a[0]).__name__ == "SparseArray"
        if isinstance(a[0], (StructArray, CellArray, str)):
            err("decomposition", "A ماتریس عددی است")
        try:
            A = as_array(a[0])
        except EvalError:
            err("decomposition", "A ماتریس عددی است")
        if not isinstance(A, np.ndarray) or A.ndim != 2:
            err("decomposition", "A ماتریس عددی دوبعدی است")
        if A.dtype.kind in "iub":
            err("decomposition",
                "A از نوع single یا double است؛ "
                f"نوع داده‌شده {A.dtype.name} است")
        datatype = "single" if A.dtype.kind == "f" \
            and A.dtype.itemsize == 4 or \
            A.dtype.kind == "c" and A.dtype.itemsize == 8 \
            else "double"
        A = A.astype(complex if np.iscomplexobj(A) else float)
        typ = "auto"
        flag = None
        check_condition = True
        rank_tol = None
        rest = list(a[1:])
        # positional type / triangular flag
        while rest:
            t = rest[0] if isinstance(rest[0], str) \
                else text_of(rest[0])
            if t is None:
                break
            key = t.strip().lower()
            if key in TYPES and typ == "auto" and flag is None:
                typ = key
                rest.pop(0)
            elif key in ("upper", "lower") and flag is None:
                flag = key
                rest.pop(0)
            elif key in ("checkcondition", "ranktolerance",
                         "banddensity", "pivottolerance"):
                break
            else:
                err("decomposition",
                    f"نوع یا گزینهٔ ناشناخته است: '{t}'؛ نوع‌ها "
                    "'auto' و 'qr' و 'cod' و 'lu' و 'ldl' و "
                    "'chol' و 'triangular' و "
                    "'permutedTriangular' و 'banded' و "
                    "'hessenberg' و 'diagonal' هستند")
        if flag is not None and typ not in ("ldl", "chol",
                                            "triangular"):
            err("decomposition",
                "پرچم 'upper'/'lower' فقط برای نوع‌های 'ldl' و "
                "'chol' و 'triangular' است")
        while rest:
            if len(rest) < 2:
                err("decomposition",
                    "گزینهٔ نام‌مقدار مقدار می‌خواهد")
            t = rest[0] if isinstance(rest[0], str) \
                else text_of(rest[0])
            if t is None:
                err("decomposition",
                    f"آرگومان ناشناخته است: {rest[0]!r}")
            key = t.strip().lower()
            value = rest[1]
            if key == "checkcondition":
                try:
                    arr = np.asarray(value)
                except (TypeError, ValueError):
                    arr = np.zeros(0)
                if arr.size != 1:
                    err("decomposition",
                        "'CheckCondition' مقدار منطقی می‌خواهد")
                check_condition = bool(arr.ravel()[0])
            elif key == "ranktolerance":
                try:
                    arr = np.asarray(value, dtype=float)
                except (TypeError, ValueError):
                    err("decomposition",
                        "'RankTolerance' عدد نامنفی است")
                if arr.size != 1 or arr.ravel()[0] < 0:
                    err("decomposition",
                        "'RankTolerance' عدد نامنفی است")
                rank_tol = float(arr.ravel()[0])
            elif key in ("banddensity", "pivottolerance"):
                # sparse-solver knobs in MATLAB; accepted and
                # inert here because factors are dense
                pass
            else:
                err("decomposition",
                    f"گزینهٔ ناشناخته است: '{t}'")
            rest = rest[2:]
        resolved, cells = factorise("decomposition", A, typ,
                                    flag, rank_tol)
        return make_obj(resolved, cells[0], cells, datatype,
                        is_sparse, check_condition)

    def b_is_ill_conditioned(it, a):
        if len(a) != 1 or d_of(a[0]) is None:
            err("isIllConditioned",
                "isIllConditioned(d) شیء decomposition می‌خواهد")
        info = d_of(a[0])
        A = info["A"]
        if A.size == 0:
            return np.array([[False]])
        if not np.all(np.isfinite(A)):
            return np.array([[True]])
        cond = np.linalg.cond(A)
        return np.array([[bool(not np.isfinite(cond)
                                or cond > 1e10)]])

    S["decomposition"] = (
        b_decomposition,
        "d = decomposition(A)  یا  d = decomposition(A,type)\n"
        "تجزیهٔ قابل استفادهٔ دوبارهٔ ماتریس ضرایب برای حل "
        "Ax=b با d\\b و xA=b با b/d؛ نوع خودکار یا یکی از 'qr' و "
        "'cod' و 'lu' و 'ldl' و 'chol' و 'triangular' و "
        "'permutedTriangular' و 'banded' و 'hessenberg' و "
        "'diagonal' است و پرچم 'upper'/'lower' برای 'ldl' و "
        "'chol' و 'triangular' و گزینه‌های 'CheckCondition' و "
        "'RankTolerance' پذیرفته می‌شوند. ویژگی‌ها: Type و "
        "MatrixSize و CheckCondition و Datatype و "
        "IsConjugateTransposed و IsReal و IsSparse و "
        "ScaleFactor؛ d' و ‎-d و c*d و d/c نیز کار می‌کنند.\n"
        "مثال: d=decomposition([1 2;3 4]); x=d\\[5;11]",
        (-1, 1), CAT)
    S["isIllConditioned"] = (
        b_is_ill_conditioned,
        "tf = isIllConditioned(d)\n"
        "درست است اگر ماتریس زیربنای شیء decomposition بدشرط "
        "باشد (عدد شرطی بزرگ‌تر از 1e10 یا تکین).\n"
        "مثال: d=decomposition(hilb(8)); tf=isIllConditioned(d)",
        (1, 1), CAT)

    # ---------------------------------------------------- operators
    def scalar_of(v):
        if isinstance(v, (StructArray, CellArray, str)):
            return None
        try:
            arr = as_array(v)
        except EvalError:
            return None
        if isinstance(arr, np.ndarray) and arr.size == 1 \
                and arr.dtype.kind in "fc":
            return complex(arr.ravel()[0])
        return None

    def binop_hook(op, x, y):
        ix, iy = d_of(x), d_of(y)
        if ix is not None or iy is not None:
            if op == "\\" and ix is not None:
                return mldivide_d(ix, y)
            if op == "/" and iy is not None:
                c = scalar_of(x)
                if c is not None and iy["A"].shape[0] != 1:
                    # c/d is not a documented form; b/d needs a
                    # row block, a bare scalar only fits 1-row A
                    err("decomposition",
                        "صورت مستند b/d است؛ b باید بلوک سطری "
                        "باشد، نه اسکالر")
                return mrdivide_d(iy, x)
            if op == "*" and ix is not None \
                    and scalar_of(y) is not None:
                return copy_obj(ix, scale=ix["scale"]
                                * scalar_of(y))
            if op == "*" and iy is not None \
                    and scalar_of(x) is not None:
                return copy_obj(iy, scale=iy["scale"]
                                * scalar_of(x))
            if op == "/" and ix is not None \
                    and scalar_of(y) is not None:
                if scalar_of(y) == 0:
                    err("decomposition", "تقسیم شیء بر صفر")
                return copy_obj(ix, scale=ix["scale"]
                                / scalar_of(y))
            if op in ("==", "~=") and ix is not None \
                    and iy is not None:
                same = x is y
                return np.array([[same if op == "=="
                                   else not same]])
            err("decomposition",
                f"عملگر {op} روی شیء decomposition کار نمی‌کند؛ "
                "صورت‌های مستند d\\b و b/d و c*d و d/c و ‎-d و "
                "d' هستند")
        return None

    def unop_hook(op, v):
        info = d_of(v)
        if info is not None:
            if op == "-":
                return copy_obj(info, scale=-info["scale"])
            if op == "+":
                return copy_obj(info)
            err("decomposition",
                f"عملگر یکانی {op} روی شیء decomposition کار "
                "نمی‌کند")
        return None

    def transpose_hook(v, conjugate):
        info = d_of(v)
        if info is not None:
            if conjugate:
                return copy_obj(
                    info, transposed=not info["transposed"])
            # plain transpose: rebuild on A.' with the same type
            # when it still applies, else auto
            A = info["A"].T * info["scale"]
            try:
                resolved, cells = factorise(
                    "decomposition", A, info["type"].lower(),
                    None, None)
            except EvalError:
                resolved, cells = factorise(
                    "decomposition", A, "auto", None, None)
            d = info["fields"]
            return make_obj(
                resolved, cells[0], cells,
                d.get("Datatype", "double"),
                bool(np.asarray(d.get("IsSparse", False))
                     .ravel()[0]),
                bool(np.asarray(d.get("CheckCondition", True))
                     .ravel()[0]))
        return None

    # Append-only struct-operator hook lists (mr.py step 1204):
    # the legacy single-assignment slots are overwritten without
    # chaining by ext_compat333/497, which sort after this
    # module, so registering through the slots would be dead.
    for _slot, _hook in (("_STRUCT_BINOP_HOOKS", binop_hook),
                         ("_STRUCT_UNOP_HOOKS", unop_hook),
                         ("_STRUCT_TRANSPOSE_HOOKS",
                          transpose_hook)):
        _hooks = getattr(_mr, _slot, None)
        if _hooks is None:
            _hooks = []
            setattr(_mr, _slot, _hooks)
        if _hook not in _hooks:
            _hooks.append(_hook)

    # --------------------------- mldivide/mrdivide/rank/rcond
    if not getattr(_mr, "_compat1204_installed", False):
        _mr._compat1204_installed = True
        orig_call_named = _mr.Interpreter.call_named

        def call_named(self, name, args, requested=1):
            if name in ("mldivide", "mrdivide", "rank", "rcond") \
                    and args and (d_of(args[0]) is not None
                                  or (name == "mrdivide"
                                      and len(args) > 1
                                      and d_of(args[1])
                                      is not None)) \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                info = d_of(args[0])
                if name == "mldivide":
                    if len(args) != 2:
                        err(name, "mldivide(d,B) دو ورودی "
                                  "می‌خواهد")
                    return mldivide_d(info, args[1])
                if name == "mrdivide":
                    if len(args) != 2:
                        err(name, "mrdivide(B,d) دو ورودی "
                                  "می‌خواهد")
                    if d_of(args[1]) is not None:
                        return mrdivide_d(d_of(args[1]), args[0])
                    # mrdivide(d, c): the d/c scaled form
                    c = scalar_of(args[1])
                    if c is None or c == 0:
                        err(name, "mrdivide(B,d): آرگومان دوم "
                                  "شیء decomposition است")
                    return copy_obj(info,
                                    scale=info["scale"] / c)
                if name == "rank":
                    if len(args) != 1:
                        err(name, "rank(d) فقط صورت تک‌ورودی "
                                  "دارد")
                    if info["type"].lower() not in ("qr", "cod"):
                        err(name, "rank(d) فقط برای نوع‌های "
                                  "'qr' و 'cod' است")
                    return np.array([[float(rank_of(info)[0])]])
                # rcond
                if len(args) != 1:
                    err(name, "rcond(d) یک ورودی می‌خواهد")
                if info["type"].lower() in ("qr", "cod"):
                    err(name, "rcond(d) برای نوع‌های 'qr' و "
                              "'cod' نیست")
                A = info["A"]
                if A.size == 0 or not np.all(np.isfinite(A)):
                    return np.array([[0.0]])
                cond1 = np.linalg.cond(A, 1)
                return np.array([[0.0 if not np.isfinite(cond1)
                                   or cond1 == 0
                                   else 1.0 / cond1]])
            return orig_call_named(self, name, args, requested)

        _mr.Interpreter.call_named = call_named

    return S
