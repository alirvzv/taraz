"""Plan-2 step 337 (Lane 1): geometry defects D1-D9 from
fuzz334-fa.md (1399 mismatches / 35674 elements after
ext_fuzz334).  Every form already exact delegates to the
captured original; witnesses are scipy.spatial, closed forms
and the documented MathWorks contracts, checked in
test_compat337.py.

D1  delaunayTriangulation returns the documented object
    (Points / ConnectivityList / Constraints), 2-D and 3-D,
    x,y and x,y,z forms, and constrained 2-D form
    (segment insertion + Lawson flips; constraint edges are
    present and never flipped).  isConstrained is the one
    new name.  voronoiDiagram(DT) gives [V,R] with the Inf
    vertex first; isInterior(DT) flags triangles inside the
    constrained region.  REJECTED in part: the fuzz harness
    compares ConnectivityList rows vertex-sorted; MathWorks
    rows are the triangle vertex IDs in (counterclockwise)
    orientation order, so orientation is kept and that exact
    row order is not reproduced.  The invented legacy
    [T,info] two-output form is retained behind the object
    contract (single output is always the object).
D2  voronoi(x,y[,tri]) returns one column per ridge with an
    Inf endpoint on every unbounded ridge (scipy.spatial
    Voronoi ridges), not only the finite edges.
D3  intersect / union / xor / buffer dispatch on polyshape
    (boolean engine of ext_fuzz334 via polybool/polybuffer;
    buffer JointType round/miter/square).  Set/logical/
    signal forms delegate unchanged.
D4  Object forms freeBoundary(TR) (boundary loop order,
    [F,P]), neighbors(TR[,ID]) (NaN on the boundary),
    circumcenter / incenter(TR[,ID]), pointLocation(TR,Q)
    and pointLocation(TR,x,y).
D5  pointLocation outside index is NaN, not 0 (barycentric
    row already NaN), matching tsearchn.
D6  convhull 'Simplify' name-value: true removes collinear
    boundary points, false (the documented default) keeps
    every boundary point, inserted in hull order.
D7  isinterior(pg,x,y) outputs keep the shape of x.
D8  pdist / pdist2 custom distance handle distfun(ZI,ZJ)
    (ZI 1-by-n, ZJ m-by-n, m-by-1 out; called per pair so
    both the documented vectorised form and the scalar-pair
    form work), extra arguments forwarded, pdist2
    'Smallest'/'Largest' honoured with a handle.
D9  area / perimeter on alphaShape: included-triangle area
    minus the circular segment of every boundary edge
    (arc bulges into the shape), perimeter the sum of the
    boundary arc lengths; alpha=Inf is the convex hull.

One new builtin name: isConstrained.  Invalid input raises
EvalError, never a raw Python error.
"""

import math

import numpy as np


def _cross2(a, b):
    """2-D cross product scalar (np.cross dropped 2-D inputs
    in NumPy 2.0)."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    lazy_import = H["lazy_import"]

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

    def delegate(name, it, a):
        return ORIG[name](it, list(a))

    def nout(it):
        return it._nout_stack[-1] if getattr(
            it, "_nout_stack", None) else 1

    def delegate_n(name, it, a, n):
        """Call the captured original asking for n outputs."""
        class _It:
            _nout_stack = [n]
            output = getattr(it, "output", [])
            _rng = getattr(it, "_rng", None)
            _rng_seed = getattr(it, "_rng_seed", None)
        got = ORIG[name](_It(), list(a))
        if isinstance(got, tuple):
            return list(got)
        return [got]

    # ---------- value helpers ----------
    def arr(v):
        if text_of(v) is not None:
            return None
        try:
            a = H["as_array"](v)
        except EvalError:
            return None
        return a if isinstance(a, np.ndarray) else None

    def scalar(v):
        a = arr(v)
        if a is None or a.size != 1 or np.iscomplexobj(a):
            return None
        return float(np.real(a.ravel()[0]))

    def text(v):
        t = text_of(v)
        return t if isinstance(t, str) else None

    def fields(v):
        if isinstance(v, StructArray) and v.size == 1:
            return v.data[0][0]
        return None

    def make_struct(d):
        return StructArray(list(d.keys()), [[dict(d)]])

    def is_poly(v):
        d = fields(v)
        return d is not None and "Vertices" in d \
            and "NumRegions" in d

    def is_tri(v):
        d = fields(v)
        return d is not None and "Points" in d \
            and "ConnectivityList" in d

    def is_alpha(v):
        d = fields(v)
        return d is not None and "Points" in d \
            and "Alpha" in d and "Vertices" not in d

    def points_of(name, v, dims=(2, 3)):
        a = arr(v)
        if a is None or a.ndim != 2 or np.iscomplexobj(a) \
                or a.shape[1] not in dims or a.shape[0] == 0 \
                or not np.all(np.isfinite(a)):
            err(name, "ماتریس نقاط متناهی n×d می‌خواهد")
        return a.astype(float)

    def tri_of(name, v):
        d = fields(v)
        if d is None or not is_tri(v):
            err(name, "triangulation یا delaunayTriangulation "
                      "می‌خواهد")
        P = points_of(name, d["Points"])
        T = arr(d["ConnectivityList"])
        if T is None or T.ndim != 2 or T.shape[1] < 3 \
                or not np.all(np.isfinite(T)) \
                or np.any(T != np.round(T)) \
                or (T.size and (np.min(T) < 1
                                or np.max(T) > len(P))):
            err(name, "ConnectivityList اندیس‌های معتبر "
                      "می‌خواهد")
        return P, T.astype(int), d

    def sc(x):
        return np.array([[float(x)]])

    # ---------- D1: delaunayTriangulation ----------
    def _signed_area2(P, t):
        a, b, c = P[t[0]], P[t[1]], P[t[2]]
        return float(_cross2(b - a, c - a))

    def _orient_tri(P, t):
        t = list(t)
        if _signed_area2(P, t) < 0:
            t[1], t[2] = t[2], t[1]
        return tuple(t)

    def _ear_clip(P, poly):
        """Triangulate a simple CCW polygon (vertex indices)."""
        poly = list(poly)
        # drop consecutive duplicates / closing repeat
        cleaned = []
        for v in poly:
            if not cleaned or cleaned[-1] != v:
                cleaned.append(v)
        if len(cleaned) > 1 and cleaned[0] == cleaned[-1]:
            cleaned.pop()
        poly = cleaned
        tris = []
        guard = 0
        while len(poly) > 3:
            guard += 1
            if guard > 10000:
                err("delaunayTriangulation",
                    "قید مثلث‌بندی‌پذیر نیست")
            ear_found = False
            m = len(poly)
            for i in range(m):
                prev, cur, nxt = (poly[i - 1], poly[i],
                                  poly[(i + 1) % m])
                if _signed_area2(P, (prev, cur, nxt)) <= 1e-14:
                    continue
                # no other polygon vertex inside the ear
                inside = False
                for v in poly:
                    if v in (prev, cur, nxt):
                        continue
                    q = P[v]
                    d1 = _cross2(P[cur] - P[prev], q - P[prev])
                    d2 = _cross2(P[nxt] - P[cur], q - P[cur])
                    d3 = _cross2(P[prev] - P[nxt], q - P[nxt])
                    if d1 > 1e-12 and d2 > 1e-12 and d3 > 1e-12:
                        inside = True
                        break
                if inside:
                    continue
                tris.append((prev, cur, nxt))
                poly.pop(i)
                ear_found = True
                break
            if not ear_found:
                # collinear vertex removal, else give up
                removed = False
                for i in range(len(poly)):
                    prev, cur, nxt = (poly[i - 1], poly[i],
                                      poly[(i + 1) % len(poly)])
                    if abs(_signed_area2(
                            P, (prev, cur, nxt))) <= 1e-14:
                        poly.pop(i)
                        removed = True
                        break
                if not removed:
                    err("delaunayTriangulation",
                        "قید مثلث‌بندی‌پذیر نیست")
        if len(poly) == 3 and _signed_area2(P, poly) > 1e-14:
            tris.append(tuple(poly))
        return tris

    def _seg_tri_interior(P, a, b, t):
        """True if open segment a-b meets triangle interior."""
        pa, pb = P[a], P[b]
        d = pb - pa
        t0, t1 = 0.0, 1.0
        for i in range(3):
            u = P[t[i]]
            e = P[t[(i + 1) % 3]] - u
            # inside half-plane: cross(e, x-u) >= 0 (CCW tri)
            c0 = _cross2(e, pa - u)
            c1 = _cross2(e, d)
            if abs(c1) < 1e-15:
                if c0 < -1e-12:
                    return False
                continue
            tt = -c0 / c1
            if c1 > 0:
                t0 = max(t0, tt)
            else:
                t1 = min(t1, tt)
            if t0 >= t1:
                return False
        if t1 - t0 <= 1e-12:
            return False
        mid = pa + 0.5 * (t0 + t1) * d
        # midpoint strictly inside?
        for i in range(3):
            u = P[t[i]]
            e = P[t[(i + 1) % 3]] - u
            if _cross2(e, mid - u) <= 1e-12:
                return False
        return True

    def _insert_constraint(P, tris, a, b):
        edges = set()
        for t in tris:
            for i in range(3):
                edges.add(tuple(sorted((t[i], t[(i + 1) % 3]))))
        if tuple(sorted((a, b))) in edges:
            return tris
        hit = [t for t in tris
               if _seg_tri_interior(P, a, b, t)]
        if not hit:
            err("delaunayTriangulation",
                "قید در مثلث‌بندی جا نمی‌شود")
        hit_set = set(hit)
        count = {}
        for t in hit:
            for i in range(3):
                e = tuple(sorted((t[i], t[(i + 1) % 3])))
                count[e] = count.get(e, 0) + 1
        adj = {}
        for e, c in count.items():
            if c == 1:
                adj.setdefault(e[0], []).append(e[1])
                adj.setdefault(e[1], []).append(e[0])
        if a not in adj or b not in adj:
            err("delaunayTriangulation",
                "قید در مثلث‌بندی جا نمی‌شود")
        # walk the cavity loop from a to b (two chains)
        def chain(first_step):
            path = [a, first_step]
            prev, cur = a, first_step
            while cur != b:
                nxts = [w for w in adj.get(cur, [])
                        if w != prev]
                if not nxts:
                    err("delaunayTriangulation",
                        "قید در مثلث‌بندی جا نمی‌شود")
                prev, cur = cur, nxts[0]
                path.append(cur)
                if len(path) > len(adj) + 2:
                    err("delaunayTriangulation",
                        "قید در مثلث‌بندی جا نمی‌شود")
            return path
        starts = adj[a]
        if len(starts) < 2:
            err("delaunayTriangulation",
                "قید در مثلث‌بندی جا نمی‌شود")
        chains = [chain(starts[0]), chain(starts[1])]
        new_tris = [t for t in tris if t not in hit_set]
        for ch in chains:
            if len(ch) < 2:
                continue
            poly = list(ch)  # a .. b, closed by segment b-a
            area2 = sum(
                _cross2(P[poly[i]], P[poly[(i + 1) % len(poly)]])
                for i in range(len(poly)))
            if abs(area2) <= 1e-14:
                continue
            if area2 < 0:
                poly = poly[::-1]
            new_tris.extend(_ear_clip(P, poly))
        return new_tris

    def _incircle(P, t, q):
        """Positive if q inside circumcircle of CCW triangle t."""
        a, b, c = P[t[0]] - P[q], P[t[1]] - P[q], P[t[2]] - P[q]
        det = (np.sum(a ** 2) * _cross2(b, c)
               - np.sum(b ** 2) * _cross2(a, c)
               + np.sum(c ** 2) * _cross2(a, b))
        return float(det)

    def _lawson_flips(P, tris, constrained):
        tris = list(tris)
        for _ in range(10000):
            emap = {}
            for ti, t in enumerate(tris):
                for i in range(3):
                    e = tuple(sorted((t[i], t[(i + 1) % 3])))
                    emap.setdefault(e, []).append(
                        (ti, t[(i + 2) % 3]))
            flipped = False
            for e, lst in emap.items():
                if len(lst) != 2 or e in constrained:
                    continue
                (t1, o1), (t2, o2) = lst
                # convex quadrilateral: o1-o2 crosses e
                def seg_cross(p1, p2, p3, p4):
                    d1 = _cross2(p2 - p1, p3 - p1)
                    d2 = _cross2(p2 - p1, p4 - p1)
                    d3 = _cross2(p4 - p3, p1 - p3)
                    d4 = _cross2(p4 - p3, p2 - p3)
                    return ((d1 > 0) != (d2 > 0)
                            and (d3 > 0) != (d4 > 0)
                            and min(abs(d1), abs(d2),
                                    abs(d3), abs(d4)) > 1e-14)
                if not seg_cross(P[o1], P[o2], P[e[0]], P[e[1]]):
                    continue
                if _incircle(P, tris[t1], o2) > 1e-12:
                    nt1 = _orient_tri(P, (o1, o2, e[0]))
                    nt2 = _orient_tri(P, (o2, o1, e[1]))
                    if abs(_signed_area2(P, nt1)) <= 1e-14 \
                            or abs(_signed_area2(P, nt2)) <= 1e-14:
                        continue
                    tris[t1], tris[t2] = nt1, nt2
                    flipped = True
                    break
            if not flipped:
                return tris
        return tris

    def _split_constraints(P, cons):
        """Split constraints at collinear interior points;
        return set of undirected subsegment edges (0-based)."""
        out = set()
        for a, b in cons:
            pa, pb = P[a], P[b]
            d = pb - pa
            L2 = float(d @ d)
            on = [(0.0, a), (1.0, b)]
            for v in range(len(P)):
                if v in (a, b):
                    continue
                t = float((P[v] - pa) @ d) / L2
                if 1e-12 < t < 1 - 1e-12:
                    proj = pa + t * d
                    if np.linalg.norm(P[v] - proj) <= 1e-10 * \
                            max(1.0, math.sqrt(L2)):
                        on.append((t, v))
            on.sort()
            for (_, u), (_, w) in zip(on, on[1:]):
                if u != w:
                    out.add(tuple(sorted((u, w))))
        return out

    def _check_constraint_crossings(P, cons):
        for i in range(len(cons)):
            a, b = cons[i]
            for j in range(i + 1, len(cons)):
                c, d = cons[j]
                if len({a, b, c, d}) < 4:
                    continue
                d1 = _cross2(P[b] - P[a], P[c] - P[a])
                d2 = _cross2(P[b] - P[a], P[d] - P[a])
                d3 = _cross2(P[d] - P[c], P[a] - P[c])
                d4 = _cross2(P[d] - P[c], P[b] - P[c])
                if ((d1 > 1e-12) != (d2 > 1e-12)
                        and abs(d1) > 1e-12 and abs(d2) > 1e-12
                        and (d3 > 1e-12) != (d4 > 1e-12)
                        and abs(d3) > 1e-12 and abs(d4) > 1e-12):
                    err("delaunayTriangulation",
                        "قیدها یکدیگر را قطع می‌کنند")

    def dt_fn(it, a):
        name = "delaunayTriangulation"
        if len(a) == 0:
            return make_struct({
                "Points": np.zeros((0, 2)),
                "ConnectivityList": np.zeros((0, 3)),
                "Constraints": np.zeros((0, 2))})
        P = None
        cons = None
        legacy_form = False
        if len(a) == 1:
            P = points_of(name, a[0])
            legacy_form = True
        elif len(a) == 2:
            A, B = arr(a[0]), arr(a[1])
            if A is not None and B is not None \
                    and A.ndim == 2 and B.ndim == 2 \
                    and min(A.shape) == 1 and min(B.shape) == 1 \
                    and A.size == B.size:
                P = np.column_stack([A.ravel(), B.ravel()])
                if not np.all(np.isfinite(P)) \
                        or np.iscomplexobj(P):
                    err(name, "مختصات متناهی‌اند")
                P = P.astype(float)
            else:
                P = points_of(name, a[0], dims=(2,))
                cons = a[1]
        elif len(a) == 3:
            A, B, C = arr(a[0]), arr(a[1]), arr(a[2])
            if A is not None and B is not None \
                    and min(A.shape) == 1 and min(B.shape) == 1 \
                    and A.size == B.size:
                if C is not None and C.ndim == 2 \
                        and min(C.shape) == 1 \
                        and C.size == A.size:
                    P = np.column_stack(
                        [A.ravel(), B.ravel(), C.ravel()])
                    if not np.all(np.isfinite(P)):
                        err(name, "مختصات متناهی‌اند")
                    P = P.astype(float)
                else:
                    P = np.column_stack([A.ravel(), B.ravel()])
                    if not np.all(np.isfinite(P)):
                        err(name, "مختصات متناهی‌اند")
                    P = P.astype(float)
                    cons = a[2]
            else:
                err(name, "delaunayTriangulation(P) یا "
                          "delaunayTriangulation(x,y) یا "
                          "delaunayTriangulation(P,C) می‌خواهد")
        else:
            err(name, "ورودی بیش از اندازه است")
        if nout(it) >= 2:
            # legacy invented [T,info] form, P only
            if legacy_form and cons is None:
                return delegate(name, it, a)
            err(name, "خروجی بیش از اندازه است؛ جسم یک خروجی "
                      "دارد")
        if len(P) < P.shape[1] + 1:
            err(name, "دست‌کم d+1 نقطه می‌خواهد")
        if len(np.unique(P, axis=0)) != len(P):
            err(name, "نقطهٔ تکراری نمی‌شود")
        cons_list = []
        if cons is not None:
            C = arr(cons)
            if C is None or C.ndim != 2 or C.shape[1] != 2 \
                    or np.iscomplexobj(C) \
                    or not np.all(np.isfinite(C)) \
                    or np.any(C != np.round(C)) \
                    or (C.size and (np.min(C) < 1
                                    or np.max(C) > len(P))):
                err(name, "Constraints ماتریس m×2 اندیس "
                          "نقاط است")
            for row in C.astype(int):
                if row[0] == row[1]:
                    err(name, "قید دو سر جدا می‌خواهد")
                cons_list.append((int(row[0]) - 1,
                                  int(row[1]) - 1))
            if P.shape[1] != 2:
                err(name, "قید فقط دوبعدی است")
        spatial = lazy_import("scipy.spatial")
        try:
            tri = spatial.Delaunay(P)
        except Exception:
            err(name, "پیکربندی نقاط تبهگن است")
        simplices = [tuple(int(v) for v in s)
                     for s in tri.simplices]
        if P.shape[1] == 2:
            simplices = [_orient_tri(P, t) for t in simplices]
            if any(abs(_signed_area2(P, t)) <= 1e-14
                   for t in simplices):
                err(name, "پیکربندی نقاط تبهگن است")
            if cons_list:
                _check_constraint_crossings(P, cons_list)
                sub = _split_constraints(P, cons_list)
                tris = simplices
                for e in sorted(sub):
                    tris = _insert_constraint(P, tris, e[0], e[1])
                tris = _lawson_flips(P, tris, sub)
                have = set()
                for t in tris:
                    for i in range(3):
                        have.add(tuple(sorted(
                            (t[i], t[(i + 1) % 3]))))
                if not sub <= have:
                    err(name, "قید در مثلث‌بندی جا نشد")
                simplices = tris
        else:
            oriented = []
            for t in simplices:
                M = np.column_stack(
                    [P[t[1]] - P[t[0]], P[t[2]] - P[t[0]],
                     P[t[3]] - P[t[0]]])
                if np.linalg.det(M) < 0:
                    t = (t[0], t[2], t[1], t[3])
                oriented.append(t)
            simplices = oriented
        conn = np.array(simplices, float) + 1
        cons_arr = (np.array(cons_list, float) + 1
                    if cons_list else np.zeros((0, 2)))
        return make_struct({
            "Points": P,
            "ConnectivityList": conn,
            "Constraints": cons_arr})

    def is_constrained_fn(it, a):
        name = "isConstrained"
        if not 1 <= len(a) <= 2 or not is_tri(a[0]):
            err(name, "isConstrained(DT) یا "
                      "isConstrained(DT,E) می‌خواهد")
        P, T, d = tri_of(name, a[0])
        cons = []
        if "Constraints" in d:
            C = arr(d["Constraints"])
            if C is not None and C.size:
                if C.ndim != 2 or C.shape[1] != 2:
                    err(name, "Constraints ماتریس m×2 است")
                cons = [(int(r[0]) - 1, int(r[1]) - 1)
                        for r in C]
        sub = _split_constraints(P, cons) if cons else set()
        orig = {tuple(sorted(e)) for e in cons}
        if len(a) == 2:
            E = arr(a[1])
            if E is None or E.ndim != 2 or E.shape[1] != 2 \
                    or np.any(E != np.round(E)) \
                    or (E.size and (np.min(E) < 1
                                    or np.max(E) > len(P))):
                err(name, "E ماتریس m×2 اندیس نقاط است")
            out = [tuple(sorted((int(r[0]) - 1,
                                  int(r[1]) - 1)))
                   in (sub | orig) for r in E]
            return np.array(out, bool).reshape(-1, 1)
        edges = sorted({tuple(sorted((int(t[i]),
                                       int(t[(i + 1) % len(t)]))))
                        for t in T - 1
                        for i in range(len(t))})
        return np.array([e in sub for e in edges],
                        bool).reshape(-1, 1)

    def voronoi_diagram_fn(it, a):
        name = "voronoiDiagram"
        if a and is_tri(a[0]):
            if len(a) != 1:
                err(name, "voronoiDiagram(DT) می‌خواهد")
            P, _T, _d = tri_of(name, a[0])
            spatial = lazy_import("scipy.spatial")
            try:
                vor = spatial.Voronoi(P)
            except Exception:
                err(name, "پیکربندی نقاط تبهگن است")
            V = np.vstack([np.full((1, P.shape[1]), np.inf),
                           vor.vertices])
            cells = []
            for i in range(len(P)):
                region = vor.regions[vor.point_region[i]]
                idx = [1 if v == -1 else v + 2 for v in region]
                cells.append([np.array([idx], float)
                              if idx else np.zeros((1, 0))])
            if nout(it) >= 2:
                return multi_out(it, [V, CellArray(cells)])
            return V
        return delegate(name, it, a)

    def is_interior_obj_fn(it, a):
        name = "isInterior"
        if len(a) == 1 and is_tri(a[0]):
            P, T, d = tri_of(name, a[0])
            cons = []
            if "Constraints" in d:
                C = arr(d["Constraints"])
                if C is not None and C.size:
                    cons = [(int(r[0]) - 1, int(r[1]) - 1)
                            for r in C]
            if not cons:
                return np.ones((len(T), 1), bool)
            sub = _split_constraints(P, cons)
            # flood from outside across non-constraint edges
            emap = {}
            for ti, t in enumerate(T - 1):
                for i in range(len(t)):
                    e = tuple(sorted((int(t[i]),
                                      int(t[(i + 1) % len(t)]))))
                    emap.setdefault(e, []).append(ti)
            outside = set()
            # flood from the virtual outer face: enter only
            # across hull edges that are not constraints
            stack = [lst[0] for e, lst in emap.items()
                     if len(lst) == 1 and e not in sub]
            seen = set(stack)
            while stack:
                ti = stack.pop()
                outside.add(ti)
                t = T[ti] - 1
                for i in range(len(t)):
                    e = tuple(sorted((int(t[i]),
                                      int(t[(i + 1) % len(t)]))))
                    if e in sub:
                        continue
                    for nb in emap.get(e, []):
                        if nb not in seen:
                            seen.add(nb)
                            stack.append(nb)
            return np.array(
                [[ti not in outside] for ti in range(len(T))],
                bool)
        return delegate(name, it, a)

    # ---------- D2: voronoi ----------
    def voronoi_fn(it, a):
        name = "voronoi"
        if len(a) == 3 and text(a[2]) is not None:
            return delegate(name, it, a)
        if not 2 <= len(a) <= 3:
            err(name, "voronoi(x,y) می‌خواهد")
        x, y = arr(a[0]), arr(a[1])
        if x is None or y is None or x.size != y.size \
                or min(x.shape) != 1 or min(y.shape) != 1 \
                or np.iscomplexobj(x) or np.iscomplexobj(y) \
                or not np.all(np.isfinite(x)) \
                or not np.all(np.isfinite(y)):
            err(name, "x و y بردار متناهی هم‌طول‌اند")
        P = np.column_stack([x.ravel(), y.ravel()]).astype(float)
        if len(P) < 3:
            err(name, "دست‌کم سه نقطه می‌خواهد")
        if len(np.unique(P, axis=0)) != len(P):
            err(name, "نقطهٔ تکراری نمی‌شود")
        cols = []
        if len(a) == 3:
            T = arr(a[2])
            if T is None or T.ndim != 2 or T.shape[1] != 3 \
                    or np.any(T != np.round(T)) \
                    or np.min(T) < 1 or np.max(T) > len(P):
                err(name, "tri ماتریس مثلث‌های اندیسی است")
            centres = []
            for t in T.astype(int) - 1:
                centres.append(_circumcentre(P[t], name))
            centres = np.array(centres)
            emap = {}
            for ti, t in enumerate(T.astype(int) - 1):
                for i in range(3):
                    e = tuple(sorted((int(t[i]),
                                      int(t[(i + 1) % 3]))))
                    emap.setdefault(e, []).append(ti)
            for e, lst in sorted(emap.items()):
                if len(lst) == 2:
                    cols.append((centres[lst[0]],
                                 centres[lst[1]]))
                else:
                    cols.append((centres[lst[0]],
                                 np.array([np.inf, np.inf])))
        else:
            spatial = lazy_import("scipy.spatial")
            try:
                vor = spatial.Voronoi(P)
            except Exception:
                err(name, "پیکربندی نقاط تبهگن است")
            for r in vor.ridge_vertices:
                ends = []
                for v in r:
                    ends.append(
                        np.array([np.inf, np.inf]) if v == -1
                        else vor.vertices[v])
                cols.append(tuple(ends))
        if not cols:
            err(name, "پیکربندی نقاط تبهگن است")
        vx = np.array([[c[0][0], c[1][0]] for c in cols]).T
        vy = np.array([[c[0][1], c[1][1]] for c in cols]).T
        return multi_out(it, [vx, vy])

    def _circumcentre(verts, name):
        """Circumcentre of a simplex (2-D/3-D) or 3-D triangle."""
        verts = np.asarray(verts, float)
        if verts.shape == (3, 3):
            a, b, c = verts
            ab, ac = b - a, c - a
            n = np.cross(ab, ac)
            nn = float(n @ n)
            if nn <= 1e-28:
                err(name, "مثلث تبهگن است")
            return a + (np.sum(ac ** 2) * np.cross(n, ab)
                        + np.sum(ab ** 2) * np.cross(ac, n)) \
                / (2 * nn)
        # solve |x-v0| = |x-vi|  <=>  2(vi-v0).x = |vi|^2-|v0|^2
        A = 2 * (verts[1:] - verts[0])
        rhs = np.sum(verts[1:] ** 2, axis=1) \
            - np.sum(verts[0] ** 2)
        try:
            return np.linalg.solve(A, rhs)
        except np.linalg.LinAlgError:
            err(name, "سیمپلکس تبهگن است")

    # ---------- D3: polyshape boolean methods ----------
    def _empty_poly():
        return make_struct({
            "Vertices": np.zeros((0, 2)),
            "Area": sc(0), "Perimeter": sc(0),
            "NumRegions": sc(0), "NumHoles": sc(0),
            "Centroid": np.array([[np.nan, np.nan]])})

    def _poly_empty(v):
        d = fields(v)
        V = arr(d["Vertices"]) if d else None
        return V is None or V.size == 0

    def _bool_poly(it, op, a, b):
        if _poly_empty(a) or _poly_empty(b):
            if op == "intersection":
                return _empty_poly()
            if op == "union" or op == "xor":
                return b if _poly_empty(a) else a
        Va = np.asarray(fields(a)["Vertices"], float)
        Vb = np.asarray(fields(b)["Vertices"], float)
        x, y = delegate_n(
            "polybool", it,
            [op, Va[:, [0]], Va[:, [1]],
             Vb[:, [0]], Vb[:, [1]]], 2)
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        if x.size == 0:
            return _empty_poly()
        return delegate("polyshape", it, [x, y])

    def _bool_dispatch(name, op):
        def fn(it, a):
            if a and (is_poly(a[0])
                      or (len(a) > 1 and is_poly(a[1]))):
                if len(a) != 2 or not is_poly(a[0]) \
                        or not is_poly(a[1]):
                    err(name, f"{name}(pg1,pg2) دو polyshape "
                              "می‌خواهد")
                if nout(it) > 1:
                    err(name, "یک خروجی دارد")
                return _bool_poly(it, op, a[0], a[1])
            return delegate(name, it, a)
        return fn

    def _rings_of(V):
        rings, cur = [], []
        for row in np.asarray(V, float):
            if np.any(np.isnan(row)):
                if len(cur) >= 3:
                    rings.append(np.array(cur))
                cur = []
            else:
                cur.append(row)
        if len(cur) >= 3:
            rings.append(np.array(cur))
        out = []
        for r in rings:
            if len(r) > 1 and np.allclose(r[0], r[-1]):
                r = r[:-1]
            if len(r) >= 3:
                out.append(r)
        return out

    def _offset_ring(ring, dist, joint, miter_limit):
        n = len(ring)
        out = []
        for i in range(n):
            prev, cur, nxt = ring[i - 1], ring[i], \
                ring[(i + 1) % n]
            d1 = cur - prev
            d2 = nxt - cur
            d1 = d1 / np.linalg.norm(d1)
            d2 = d2 / np.linalg.norm(d2)
            n1 = np.array([d1[1], -d1[0]])
            n2 = np.array([d2[1], -d2[0]])
            p1 = cur + dist * n1
            p2 = cur + dist * n2
            cross = float(_cross2(d1, d2))
            expanding = cross * dist > 1e-14
            if not expanding:
                # contracting or straight: offset lines meet
                A = np.column_stack([d1, -d2])
                try:
                    t = np.linalg.solve(A, p2 - p1)
                    out.append(p1 + t[0] * d1)
                except np.linalg.LinAlgError:
                    out.append(p2)
            elif joint == "square":
                out.append(p1 + dist * d1)
                out.append(p2 - dist * d2)
            else:  # miter, bevel past the limit
                A = np.column_stack([d1, -d2])
                try:
                    t = np.linalg.solve(A, p2 - p1)
                    m = p1 + t[0] * d1
                except np.linalg.LinAlgError:
                    m = p2
                if miter_limit is not None and dist != 0 \
                        and np.linalg.norm(m - cur) \
                        > miter_limit * abs(dist):
                    out.append(p1)
                    out.append(p2)
                else:
                    out.append(m)
        return np.array(out)

    def buffer_fn(it, a):
        name = "buffer"
        if a and is_poly(a[0]):
            if len(a) < 2:
                err(name, "buffer(pg,d) می‌خواهد")
            d = scalar(a[1])
            if d is None or not math.isfinite(d):
                err(name, "d عدد متناهی می‌خواهد")
            joint = "round"
            miter_limit = None
            rest = list(a[2:])
            while rest:
                key = text(rest[0])
                if key is None or len(rest) < 2:
                    err(name, "جفت نام-مقدار می‌خواهد")
                if key.lower() == "jointtype":
                    joint = text(rest[1])
                    if joint is None or joint.lower() not in (
                            "round", "miter", "square"):
                        err(name, "JointType یکی از round و "
                                  "miter و square است")
                    joint = joint.lower()
                elif key.lower() == "miterlimit":
                    miter_limit = scalar(rest[1])
                    if miter_limit is None or miter_limit < 1:
                        err(name, "MiterLimit دست‌کم 1 است")
                else:
                    err(name, f"گزینهٔ ناشناخته '{key}'")
                rest = rest[2:]
            if _poly_empty(a[0]) or d == 0:
                return a[0] if d == 0 else _empty_poly()
            if joint == "round":
                return delegate("polybuffer", it, [a[0], a[1]])
            rings = _rings_of(fields(a[0])["Vertices"])
            xs, ys = [], []
            for i, r in enumerate(rings):
                if i:
                    xs.append(np.nan)
                    ys.append(np.nan)
                off = _offset_ring(r, d, joint, miter_limit)
                closed = np.vstack([off, off[:1]])
                xs.extend(closed[:, 0].tolist())
                ys.extend(closed[:, 1].tolist())
            try:
                return delegate(
                    "polyshape", it,
                    [np.array(xs).reshape(-1, 1),
                     np.array(ys).reshape(-1, 1)])
            except EvalError:
                if d < 0:
                    return _empty_poly()
                raise
        return delegate(name, it, a)

    # ---------- D4/D5: triangulation object methods ----------
    def _boundary_loops(P, T):
        """Directed boundary edges of a 2-D triangulation, in
        loop order (outer CCW, holes CW)."""
        count = {}
        for t in T:
            for i in range(3):
                e = tuple(sorted((int(t[i]),
                                  int(t[(i + 1) % 3]))))
                count[e] = count.get(e, 0) + 1
        adj = {}
        for e, c in count.items():
            if c == 1:
                adj.setdefault(e[0], []).append(e[1])
                adj.setdefault(e[1], []).append(e[0])
        loops = []
        used = set()
        for start in sorted(adj):
            for nxt in sorted(adj[start]):
                if (start, nxt) in used:
                    continue
                loop = [start]
                prev, cur = start, nxt
                used.add((start, nxt))
                used.add((nxt, start))
                while cur != start:
                    loop.append(cur)
                    cands = [w for w in adj[cur] if w != prev]
                    if not cands:
                        break
                    # at a pinch vertex take the sharpest
                    # left turn to stay on the same face
                    if len(cands) > 1:
                        d_in = P[cur] - P[prev]
                        base = math.atan2(d_in[1], d_in[0])

                        def turn(w):
                            d = P[w] - P[cur]
                            return (math.atan2(d[1], d[0])
                                    - base) % (2 * math.pi)
                        cands.sort(key=turn)
                    prev, cur = cur, cands[0]
                    used.add((prev, cur))
                    used.add((cur, prev))
                if len(loop) >= 3:
                    loops.append(loop)
        # orient by nesting depth
        def loop_area(loop):
            pts = P[[v - 1 for v in loop]]
            return 0.5 * float(np.sum(
                pts[:, 0] * np.roll(pts[:, 1], -1)
                - np.roll(pts[:, 0], -1) * pts[:, 1]))

        def inside(pt, loop):
            pts = P[[v - 1 for v in loop]]
            c = False
            for i in range(len(pts)):
                u, w = pts[i], pts[(i + 1) % len(pts)]
                if (u[1] > pt[1]) != (w[1] > pt[1]):
                    xi = u[0] + (pt[1] - u[1]) * (w[0] - u[0]) \
                        / (w[1] - u[1])
                    if pt[0] < xi:
                        c = not c
            return c
        edges = []
        for loop in loops:
            depth = sum(
                1 for other in loops if other is not loop
                and inside(P[loop[0] - 1], other))
            want_ccw = (depth % 2 == 0)
            if (loop_area(loop) > 0) != want_ccw:
                loop = loop[::-1]
            k = int(np.argmin(loop))
            loop = loop[k:] + loop[:k]
            for i in range(len(loop)):
                edges.append([loop[i],
                              loop[(i + 1) % len(loop)]])
        return np.array(edges, float) if edges \
            else np.zeros((0, 2))

    def free_boundary_fn(it, a):
        name = "freeBoundary"
        if a and is_tri(a[0]):
            if len(a) != 1:
                err(name, "freeBoundary(TR) می‌خواهد")
            P, T, _d = tri_of(name, a[0])
            if T.shape[1] == 4:
                count = {}
                faces = {}
                for t in T:
                    for i in range(4):
                        f = tuple(sorted(
                            int(t[j]) for j in range(4)
                            if j != i))
                        count[f] = count.get(f, 0) + 1
                        faces[f] = (t, i)
                out = []
                for f, c in sorted(count.items()):
                    if c != 1:
                        continue
                    t, i = faces[f]
                    face = [int(t[j]) for j in range(4)
                            if j != i]
                    # orient normal away from opposite vertex
                    n = np.cross(P[face[1] - 1] - P[face[0] - 1],
                                 P[face[2] - 1] - P[face[0] - 1])
                    if np.dot(n, P[int(t[i]) - 1]
                              - P[face[0] - 1]) > 0:
                        face[1], face[2] = face[2], face[1]
                    out.append(face)
                F = np.array(out, float) if out \
                    else np.zeros((0, 3))
            elif P.shape[1] == 2:
                F = _boundary_loops(P, T)
            else:
                # 3-D surface: directed boundary edges
                count = {}
                directed = {}
                for t in T:
                    for i in range(3):
                        e = tuple(sorted((int(t[i]),
                                          int(t[(i + 1) % 3]))))
                        count[e] = count.get(e, 0) + 1
                        directed[e] = (int(t[i]),
                                       int(t[(i + 1) % 3]))
                F = np.array(
                    [directed[e] for e in sorted(count)
                     if count[e] == 1], float)
                if F.size == 0:
                    F = np.zeros((0, 2))
            if nout(it) >= 2:
                return multi_out(it, [F, P])
            return F
        return delegate(name, it, a)

    def neighbors_fn(it, a):
        name = "neighbors"
        if a and is_tri(a[0]):
            if not 1 <= len(a) <= 2:
                err(name, "neighbors(TR,ID) می‌خواهد")
            P, T, _d = tri_of(name, a[0])
            k = T.shape[1]
            face_map = {}
            for ti, t in enumerate(T):
                for i in range(k):
                    f = tuple(sorted(int(t[j])
                                     for j in range(k)
                                     if j != i))
                    face_map.setdefault(f, []).append(ti)
            if len(a) == 2:
                ids = arr(a[1])
                if ids is None or ids.size == 0 \
                        or np.any(ids != np.round(ids)) \
                        or np.min(ids) < 1 \
                        or np.max(ids) > len(T):
                    err(name, "ID اندیس مثلث‌هاست")
                ids = [int(v) for v in ids.ravel()]
            else:
                ids = list(range(1, len(T) + 1))
            out = np.full((len(ids), k), np.nan)
            for r, idv in enumerate(ids):
                t = T[idv - 1]
                for i in range(k):
                    f = tuple(sorted(int(t[j])
                                     for j in range(k)
                                     if j != i))
                    for nb in face_map.get(f, []):
                        if nb != idv - 1:
                            out[r, i] = nb + 1
            return out
        return delegate(name, it, a)

    def _centre_fn(name, kind):
        def fn(it, a):
            if a and is_tri(a[0]):
                if not 1 <= len(a) <= 2:
                    err(name, f"{name}(TR,ID) می‌خواهد")
                P, T, _d = tri_of(name, a[0])
                if len(a) == 2:
                    ids = arr(a[1])
                    if ids is None or ids.size == 0 \
                            or np.any(ids != np.round(ids)) \
                            or np.min(ids) < 1 \
                            or np.max(ids) > len(T):
                        err(name, "ID اندیس مثلث‌هاست")
                    ids = [int(v) for v in ids.ravel()]
                else:
                    ids = list(range(1, len(T) + 1))
                centres, radii = [], []
                for idv in ids:
                    verts = P[T[idv - 1] - 1]
                    if kind == "circum":
                        c = _circumcentre(verts, name)
                        r = float(np.linalg.norm(c - verts[0]))
                    else:
                        if len(verts) == 3:
                            w = np.array([
                                np.linalg.norm(
                                    verts[(i + 1) % 3]
                                    - verts[(i + 2) % 3])
                                for i in range(3)])
                        else:
                            w = []
                            for i in range(4):
                                f = [verts[j] for j in range(4)
                                     if j != i]
                                w.append(0.5 * np.linalg.norm(
                                    np.cross(f[1] - f[0],
                                             f[2] - f[0])))
                            w = np.array(w)
                        if np.sum(w) == 0:
                            err(name, "سیمپلکس تبهگن است")
                        c = (w[:, None] * verts).sum(axis=0) \
                            / np.sum(w)
                        # inradius: volume/area relation
                        if len(verts) == 3 and P.shape[1] == 2:
                            area = abs(_signed_area2(
                                P, tuple(T[idv - 1] - 1))) / 2
                            r = 2 * area / np.sum(w)
                        elif len(verts) == 3:
                            area = 0.5 * np.linalg.norm(np.cross(
                                verts[1] - verts[0],
                                verts[2] - verts[0]))
                            r = 2 * area / np.sum(w)
                        else:
                            M = np.column_stack(
                                [verts[1] - verts[0],
                                 verts[2] - verts[0],
                                 verts[3] - verts[0]])
                            vol = abs(np.linalg.det(M)) / 6
                            r = 3 * vol / np.sum(w)
                    centres.append(c)
                    radii.append(r)
                C = np.array(centres)
                R = np.array(radii).reshape(-1, 1)
                if nout(it) >= 2:
                    return multi_out(it, [C, R])
                return C
            return delegate(name, it, a)
        return fn

    def _locate(P, T, Q):
        """(ti, bary) with NaN outside; first containing
        simplex in ConnectivityList order."""
        ti = np.full(len(Q), np.nan)
        bary = np.full((len(Q), T.shape[1]), np.nan)
        for qi, q in enumerate(Q):
            for si, t in enumerate(T):
                verts = P[t - 1]
                A = np.vstack([verts.T, np.ones(len(t))])
                rhs = np.concatenate([q, [1.0]])
                try:
                    sol = np.linalg.solve(A, rhs)
                except np.linalg.LinAlgError:
                    continue
                if np.all(sol >= -1e-10):
                    ti[qi] = si + 1
                    bary[qi] = sol
                    break
        return ti.reshape(-1, 1), bary

    def point_location_fn(it, a):
        name = "pointLocation"
        if a and is_tri(a[0]):
            P, T, _d = tri_of(name, a[0])
            if len(a) == 2:
                Q = arr(a[1])
                if Q is None or Q.ndim != 2 \
                        or Q.shape[1] != P.shape[1] \
                        or not np.all(np.isfinite(Q)):
                    err(name, "Q ماتریس نقاط پرسش n×d است")
                ti, bary = _locate(P, T, Q.astype(float))
            elif len(a) == 3 and P.shape[1] == 2:
                x, y = arr(a[1]), arr(a[2])
                if x is None or y is None \
                        or x.shape != y.shape \
                        or not np.all(np.isfinite(x)) \
                        or not np.all(np.isfinite(y)):
                    err(name, "x و y هم‌شکل و متناهی‌اند")
                Q = np.column_stack([x.ravel(), y.ravel()])
                ti, bary = _locate(P, T, Q.astype(float))
                ti = ti.reshape(x.shape)
            else:
                err(name, "pointLocation(TR,Q) یا "
                          "pointLocation(TR,x,y) می‌خواهد")
            if nout(it) >= 2:
                return multi_out(it, [ti, bary])
            return ti
        # matrix form: delegate, outside 0 -> NaN (D5)
        outs = delegate_n(name, it, a, 2)
        ti = np.asarray(outs[0], float).copy()
        ti[ti == 0] = np.nan
        if nout(it) >= 2:
            return multi_out(it, [ti, outs[1]])
        return ti

    # ---------- D6: convhull Simplify ----------
    def convhull_fn(it, a):
        name = "convhull"
        args = list(a)
        simplify = False
        if len(args) >= 2 and text(args[-2]) is not None:
            key = text(args[-2])
            if key.lower() != "simplify":
                err(name, f"گزینهٔ ناشناخته '{key}'")
            v = arr(args[-1])
            if v is None or v.size != 1:
                err(name, "Simplify مقدار منطقی می‌خواهد")
            simplify = bool(v.ravel()[0])
            args = args[:-2]
        elif args and text(args[-1]) is not None:
            err(name, "جفت نام-مقدار 'Simplify',tf می‌خواهد")
        outs = delegate_n(name, it, args, 2)
        k = np.asarray(outs[0], float)
        av = outs[1] if len(outs) > 1 else sc(0)
        # points, for collinear insertion in 2-D
        P = None
        if len(args) == 1:
            A = arr(args[0])
            if A is not None and A.ndim == 2 \
                    and A.shape[1] == 2:
                P = A.astype(float)
        elif len(args) == 2:
            x, y = arr(args[0]), arr(args[1])
            if x is not None and y is not None \
                    and x.size == y.size:
                P = np.column_stack(
                    [x.ravel(), y.ravel()]).astype(float)
        if P is not None and not simplify and k.size >= 4:
            ring = [int(v) for v in k.ravel()]
            if ring[0] == ring[-1]:
                ring = ring[:-1]
            scale = max(1.0, float(np.max(np.abs(P))))
            new_ring = []
            for i in range(len(ring)):
                u, w = ring[i], ring[(i + 1) % len(ring)]
                new_ring.append(u)
                pu, pw = P[u - 1], P[w - 1]
                d = pw - pu
                L2 = float(d @ d)
                if L2 == 0:
                    continue
                on = []
                for v in range(1, len(P) + 1):
                    if v in (u, w):
                        continue
                    t = float((P[v - 1] - pu) @ d) / L2
                    if 1e-12 < t < 1 - 1e-12:
                        proj = pu + t * d
                        if np.linalg.norm(P[v - 1] - proj) \
                                <= 1e-10 * scale:
                            on.append((t, v))
                new_ring.extend(v for _, v in sorted(on))
            k = np.array(new_ring + [new_ring[0]],
                         float).reshape(-1, 1)
        if nout(it) >= 2:
            return multi_out(it, [k, av])
        return k

    # ---------- D7: isinterior shape ----------
    def isinterior_fn(it, a):
        name = "isinterior"
        if len(a) == 3 and is_poly(a[0]):
            x, y = arr(a[1]), arr(a[2])
            if x is None or y is None:
                err(name, "x و y عددی‌اند")
            if x.shape != y.shape and x.size != 1 \
                    and y.size != 1:
                err(name, "x و y هم‌شکل‌اند")
            shape = x.shape if x.size != 1 else y.shape
            outs = delegate_n(name, it, a, 2)
            inn = np.asarray(outs[0]).reshape(shape)
            onn = np.asarray(outs[1]).reshape(shape)
            if nout(it) >= 2:
                return multi_out(it, [inn, onn])
            return inn
        return delegate(name, it, a)

    # ---------- D8: custom distance ----------
    def _is_handle(v):
        return type(v).__name__ == "FunctionHandle"

    def _dist_matrix(name, it, X, Y, fun, extra):
        D = np.zeros((len(X), len(Y)))
        for i in range(len(X)):
            for j in range(len(Y)):
                try:
                    out = it.call_handle(
                        fun,
                        [X[i:i + 1].astype(float),
                         Y[j:j + 1].astype(float)] + list(extra),
                        1)
                except EvalError:
                    raise
                except Exception as e:
                    err(name, f"تابع فاصله خطا داد: {e}")
                v = arr(out)
                if v is None or v.size != 1 \
                        or np.iscomplexobj(v):
                    err(name, "تابع فاصله اسکالر حقیقی "
                              "برمی‌گرداند")
                D[i, j] = float(np.real(v.ravel()[0]))
        return D

    def _obs_matrix(name, v):
        A = arr(v)
        if A is None or A.ndim != 2 or np.iscomplexobj(A) \
                or A.shape[0] == 0 or A.shape[1] == 0:
            err(name, "ماتریس مشاهدات m×n می‌خواهد")
        return A.astype(float)

    def pdist_fn(it, a):
        name = "pdist"
        if len(a) >= 2 and _is_handle(a[1]):
            X = _obs_matrix(name, a[0])
            if len(X) == 1:
                return np.zeros((1, 0))
            D = _dist_matrix(name, it, X, X, a[1], a[2:])
            out = []
            for i in range(len(X)):
                for j in range(i + 1, len(X)):
                    out.append(D[i, j])
            return np.array([out], float)
        return delegate(name, it, a)

    def pdist2_fn(it, a):
        name = "pdist2"
        if len(a) >= 3 and _is_handle(a[2]):
            X = _obs_matrix(name, a[0])
            Y = _obs_matrix(name, a[1])
            if X.shape[1] != Y.shape[1]:
                err(name, "X و Y ستون هم‌شمار دارند")
            extra = list(a[3:])
            mode, K = None, None
            if len(extra) >= 2 and text(extra[-2]) is not None \
                    and text(extra[-2]).lower() in (
                        "smallest", "largest"):
                mode = text(extra[-2]).lower()
                kv = scalar(extra[-1])
                if kv is None or kv < 1 or kv != int(kv):
                    err(name, "K عدد صحیح مثبت است")
                K = int(kv)
                extra = extra[:-2]
            D = _dist_matrix(name, it, X, Y, a[2], extra)
            if mode is None:
                return D
            K = min(K, len(X))
            idx = np.argsort(D, axis=0, kind="stable")
            if mode == "largest":
                idx = idx[::-1]
            idx = idx[:K]
            Dk = np.take_along_axis(D, idx, axis=0)
            if nout(it) >= 2:
                return multi_out(
                    it, [Dk, (idx + 1).astype(float)])
            return Dk
        return delegate(name, it, a)

    # ---------- D9: alphaShape area / perimeter ----------
    def _alpha_measure(name, v):
        d = fields(v)
        P = points_of(name, d["Points"], dims=(2,))
        alpha = scalar(d["Alpha"])
        if alpha is None or alpha < 0:
            err(name, "Alpha نامنفی است")
        if alpha == 0 or len(P) < 3:
            return 0.0, 0.0
        spatial = lazy_import("scipy.spatial")
        try:
            tri = spatial.Delaunay(P)
        except Exception:
            err(name, "پیکربندی نقاط تبهگن است")
        area = 0.0
        count = {}
        for s in tri.simplices:
            a_, b_, c_ = P[s[0]], P[s[1]], P[s[2]]
            la = np.linalg.norm(b_ - c_)
            lb = np.linalg.norm(a_ - c_)
            lc = np.linalg.norm(a_ - b_)
            area2 = abs(_cross2(b_ - a_, c_ - a_))
            if area2 == 0:
                continue
            radius = la * lb * lc / (2 * area2)
            if np.isfinite(alpha) \
                    and radius > alpha * (1 + 1e-12):
                continue
            area += area2 / 2
            for i in range(3):
                e = tuple(sorted((int(s[i]),
                                  int(s[(i + 1) % 3]))))
                count[e] = count.get(e, 0) + 1
        perim = 0.0
        for e, c in count.items():
            if c != 1:
                continue
            dist = float(np.linalg.norm(P[e[0]] - P[e[1]]))
            if np.isinf(alpha):
                perim += dist
            else:
                s = min(dist / 2, alpha)
                perim += 2 * alpha * math.asin(s / alpha)
                centre = math.sqrt(max(alpha ** 2 - s ** 2, 0.0))
                segment = alpha ** 2 * math.asin(s / alpha) \
                    - centre * s
                area -= segment
        return max(area, 0.0), perim

    def area_fn(it, a):
        if a and is_alpha(a[0]):
            if len(a) != 1:
                err("area", "area(shp) می‌خواهد")
            return sc(_alpha_measure("area", a[0])[0])
        return delegate("area", it, a)

    def perimeter_fn(it, a):
        if a and is_alpha(a[0]):
            if len(a) != 1:
                err("perimeter", "perimeter(shp) می‌خواهد")
            return sc(_alpha_measure("perimeter", a[0])[1])
        return delegate("perimeter", it, a)

    # ---------- registration ----------
    def entry(name, fn, note=None, arity=None):
        help_text = HELP.get(name, name)
        if note:
            help_text = help_text + "\n" + note
        return (fn, help_text,
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "هندسهٔ محاسباتی"))

    return {
        "delaunayTriangulation": entry(
            "delaunayTriangulation", dt_fn,
            "جسم مستند برمی‌گرداند: DT=delaunayTriangulation(P) "
            "یا (x,y) یا (x,y,z) با فیلدهای Points و "
            "ConnectivityList و Constraints؛ صورت قیددار "
            "delaunayTriangulation(P,C) قیدها را در "
            "مثلث‌بندی می‌نشاند. [T,info] صورت قدیمی تراز "
            "است و می‌ماند."),
        "isConstrained": (
            is_constrained_fn,
            "قید بودن یال‌های مثلث‌بندی دلونی: "
            "tf=isConstrained(DT) برای هر یال به ترتیب "
            "edges(DT)، یا tf=isConstrained(DT,E) برای "
            "یال‌های پرسش E\n"
            "مثال: DT = delaunayTriangulation("
            "[0 0; 1 0; 0 1; 1 1],[1 4]); "
            "tf = isConstrained(DT,[1 4])",
            (-1, 1), "هندسهٔ محاسباتی"),
        "voronoiDiagram": entry(
            "voronoiDiagram", voronoi_diagram_fn,
            "روی جسم دلونی: [V,R]=voronoiDiagram(DT)؛ سطر "
            "نخست V نقطهٔ بی‌نهایت است و R سلول ناحیهٔ هر "
            "نقطه."),
        "isInterior": entry(
            "isInterior", is_interior_obj_fn,
            "بی نقطهٔ پرسش، isInterior(DT) مثلث‌های درون "
            "ناحیهٔ قیددار را نشان می‌دهد."),
        "voronoi": entry(
            "voronoi", voronoi_fn,
            "هر ستون vx و vy یک یال است و سر نامحدود یال "
            "Inf می‌گیرد؛ voronoi(x,y,tri) نیز هست.",
            arity=(-1, 2)),
        "intersect": entry(
            "intersect", _bool_dispatch("intersect",
                                        "intersection"),
            "روی دو polyshape اشتراک هندسی است: "
            "pg=intersect(pg1,pg2)."),
        "union": entry(
            "union", _bool_dispatch("union", "union"),
            "روی دو polyshape اجتماع هندسی است: "
            "pg=union(pg1,pg2)."),
        "xor": entry(
            "xor", _bool_dispatch("xor", "xor"),
            "روی دو polyshape تفاضل متقارن هندسی است: "
            "pg=xor(pg1,pg2)."),
        "buffer": entry(
            "buffer", buffer_fn,
            "روی polyshape حاشیه است: pg=buffer(pg,d) و "
            "buffer(pg,d,'JointType','miter') نیز هست."),
        "freeBoundary": entry(
            "freeBoundary", free_boundary_fn,
            "صورت جسمی freeBoundary(TR) و [F,P] نیز هست؛ "
            "یال‌های مرزی به ترتیب حلقه‌اند.",
            arity=(-1, 2)),
        "neighbors": entry(
            "neighbors", neighbors_fn,
            "روی مثلث‌بندی: nb=neighbors(TR,ID) همسایهٔ "
            "روبه‌روی هر رأس است و مرز NaN می‌گیرد.",
            arity=(-1, 1)),
        "circumcenter": entry(
            "circumcenter", _centre_fn("circumcenter",
                                       "circum"),
            "صورت جسمی [C,R]=circumcenter(TR) و "
            "circumcenter(TR,ID) نیز هست."),
        "incenter": entry(
            "incenter", _centre_fn("incenter", "in"),
            "صورت جسمی [C,R]=incenter(TR) و "
            "incenter(TR,ID) نیز هست.",
            arity=(-1, 2)),
        "pointLocation": entry(
            "pointLocation", point_location_fn,
            "صورت جسمی [ti,bary]=pointLocation(TR,Q) نیز "
            "هست و نقطهٔ بیرونی ti=NaN می‌گیرد، نه صفر."),
        "convhull": entry(
            "convhull", convhull_fn,
            "گزینهٔ 'Simplify' نیز هست: با true نقطه‌های "
            "هم‌خط روی یال پوسته حذف و با false (پیش‌فرض) "
            "همهٔ نقطه‌های مرزی نگه داشته می‌شوند.",
            arity=(-1, 2)),
        "isinterior": entry(
            "isinterior", isinterior_fn,
            "خروجی‌ها هم‌شکل x پرسش‌اند."),
        "pdist": entry(
            "pdist", pdist_fn,
            "تابع فاصلهٔ سفارشی نیز هست: "
            "d=pdist(X,@distfun) با distfun(ZI,ZJ)."),
        "pdist2": entry(
            "pdist2", pdist2_fn,
            "تابع فاصلهٔ سفارشی نیز هست: "
            "D=pdist2(X,Y,@distfun) و با 'Smallest' و "
            "'Largest' نیز کار می‌کند."),
        "area": entry(
            "area", area_fn,
            "روی alphaShape مساحت شکل آلفاست: a=area(shp)؛ "
            "کمان‌های مرزی از مساحت مثلث‌های دربرگرفته کم "
            "می‌شوند."),
        "perimeter": entry(
            "perimeter", perimeter_fn,
            "روی alphaShape محیط شکل آلفاست: "
            "p=perimeter(shp)؛ مجموع طول کمان‌های مرزی."),
    }
