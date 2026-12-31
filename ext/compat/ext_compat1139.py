# -*- coding: utf-8 -*-
"""گام ۱۱۳۹ — خانوادهٔ هندسهٔ محاسباتی: بستن رده‌های D01 تا D11
فازینگ ۱۱۳۵ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). شاهد پیش از اصلاح،
همان اسکریپت fuzz/fuzz1135.py با بذر 11351135 روی همین ماشین:
۱۲٬۹۰۶ مورد، ۱۳۳٬۹۲۲ عنصر، ۲٬۳۷۸ ناهمخوانی در ۱۱ رده.

این ماژول در ترتیب الفبایی پیش از مالکان بعدی هندسه
(ext_compat266 و ext_compat337 و مانند آن) می‌نشیند؛ پس
صورت‌های معیوب با رهگیری Interpreter.call_named در همین‌جا
اصلاح می‌شوند و بقیه به زنجیرهٔ زیر سپرده می‌شود (الگوی
ext_compat1134). نام‌های تازهٔ مستند (numRegions و inShape و
alphaTriangulation و boundaryshape و turningdist و
sortboundaries و rmslivers) به‌صورت builtin واقعی ثبت می‌شوند.

معنای مستند (MathWorks، صفحه‌های alphaShape و polyshape و
intersect و knnsearch و createns و pdist و polyarea و
convhulln): alphaShape اتحاد چندضلعی/چندوجوهی سیمپلکس‌های
دلونی با شعاع محیطی نابیشتر از آلفاست، نه شکل قوسی؛ آلفای
پیش‌فرض criticalAlpha با نوع 'all-points' است، آلفای صفر
شکل تهی و آلفای بی‌نهایت پوستهٔ محدب؛ املای متریک متلب
'chebychev' است. محدودیت‌های صادقانه در
notes/compat/compat1139-fa.md ثبت‌اند.
وابستگی تازه جز numpy و scipy نیست.
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    lazy_import = H["lazy_import"]

    import mr as _mr

    _ORIG = {}

    def delegate(it, name, args, requested):
        return _ORIG["call_named"](it, name, args, requested)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[float(x)]])

    # ------------------------------------------------------ objects
    def fields_of(v):
        if isinstance(v, StructArray) and v.size == 1 \
                and v.data and v.data[0]:
            row = v.data[0][0]
            if isinstance(row, dict):
                return row
        return None

    def is_alpha(v):
        d = fields_of(v)
        return d is not None and "Points" in d and "Alpha" in d \
            and "HoleThreshold" in d

    def is_poly(v):
        d = fields_of(v)
        return d is not None and "Vertices" in d \
            and "NumRegions" in d and "NumHoles" in d

    def is_tri(v):
        d = fields_of(v)
        return d is not None and "Points" in d \
            and "ConnectivityList" in d

    def is_createns(v):
        d = fields_of(v)
        return d is not None and d.get("ModelType") == "createns"

    def struct(fields):
        return StructArray(list(fields), [[fields]])

    def numeric(name, v, what="ورودی"):
        if text_of(v) is not None or isinstance(
                v, (StructArray, CellArray)):
            err(name, f"{what} ماتریس عددی می‌خواهد")
        try:
            a = np.asarray(v, dtype=float)
        except (TypeError, ValueError):
            err(name, f"{what} ماتریس عددی می‌خواهد")
        if np.iscomplexobj(v):
            err(name, f"{what} حقیقی است")
        return a

    def scalar_of(name, v, what="اسکالر"):
        a = numeric(name, v, what).ravel()
        if a.size != 1:
            err(name, f"{what} اسکالر می‌خواهد")
        return float(a[0])

    def logical_of(name, v, what="پرچم"):
        a = np.asarray(v)
        if a.size != 1:
            err(name, f"{what} اسکالر منطقی می‌خواهد")
        return bool(a.ravel()[0])

    # ------------------------------------------------------ polygons
    def signed_area(ring):
        ring = np.asarray(ring, float)
        return 0.5 * float(np.sum(
            ring[:, 0] * np.roll(ring[:, 1], -1)
            - np.roll(ring[:, 0], -1) * ring[:, 1]))

    def ring_perimeter(ring):
        ring = np.asarray(ring, float)
        return float(np.sum(np.linalg.norm(
            np.roll(ring, -1, axis=0) - ring, axis=1)))

    def rings_of_vertices(V):
        rings, cur = [], []
        for row in np.asarray(V, float).reshape(-1, 2) \
                if np.asarray(V).size else []:
            if np.any(np.isnan(row)):
                if len(cur) >= 3:
                    rings.append(np.array(cur, float))
                cur = []
            else:
                cur.append(row)
        if len(cur) >= 3:
            rings.append(np.array(cur, float))
        out = []
        for r in rings:
            if len(r) > 1 and np.allclose(r[0], r[-1],
                                          rtol=0, atol=0):
                r = r[:-1]
            # drop consecutive duplicates
            keep = [r[0]]
            for p in r[1:]:
                if not np.array_equal(p, keep[-1]):
                    keep.append(p)
            r = np.array(keep, float)
            if len(r) >= 3:
                out.append(r)
        return out

    def poly_rings(v, name):
        d = fields_of(v)
        if d is None or "Vertices" not in d:
            err(name, "polyshape می‌خواهد")
        return rings_of_vertices(d["Vertices"])

    def point_in_ring(q, ring):
        """Ray casting; boundary counts as inside."""
        n = len(ring)
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            cross = (b[0] - a[0]) * (q[1] - a[1]) \
                - (b[1] - a[1]) * (q[0] - a[0])
            if cross == 0.0 \
                    and min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) \
                    and min(a[1], b[1]) <= q[1] <= max(a[1], b[1]):
                return True
        inside = False
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            if (a[1] > q[1]) != (b[1] > q[1]):
                xint = a[0] + (q[1] - a[1]) * (b[0] - a[0]) \
                    / (b[1] - a[1])
                if q[0] < xint:
                    inside = not inside
        return inside

    def point_in_rings(q, rings):
        if any(_on_ring(q, ring) for ring in rings):
            return True
        return sum(1 for ring in rings
                   if point_in_ring(q, ring)) % 2 == 1

    def _on_ring(q, ring):
        n = len(ring)
        for i in range(n):
            a, b = ring[i], ring[(i + 1) % n]
            cross = (b[0] - a[0]) * (q[1] - a[1]) \
                - (b[1] - a[1]) * (q[0] - a[0])
            if cross == 0.0 \
                    and min(a[0], b[0]) <= q[0] <= max(a[0], b[0]) \
                    and min(a[1], b[1]) <= q[1] <= max(a[1], b[1]):
                return True
        return False

    def simplify_ring(ring):
        """Remove collinear vertices lying between neighbours
        (MATLAB polyshape keeps no collinear points by default)."""
        r = [np.asarray(p, float) for p in ring]
        changed = True
        while changed and len(r) > 3:
            changed = False
            scale = max(1.0, max(float(np.max(np.abs(p)))
                                 for p in r))
            out = []
            n = len(r)
            for i in range(n):
                a, b, c = r[i - 1], r[i], r[(i + 1) % n]
                u, w = b - a, c - b
                cross = u[0] * w[1] - u[1] * w[0]
                if abs(cross) <= 1e-12 * scale * scale \
                        and float(u @ w) >= 0:
                    changed = True
                    continue  # b is collinear and between
                out.append(b)
            r = out
        return np.array(r, float)

    def normalize_rings(rings):
        """Orient by nesting depth: outer CCW, holes CW."""
        rings = [simplify_ring(r) for r in rings
                 if len(r) >= 3 and signed_area(r) != 0.0]
        out = []
        for i, r in enumerate(rings):
            depth = sum(1 for j, o in enumerate(rings)
                        if i != j and point_in_ring(r[0], o)
                        and not _on_ring(r[0], o))
            if (depth % 2 == 0) != (signed_area(r) > 0):
                r = r[::-1]
            out.append(r)
        return out

    def make_polyshape(rings):
        rings = normalize_rings(rings)
        if not rings:
            return struct({
                "Vertices": np.zeros((0, 2)),
                "Area": sc(0), "Perimeter": sc(0),
                "NumRegions": sc(0), "NumHoles": sc(0),
                "Centroid": np.array([[np.nan, np.nan]]),
            })
        verts = []
        for i, r in enumerate(rings):
            if i:
                verts.append([np.nan, np.nan])
            verts.extend(r.tolist())
        area = sum(signed_area(r) for r in rings)
        perim = sum(ring_perimeter(r) for r in rings)
        cx = cy = 0.0
        for r in rings:
            x, y = r[:, 0], r[:, 1]
            xn, yn = np.roll(x, -1), np.roll(y, -1)
            cr = x * yn - xn * y
            cx += float(np.sum((x + xn) * cr))
            cy += float(np.sum((y + yn) * cr))
        cen = np.array([[cx / (6 * area), cy / (6 * area)]]) \
            if area != 0 else np.array([[np.nan, np.nan]])
        return struct({
            "Vertices": np.array(verts, float),
            "Area": sc(abs(area)),
            "Perimeter": sc(perim),
            "NumRegions": sc(sum(1 for r in rings
                                  if signed_area(r) > 0)),
            "NumHoles": sc(sum(1 for r in rings
                                if signed_area(r) < 0)),
            "Centroid": cen,
        })

    # ------------------------------------------- polygon booleans
    def boolean_rings(rings_a, rings_b, op):
        """Arrangement + face walk.  Every intersection point is
        computed once and shared by both segments, and nodes are
        clustered by tolerance instead of rounded keys, so a
        full-precision rectangle pair cannot disconnect the
        arrangement (fuzz1135 D11)."""
        segs = []
        for owner, rings in enumerate((rings_a, rings_b)):
            for ring in rings:
                n = len(ring)
                for i in range(n):
                    segs.append((np.asarray(ring[i], float),
                                 np.asarray(ring[(i + 1) % n],
                                            float), owner))
        if not segs:
            return []
        allpts = np.array([p for s in segs for p in s[:2]])
        scale = max(1.0, float(np.max(np.abs(allpts))))
        splits = [[(0.0, segs[i][0]), (1.0, segs[i][1])]
                  for i in range(len(segs))]
        for i in range(len(segs)):
            p, r = segs[i][0], segs[i][1] - segs[i][0]
            lr = float(np.linalg.norm(r))
            if lr == 0:
                continue
            for j in range(i + 1, len(segs)):
                q, s = segs[j][0], segs[j][1] - segs[j][0]
                ls = float(np.linalg.norm(s))
                if ls == 0:
                    continue
                den = r[0] * s[1] - r[1] * s[0]
                qp = q - p
                if abs(den) > 1e-14 * lr * ls:
                    t = (qp[0] * s[1] - qp[1] * s[0]) / den
                    u = (qp[0] * r[1] - qp[1] * r[0]) / den
                    if -1e-12 <= t <= 1 + 1e-12 \
                            and -1e-12 <= u <= 1 + 1e-12:
                        tc = min(max(t, 0.0), 1.0)
                        uc = min(max(u, 0.0), 1.0)
                        if tc == 0.0:
                            pt = p.copy()
                        elif tc == 1.0:
                            pt = segs[i][1].copy()
                        elif uc == 0.0:
                            pt = q.copy()
                        elif uc == 1.0:
                            pt = segs[j][1].copy()
                        else:
                            pt = p + tc * r
                        splits[i].append((tc, pt))
                        splits[j].append((uc, pt))
                elif abs(qp[0] * r[1] - qp[1] * r[0]) \
                        <= 1e-12 * lr * scale:
                    # collinear: split at projected endpoints,
                    # reusing the exact endpoint coordinates
                    rr = float(r @ r)
                    ss = float(s @ s)
                    for pt in (q, segs[j][1]):
                        t = float((pt - p) @ r) / rr
                        if 0 < t < 1:
                            splits[i].append((t, pt.copy()))
                    for pt in (p, segs[i][1]):
                        u = float((pt - q) @ s) / ss
                        if 0 < u < 1:
                            splits[j].append((u, pt.copy()))
        # node clustering by tolerance (grid hash + neighbours)
        tol = 1e-9 * scale
        node_pts = []
        grid = {}

        def node(pt):
            key = (int(math.floor(pt[0] / tol)),
                   int(math.floor(pt[1] / tol)))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for idx in grid.get((key[0] + dx,
                                         key[1] + dy), ()):
                        if float(np.linalg.norm(
                                node_pts[idx] - pt)) <= tol:
                            return idx
            idx = len(node_pts)
            node_pts.append(np.asarray(pt, float))
            grid.setdefault(key, []).append(idx)
            return idx

        undirected = set()
        for (p, q, _o), ts in zip(segs, splits):
            ts = sorted(ts, key=lambda e: e[0])
            dedup = []
            for t, pt in ts:
                if dedup and t - dedup[-1][0] < 1e-12:
                    continue
                dedup.append((t, pt))
            for (_t0, p0), (_t1, p1) in zip(dedup, dedup[1:]):
                a, b = node(p0), node(p1)
                if a != b:
                    undirected.add((min(a, b), max(a, b)))
        outgoing = {}
        for a, b in undirected:
            outgoing.setdefault(a, []).append(b)
            outgoing.setdefault(b, []).append(a)
        for a in outgoing:
            outgoing[a].sort(key=lambda b, a=a: math.atan2(
                node_pts[b][1] - node_pts[a][1],
                node_pts[b][0] - node_pts[a][0]))
        visited = set()
        out_rings = []
        for a, b in sorted(undirected):
            for start in ((a, b), (b, a)):
                if start in visited:
                    continue
                cycle = []
                edge = start
                while edge not in visited:
                    visited.add(edge)
                    cycle.append(edge[0])
                    u, v = edge
                    nbrs = outgoing[v]
                    idx = nbrs.index(u)
                    w = nbrs[(idx - 1) % len(nbrs)]
                    edge = (v, w)
                    if edge == start:
                        break
                    if len(cycle) > 2 * len(undirected) + 2:
                        break
                if len(cycle) < 3 or edge != start:
                    continue
                ring = np.array([node_pts[i] for i in cycle])
                if abs(signed_area(ring)) <= 1e-13 * scale * scale:
                    continue
                # classify the left face from sample points
                # offset left of the first edge
                p, q = ring[0], ring[1]
                d = q - p
                L = float(np.linalg.norm(d))
                if L == 0:
                    continue
                left = np.array([-d[1], d[0]]) / L
                delta = min(1e-7 * scale, 1e-4 * L)
                votes_a = votes_b = 0
                for frac in (0.25, 0.5, 0.75):
                    sample = p + frac * d + left * delta
                    votes_a += point_in_rings(sample, rings_a)
                    votes_b += point_in_rings(sample, rings_b)
                in_a, in_b = votes_a >= 2, votes_b >= 2
                keep = {
                    "intersection": in_a and in_b,
                    "union": in_a or in_b,
                    "subtraction": in_a and not in_b,
                    "xor": in_a != in_b,
                }[op]
                if keep:
                    out_rings.append(ring)
        return out_rings

    # ------------------------------------------------- alphaShape
    def alpha_parts(v, name):
        d = fields_of(v)
        if d is None or "Points" not in d or "Alpha" not in d:
            err(name, "alphaShape می‌خواهد")
        P = np.asarray(d["Points"], float)
        alpha = float(np.asarray(d["Alpha"], float).ravel()[0])
        hole = float(np.asarray(
            d.get("HoleThreshold", 0.0), float).ravel()[0])
        region = float(np.asarray(
            d.get("RegionThreshold", 0.0), float).ravel()[0])
        return P, alpha, hole, region

    def circumradii(P, simplices):
        out = np.full(len(simplices), np.inf)
        for k, s in enumerate(simplices):
            verts = P[s]
            A = 2.0 * (verts[1:] - verts[0])
            b = np.sum(verts[1:] ** 2, axis=1) \
                - float(np.sum(verts[0] ** 2))
            try:
                c = np.linalg.solve(A, b)
            except np.linalg.LinAlgError:
                continue
            out[k] = float(np.linalg.norm(c - verts[0]))
        return out

    def simplex_measure(P, s):
        verts = P[s]
        M = (verts[1:] - verts[0]).T
        return abs(float(np.linalg.det(M))) \
            / math.factorial(len(s) - 1)

    def facet_key(s, drop):
        return tuple(sorted(int(v) for i, v in enumerate(s)
                            if i != drop))

    def components_of(simplices, mode="facet"):
        """Components of kept simplices; list of index lists
        into simplices, ordered by first simplex.  mode='facet'
        joins simplices sharing a facet (hole/void analysis);
        mode='vertex' joins simplices sharing any vertex.
        Regions use facet adjacency: two triangles meeting
        only at a point are two regions, as with polyshape
        NumRegions (fuzz1135 oracle components() model)."""
        parent = list(range(len(simplices)))

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i

        owner = {}
        for i, s in enumerate(simplices):
            keys = [facet_key(s, drop)
                    for drop in range(len(s))] \
                if mode == "facet" else \
                [(int(v),) for v in s]
            for f in keys:
                if f in owner:
                    a, b = find(i), find(owner[f])
                    if a != b:
                        parent[a] = b
                else:
                    owner[f] = i
        groups = {}
        for i in range(len(simplices)):
            groups.setdefault(find(i), []).append(i)
        return sorted(groups.values(), key=lambda g: g[0])

    def alpha_kept(P, alpha, hole_thr=0.0, region_thr=0.0):
        """Kept Delaunay simplices of the alpha shape: the
        polygonal/polyhedral union of simplices whose
        circumradius does not exceed alpha (MathWorks), with
        HoleThreshold filling and RegionThreshold suppression.
        Returns (simplices, all_simplices)."""
        dim = P.shape[1]
        empty = np.zeros((0, dim + 1), dtype=int)
        if alpha == 0 or len(P) < dim + 1:
            return empty, empty
        spatial = lazy_import("scipy.spatial")
        try:
            tri = spatial.Delaunay(P)
        except Exception:
            return empty, empty  # degenerate point set
        simplices = np.asarray(tri.simplices, dtype=int)
        radii = circumradii(P, simplices)
        if np.isinf(alpha):
            keep = np.ones(len(simplices), bool)
        else:
            keep = radii <= alpha * (1 + 1e-12)
        if hole_thr > 0 and not keep.all():
            # fill bounded complement components (holes/voids)
            # whose measure does not exceed the threshold; a
            # complement component touching a hull facet is the
            # exterior, never a hole
            facet_count = {}
            for s in simplices:
                for drop in range(len(s)):
                    f = facet_key(s, drop)
                    facet_count[f] = facet_count.get(f, 0) + 1
            rest = [i for i in range(len(simplices))
                    if not keep[i]]
            rest_pos = {v: i for i, v in enumerate(rest)}
            for group in components_of(simplices[rest]):
                idx = [rest[i] for i in group]
                touches_hull = any(
                    facet_count[facet_key(simplices[i], drop)] == 1
                    for i in idx
                    for drop in range(len(simplices[i])))
                if touches_hull:
                    continue
                measure = sum(simplex_measure(P, simplices[i])
                              for i in idx)
                if measure <= hole_thr:
                    keep[idx] = True
        if region_thr > 0 and keep.any():
            kept_idx = [i for i in range(len(simplices))
                        if keep[i]]
            for group in components_of(simplices[kept_idx]):
                idx = [kept_idx[i] for i in group]
                measure = sum(simplex_measure(P, simplices[i])
                              for i in idx)
                if measure <= region_thr:
                    keep[idx] = False
        return simplices[keep], simplices

    def critical_alpha(P, mode):
        dim = P.shape[1]
        if len(P) < dim + 1:
            return np.inf
        spatial = lazy_import("scipy.spatial")
        try:
            tri = spatial.Delaunay(P)
        except Exception:
            return np.inf
        simplices = np.asarray(tri.simplices, dtype=int)
        radii = circumradii(P, simplices)
        if mode == "all-points":
            best = np.full(len(P), np.inf)
            for s, r in zip(simplices, radii):
                for v in s:
                    best[v] = min(best[v], r)
            return float(np.max(best))
        parent = list(range(len(P)))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        covered = np.zeros(len(P), bool)
        for s, r in sorted(zip(simplices, radii),
                           key=lambda t: t[1]):
            for v in s:
                covered[v] = True
                parent[find(int(s[0]))] = find(int(v))
            if covered.all() and len(
                    {find(i) for i in range(len(P))}) == 1:
                return float(r)
        return float(np.max(radii))

    def h_alpha_shape(it, args, requested):
        rest = list(args)
        opts = {"HoleThreshold": 0.0, "RegionThreshold": 0.0}
        while len(rest) >= 2 and text_of(rest[-2]) is not None:
            key = text_of(rest[-2])
            match = [k for k in opts
                     if k.lower() == key.strip().lower()]
            if not match:
                err("alphaShape", f"گزینهٔ ناشناخته '{key}'")
            val = scalar_of("alphaShape", rest[-1], key)
            if not np.isfinite(val) or val < 0:
                err("alphaShape",
                    f"{key} اسکالر متناهی نامنفی است")
            opts[match[0]] = val
            rest = rest[:-2]
        alpha = None
        P = None
        if len(rest) == 1:
            P = numeric("alphaShape", rest[0], "P")
        elif len(rest) == 2:
            a = numeric("alphaShape", rest[1], "ورودی دوم")
            if a.size == 1:
                P = numeric("alphaShape", rest[0], "P")
                alpha = float(a.ravel()[0])
            else:
                x = numeric("alphaShape", rest[0], "x").ravel()
                y = a.ravel()
                if len(x) != len(y):
                    err("alphaShape", "x و y هم‌طول‌اند")
                P = np.column_stack([x, y])
        elif len(rest) == 3:
            x = numeric("alphaShape", rest[0], "x").ravel()
            y = numeric("alphaShape", rest[1], "y").ravel()
            third = numeric("alphaShape", rest[2], "ورودی سوم")
            if third.size == 1:
                if len(x) != len(y):
                    err("alphaShape", "x و y هم‌طول‌اند")
                P = np.column_stack([x, y])
                alpha = float(third.ravel()[0])
            else:
                z = third.ravel()
                if not (len(x) == len(y) == len(z)):
                    err("alphaShape", "x و y و z هم‌طول‌اند")
                P = np.column_stack([x, y, z])
        elif len(rest) == 4:
            cols = [numeric("alphaShape", a, "مختصات").ravel()
                    for a in rest[:3]]
            if not (len(cols[0]) == len(cols[1])
                    == len(cols[2])):
                err("alphaShape", "x و y و z هم‌طول‌اند")
            P = np.column_stack(cols)
            alpha = scalar_of("alphaShape", rest[3], "alpha")
        else:
            err("alphaShape",
                "alphaShape(P) یا alphaShape(x,y) یا "
                "alphaShape(x,y,z) با alpha اختیاری می‌خواهد")
        if P.ndim != 2 or P.shape[1] not in (2, 3) \
                or P.shape[0] == 0:
            err("alphaShape",
                "نقاط ماتریس n×2 یا n×3 می‌خواهد")
        if not np.all(np.isfinite(P)):
            err("alphaShape", "نقاط متناهی‌اند")
        # MathWorks: duplicate points are excluded from Points
        seen = set()
        uniq = []
        for row in P:
            key = tuple(row)
            if key not in seen:
                seen.add(key)
                uniq.append(row)
        P = np.array(uniq, float)
        if len(P) < P.shape[1] + 1:
            err("alphaShape",
                f"دست‌کم {P.shape[1] + 1} نقطهٔ یکتا می‌خواهد")
        if alpha is not None and not (alpha >= 0):
            err("alphaShape", "alpha نامنفی است")
        if alpha is None:
            # documented default: criticalAlpha 'all-points'
            alpha = critical_alpha(P, "all-points")
        return struct({
            "Points": P,
            "Alpha": sc(alpha),
            "HoleThreshold": sc(opts["HoleThreshold"]),
            "RegionThreshold": sc(opts["RegionThreshold"]),
        })

    def alpha_measure(v, name):
        P, alpha, hole, region = alpha_parts(v, name)
        kept, _all = alpha_kept(P, alpha, hole, region)
        return P, kept

    def alpha_regions(P, kept):
        """Region index groups (into kept), numbered from the
        largest area/volume to the smallest (MathWorks
        RegionID convention)."""
        if len(kept) == 0:
            return []
        groups = components_of(kept, "facet")
        groups.sort(key=lambda g: -sum(
            simplex_measure(P, kept[i]) for i in g))
        return groups

    def region_subset(name, P, kept, region_ids):
        groups = alpha_regions(P, kept)
        out = []
        for rid in region_ids:
            if rid != int(rid) or not 1 <= rid <= len(groups):
                err(name, "RegionID بیرون از شمار ناحیه‌هاست")
            out.append(kept[groups[int(rid) - 1]])
        return out

    def region_ids_of(name, args):
        if len(args) == 1:
            return None
        if len(args) == 2:
            ids = numeric(name, args[1], "RegionID").ravel()
            if ids.size == 0:
                err(name, "RegionID ناتهی است")
            return ids
        err(name, f"{name}(shp) یا {name}(shp,RegionID)")

    def boundary_facets_of(P, kept):
        count = {}
        opposite = {}
        for s in kept:
            for drop in range(len(s)):
                f = facet_key(s, drop)
                count[f] = count.get(f, 0) + 1
                opposite[f] = int(s[drop])
        facets = []
        for f, c in count.items():
            if c != 1:
                continue
            if P.shape[1] == 2:
                a, b = f
                opp = P[opposite[f]]
                # orient so the region interior is on the left
                cross = (P[b][0] - P[a][0]) * (opp[1] - P[a][1]) \
                    - (P[b][1] - P[a][1]) * (opp[0] - P[a][0])
                facets.append((a, b) if cross > 0 else (b, a))
            else:
                facets.append(f)
        return sorted(facets)

    def h_area(it, args, requested):
        if args and is_alpha(args[0]):
            ids = region_ids_of("area", args)
            P, kept = alpha_measure(args[0], "area")
            if P.shape[1] != 2:
                err("area",
                    "area برای alphaShape دوبعدی است؛ "
                    "سه‌بعدی volume دارد")
            if ids is None:
                return sc(sum(simplex_measure(P, s)
                              for s in kept))
            return np.array([[sum(simplex_measure(P, s)
                                   for s in sub)
                              for sub in region_subset(
                                  "area", P, kept, ids)]])
        return None

    def h_perimeter(it, args, requested):
        if args and is_alpha(args[0]):
            ids = region_ids_of("perimeter", args)
            P, kept = alpha_measure(args[0], "perimeter")
            if P.shape[1] != 2:
                err("perimeter",
                    "perimeter برای alphaShape دوبعدی است؛ "
                    "سه‌بعدی surfaceArea دارد")

            def per(sub):
                return sum(
                    float(np.linalg.norm(P[a] - P[b]))
                    for a, b in boundary_facets_of(P, sub))

            if ids is None:
                return sc(per(kept))
            return np.array([[per(sub) for sub in
                              region_subset("perimeter", P,
                                            kept, ids)]])
        return None

    def h_volume(it, args, requested):
        if args and is_alpha(args[0]):
            ids = region_ids_of("volume", args)
            P, kept = alpha_measure(args[0], "volume")
            if P.shape[1] != 3:
                err("volume",
                    "volume برای alphaShape سه‌بعدی است؛ "
                    "دوبعدی area دارد")
            if ids is None:
                return sc(sum(simplex_measure(P, s)
                              for s in kept))
            return np.array([[sum(simplex_measure(P, s)
                                   for s in sub)
                              for sub in region_subset(
                                  "volume", P, kept, ids)]])
        return None

    def h_surface_area(it, args, requested):
        if args and is_alpha(args[0]):
            ids = region_ids_of("surfaceArea", args)
            P, kept = alpha_measure(args[0], "surfaceArea")
            if P.shape[1] != 3:
                err("surfaceArea",
                    "surfaceArea برای alphaShape سه‌بعدی است")

            def surf(sub):
                total = 0.0
                for f in boundary_facets_of(P, sub):
                    a, b, c = P[f[0]], P[f[1]], P[f[2]]
                    total += 0.5 * float(np.linalg.norm(
                        np.cross(b - a, c - a)))
                return total

            if ids is None:
                return sc(surf(kept))
            return np.array([[surf(sub) for sub in
                              region_subset("surfaceArea", P,
                                            kept, ids)]])
        return None

    def h_boundary_facets(it, args, requested):
        if not args or not is_alpha(args[0]):
            return None
        if len(args) != 1:
            err("boundaryFacets", "boundaryFacets(shp) می‌خواهد")
        P, kept = alpha_measure(args[0], "boundaryFacets")
        facets = boundary_facets_of(P, kept)
        bf = np.array([[v + 1 for v in f] for f in facets],
                      float) if facets else np.zeros(
                          (0, P.shape[1]))
        if requested > 1:
            return _mr.MultiOut([bf, P.copy()])
        return bf

    def h_critical_alpha(it, args, requested):
        if not args or not is_alpha(args[0]):
            return None
        if not 1 <= len(args) <= 2:
            err("criticalAlpha",
                "criticalAlpha(shp) یا criticalAlpha(shp,type)")
        P, _a, _h, _r = alpha_parts(args[0], "criticalAlpha")
        mode = "one-region"
        if len(args) == 2:
            t = text_of(args[1])
            if t is None or t.strip().lower() not in (
                    "all-points", "one-region"):
                err("criticalAlpha",
                    "نوع 'all-points' یا 'one-region' است")
            mode = t.strip().lower()
        return sc(critical_alpha(P, mode))

    def h_alpha_spectrum(it, args, requested):
        if not args or not is_alpha(args[0]):
            return None
        if len(args) != 1:
            err("alphaSpectrum", "alphaSpectrum(shp) می‌خواهد")
        P, _a, _h, _r = alpha_parts(args[0], "alphaSpectrum")
        _kept, all_s = alpha_kept(P, np.inf)
        if len(all_s) == 0:
            return np.zeros((0, 1))
        radii = circumradii(P, all_s)
        return np.unique(np.round(radii, 12)).reshape(-1, 1)

    # ---- new documented alphaShape object functions (entries)
    def fn_num_regions(it, args):
        if len(args) != 1 or not is_alpha(args[0]):
            err("numRegions", "numRegions(shp) می‌خواهد")
        _P, kept = alpha_measure(args[0], "numRegions")
        return sc(len(alpha_regions(_P, kept)))

    def fn_num_holes(it, args):
        if len(args) != 1 or not is_alpha(args[0]):
            err("numHoles", "numHoles(shp) می‌خواهد")
        P, alpha, hole, region = alpha_parts(args[0],
                                             "numHoles")
        kept, all_s = alpha_kept(P, alpha, hole, region)
        if len(all_s) == 0:
            return sc(0)
        kept_set = {tuple(sorted(int(v) for v in s))
                    for s in kept}
        rest = [s for s in all_s
                if tuple(sorted(int(v) for v in s))
                not in kept_set]
        if not rest:
            return sc(0)
        facet_count = {}
        for s in all_s:
            for drop in range(len(s)):
                f = facet_key(s, drop)
                facet_count[f] = facet_count.get(f, 0) + 1
        holes = 0
        rest_arr = np.array(rest, dtype=int)
        for group in components_of(rest_arr):
            touches_hull = any(
                facet_count[facet_key(rest_arr[i], drop)] == 1
                for i in group
                for drop in range(len(rest_arr[i])))
            if not touches_hull:
                holes += 1
        return sc(holes)

    def fn_alpha_triangulation(it, args):
        if not 1 <= len(args) <= 2 or not is_alpha(args[0]):
            err("alphaTriangulation",
                "alphaTriangulation(shp) یا "
                "alphaTriangulation(shp,RegionID) می‌خواهد")
        P, kept = alpha_measure(args[0], "alphaTriangulation")
        if len(args) == 2:
            rid = scalar_of("alphaTriangulation", args[1],
                            "RegionID")
            kept = region_subset("alphaTriangulation", P,
                                 kept, [rid])[0]
        T = kept.astype(float) + 1 if len(kept) else np.zeros(
            (0, P.shape[1] + 1))
        return multi_out(it, [T, P.copy()])

    def fn_in_shape(it, args):
        if not args or not is_alpha(args[0]):
            err("inShape", "inShape(shp,Q) می‌خواهد")
        P, kept = alpha_measure(args[0], "inShape")
        dim = P.shape[1]
        rest = list(args[1:])
        region_id = None
        # optional trailing region ID (scalar) when the query
        # form is already complete
        if len(rest) >= 2 and numeric(
                "inShape", rest[-1], "regionID").size == 1 \
                and (len(rest) == 2
                     or (len(rest) == dim + 1)):
            # ambiguous with inShape(shp,x,y): only treat as
            # region ID if the preceding form is a full query
            if len(rest) == 2 and numeric(
                    "inShape", rest[0], "Q").ndim == 2 \
                    and numeric("inShape", rest[0],
                                "Q").shape[1] == dim \
                    and numeric("inShape", rest[0],
                                "Q").shape[0] > 1:
                region_id = int(scalar_of(
                    "inShape", rest[-1], "regionID"))
                rest = rest[:-1]
            elif len(rest) == dim + 1:
                region_id = int(scalar_of(
                    "inShape", rest[-1], "regionID"))
                rest = rest[:-1]
        shape = None
        if len(rest) == 1:
            Q = numeric("inShape", rest[0], "Q")
            if Q.ndim != 2 or Q.shape[1] != dim:
                err("inShape",
                    f"Q ماتریس m×{dim} می‌خواهد")
        elif len(rest) == dim:
            cols = [numeric("inShape", a, "مختصات")
                    for a in rest]
            shape = cols[0].shape
            if any(c.shape != shape for c in cols):
                err("inShape", "مختصات هم‌اندازه‌اند")
            Q = np.column_stack([c.ravel(order="F")
                                 for c in cols])
        else:
            err("inShape",
                "inShape(shp,Q) یا inShape(shp,x,y) می‌خواهد")
        simplices = kept
        if region_id is not None:
            simplices = region_subset(
                "inShape", P, kept, [region_id])[0]
        out = np.zeros(len(Q), bool)
        for s in simplices:
            verts = P[s]
            A = np.vstack([verts.T, np.ones(len(s))])
            try:
                sol = np.linalg.solve(
                    A, np.vstack([Q.T, np.ones(len(Q))]))
            except np.linalg.LinAlgError:
                continue
            out |= np.all(sol >= -1e-10, axis=0)
        if shape is not None:
            return out.reshape(shape, order="F")
        return out.reshape(-1, 1)

    # ------------------------------------------------- polyshape
    _BOOL_OPS = {"intersect": "intersection", "union": "union",
                 "subtract": "subtraction", "xor": "xor"}

    def bool_option(args, name):
        rest = list(args)
        while len(rest) >= 2 and text_of(rest[-2]) is not None:
            key = text_of(rest[-2]).strip().lower()
            if key != "keepcollinearpoints":
                err(name, f"گزینهٔ ناشناخته '{text_of(rest[-2])}'")
            rest = rest[:-2]
        return rest

    def h_bool(name):
        def handler(it, args, requested):
            if not args or not is_poly(args[0]):
                return None
            rest = bool_option(args, name)
            if name == "intersect" and len(rest) == 2 \
                    and not is_poly(rest[1]):
                return intersect_lineseg(rest[0], rest[1],
                                         requested)
            if len(rest) != 2 or not is_poly(rest[1]):
                err(name, f"{name}(pg1,pg2) دو polyshape می‌خواهد")
            rings = boolean_rings(poly_rings(rest[0], name),
                                  poly_rings(rest[1], name),
                                  _BOOL_OPS[name])
            return make_polyshape(rings)
        return handler

    def intersect_lineseg(pg, lineseg, requested):
        """[in,out] = intersect(pgon,lineseg): the parts of the
        polyline inside and outside the polyshape (MathWorks).
        Each part is an n×2 matrix, disjoint pieces separated
        by a NaN row."""
        rings = poly_rings(pg, "intersect")
        seg = numeric("intersect", lineseg, "lineseg")
        if seg.ndim != 2 or seg.shape[1] != 2 or len(seg) < 2:
            err("intersect",
                "lineseg ماتریس دو ستونی با دست‌کم دو سطر است")
        pieces_in, pieces_out = [], []
        for i in range(len(seg) - 1):
            p, q = seg[i], seg[i + 1]
            d = q - p
            cuts = [0.0, 1.0]
            for ring in rings:
                n = len(ring)
                for k in range(n):
                    a, b = ring[k], ring[(k + 1) % n]
                    s = b - a
                    den = d[0] * s[1] - d[1] * s[0]
                    if den == 0:
                        continue
                    qp = a - p
                    t = (qp[0] * s[1] - qp[1] * s[0]) / den
                    u = (qp[0] * d[1] - qp[1] * d[0]) / den
                    if 0 < t < 1 and 0 <= u <= 1:
                        cuts.append(t)
            cuts = sorted(set(cuts))
            for t0, t1 in zip(cuts, cuts[1:]):
                if t1 - t0 < 1e-14:
                    continue
                mid = p + 0.5 * (t0 + t1) * d
                piece = [p + t0 * d, p + t1 * d]
                if point_in_rings(mid, rings):
                    pieces_in.append(piece)
                else:
                    pieces_out.append(piece)

        def assemble(pieces):
            rows = []
            for i, piece in enumerate(pieces):
                if i:
                    # join contiguous pieces without a NaN gap
                    if np.allclose(rows[-1], piece[0],
                                   rtol=0, atol=1e-12):
                        rows.append(piece[1])
                        continue
                    rows.append([np.nan, np.nan])
                rows.extend([piece[0], piece[1]])
            return np.array(rows, float) if rows \
                else np.zeros((0, 2))

        inn, out = assemble(pieces_in), assemble(pieces_out)
        if requested > 1:
            return _mr.MultiOut([inn, out])
        return inn

    def h_overlaps(it, args, requested):
        if len(args) != 2 or not is_poly(args[0]) \
                or not is_poly(args[1]):
            return None
        ra = poly_rings(args[0], "overlaps")
        rb = poly_rings(args[1], "overlaps")
        inter = boolean_rings(ra, rb, "intersection")
        if sum(signed_area(r) for r in inter) > 1e-12:
            return np.array([[True]])
        for rings, other in ((ra, rb), (rb, ra)):
            for ring in rings:
                for p in ring:
                    if point_in_rings(p, other):
                        return np.array([[True]])
        # boundary crossing without area (touching edges)
        for ring_a in ra:
            for ring_b in rb:
                for i in range(len(ring_a)):
                    p, q = ring_a[i], ring_a[(i + 1) % len(ring_a)]
                    for j in range(len(ring_b)):
                        a, b = ring_b[j], \
                            ring_b[(j + 1) % len(ring_b)]
                        r, s = q - p, b - a
                        den = r[0] * s[1] - r[1] * s[0]
                        if den == 0:
                            continue
                        qp = a - p
                        t = (qp[0] * s[1] - qp[1] * s[0]) / den
                        u = (qp[0] * r[1] - qp[1] * r[0]) / den
                        if 0 <= t <= 1 and 0 <= u <= 1:
                            return np.array([[True]])
        return np.array([[False]])

    def h_polybool(it, args, requested):
        if len(args) != 5:
            return None
        op = text_of(args[0])
        if op is None or op.strip().lower() not in (
                "intersection", "union", "subtraction", "xor"):
            return None

        def xy_rings(x, y):
            xv = numeric("polybool", x, "x").ravel()
            yv = numeric("polybool", y, "y").ravel()
            if len(xv) != len(yv):
                err("polybool", "x و y هم‌طول‌اند")
            return rings_of_vertices(np.column_stack([xv, yv]))

        rings = boolean_rings(xy_rings(args[1], args[2]),
                              xy_rings(args[3], args[4]),
                              op.strip().lower())
        xs, ys = [], []
        for i, r in enumerate(rings):
            if i:
                xs.append(np.nan)
                ys.append(np.nan)
            closed = np.vstack([r, r[:1]])
            xs.extend(closed[:, 0].tolist())
            ys.extend(closed[:, 1].tolist())
        outs = [np.array(xs, float).reshape(-1, 1),
                np.array(ys, float).reshape(-1, 1)]
        return outs[0] if requested <= 1 \
            else _mr.MultiOut(outs[:requested])

    def h_convhull(it, args, requested):
        if len(args) == 1 and is_poly(args[0]):
            rings = poly_rings(args[0], "convhull")
            pts = np.vstack(rings) if rings else np.zeros((0, 2))
            if len(pts) < 3:
                return make_polyshape([])
            spatial = lazy_import("scipy.spatial")
            try:
                hull = spatial.ConvexHull(pts)
            except Exception:
                err("convhull", "پیکربندی نقاط تبهگن است")
            return make_polyshape([pts[hull.vertices]])
        return None

    def ear_clip(ring):
        """Triangulate a simple polygon (indices into ring)."""
        idx = list(range(len(ring)))
        if signed_area(ring) < 0:
            idx = idx[::-1]
        tris = []
        guard = 0
        while len(idx) > 3:
            guard += 1
            if guard > 100 * len(ring) + 100:
                break
            clipped = False
            for k in range(len(idx)):
                ia, ib, ic = idx[k - 1], idx[k], \
                    idx[(k + 1) % len(idx)]
                a, b, c = ring[ia], ring[ib], ring[ic]
                cross = (b[0] - a[0]) * (c[1] - a[1]) \
                    - (b[1] - a[1]) * (c[0] - a[0])
                if cross <= 0:
                    continue
                ear = True
                for j in idx:
                    if j in (ia, ib, ic):
                        continue
                    p = ring[j]
                    d1 = (b[0] - a[0]) * (p[1] - a[1]) \
                        - (b[1] - a[1]) * (p[0] - a[0])
                    d2 = (c[0] - b[0]) * (p[1] - b[1]) \
                        - (c[1] - b[1]) * (p[0] - b[0])
                    d3 = (a[0] - c[0]) * (p[1] - c[1]) \
                        - (a[1] - c[1]) * (p[0] - c[0])
                    if d1 > 0 and d2 > 0 and d3 > 0:
                        ear = False
                        break
                if ear:
                    tris.append((ia, ib, ic))
                    del idx[k]
                    clipped = True
                    break
            if not clipped:
                break
        if len(idx) == 3:
            tris.append(tuple(idx))
        return tris

    def h_triangulation(it, args, requested):
        if len(args) == 1 and is_poly(args[0]):
            rings = poly_rings(args[0], "triangulation")
            if not rings:
                return struct({
                    "Points": np.zeros((0, 2)),
                    "ConnectivityList": np.zeros((0, 3)),
                    "Constraints": np.zeros((0, 2)),
                })
            if len(rings) == 1:
                P = rings[0]
                tris = ear_clip(P)
            else:
                # holes / multiple regions: Delaunay of all
                # vertices, keep triangles whose centroid is
                # inside the polyshape
                P = np.vstack(rings)
                spatial = lazy_import("scipy.spatial")
                try:
                    tri = spatial.Delaunay(P)
                except Exception:
                    err("triangulation",
                        "پیکربندی نقاط تبهگن است")
                tris = []
                for s in tri.simplices:
                    cen = P[s].mean(axis=0)
                    if point_in_rings(cen, rings):
                        tris.append(tuple(int(v) for v in s))
            T = np.array([[v + 1 for v in t] for t in tris],
                         float) if tris else np.zeros((0, 3))
            return struct({
                "Points": np.asarray(P, float),
                "ConnectivityList": T,
                "Constraints": np.zeros((0, 2)),
            })
        return None

    def fn_boundaryshape(it, args):
        if len(args) != 1 or not is_tri(args[0]):
            err("boundaryshape",
                "boundaryshape(TR) مثلث‌بندی دوبعدی می‌خواهد")
        d = fields_of(args[0])
        P = np.asarray(d["Points"], float)
        T = np.asarray(d["ConnectivityList"], float)
        if P.ndim != 2 or P.shape[1] != 2:
            err("boundaryshape",
                "boundaryshape برای مثلث‌بندی دوبعدی است")
        count = {}
        for row in T:
            s = [int(v) - 1 for v in row]
            for i in range(len(s)):
                e = tuple(sorted((s[i], s[(i + 1) % len(s)])))
                count[e] = count.get(e, 0) + 1
        adjacency = {}
        for (a, b), c in count.items():
            if c == 1:
                adjacency.setdefault(a, []).append(b)
                adjacency.setdefault(b, []).append(a)
        rings = []
        used = set()
        for start in list(adjacency):
            for nxt in adjacency[start]:
                if (start, nxt) in used:
                    continue
                loop = [start]
                prev, cur = start, nxt
                used.add((start, nxt))
                used.add((nxt, start))
                while cur != start:
                    loop.append(cur)
                    nbrs = [v for v in adjacency.get(cur, [])
                            if v != prev]
                    if not nbrs:
                        break
                    nxt2 = nbrs[0]
                    used.add((cur, nxt2))
                    used.add((nxt2, cur))
                    prev, cur = cur, nxt2
                    if len(loop) > len(P) + 2:
                        break
                if cur == start and len(loop) >= 3:
                    rings.append(P[loop])
        return make_polyshape(rings)

    # ---- polybuffer: points/lines/JointType (step 1324, closing
    # fuzz1314 D01/D02; documented MathWorks forms) ----
    def _disk_ring(c, r, n=128):
        ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
        return np.asarray(c, float) + r * np.column_stack(
            [np.cos(ang), np.sin(ang)])

    def _merge_faces(rings):
        """boolean_rings returns arrangement faces (a lens union
        comes back as 3 touching faces); MATLAB polyshape merges
        them into one region.  Cancel directed edges shared by
        two faces and walk what remains."""
        if len(rings) <= 1:
            return rings
        pts = {}
        net = {}

        def key(p):
            k = (round(float(p[0]), 9), round(float(p[1]), 9))
            pts.setdefault(k, np.asarray(p, float))
            return k

        for ring in rings:
            ring = np.asarray(ring, float)
            for i in range(len(ring)):
                a = key(ring[i])
                b = key(ring[(i + 1) % len(ring)])
                if a == b:
                    continue
                if net.get((b, a), 0) > 0:
                    net[(b, a)] -= 1
                    if net[(b, a)] == 0:
                        del net[(b, a)]
                else:
                    net[(a, b)] = net.get((a, b), 0) + 1
        outgoing = {}
        for (a, b), c in net.items():
            outgoing.setdefault(a, []).extend([b] * c)
        out = []
        while outgoing:
            start = next(iter(outgoing))
            ring = [start]
            prev, cur = None, start
            while True:
                nbrs = outgoing.get(cur, [])
                if not nbrs:
                    break
                if prev is None or len(nbrs) == 1:
                    nxt = nbrs[0]
                else:
                    # keep the face on the left: outgoing edge
                    # just clockwise from the reverse direction
                    rev = math.atan2(pts[prev][1] - pts[cur][1],
                                     pts[prev][0] - pts[cur][0])
                    def cw_gap(b):
                        ang = math.atan2(pts[b][1] - pts[cur][1],
                                         pts[b][0] - pts[cur][0])
                        return (rev - ang) % (2 * np.pi)
                    nxt = min(nbrs, key=lambda b: cw_gap(b)
                              if cw_gap(b) > 1e-12 else 2 * np.pi)
                nbrs.remove(nxt)
                if not nbrs:
                    del outgoing[cur]
                prev, cur = cur, nxt
                if cur == start:
                    break
                ring.append(cur)
                if len(ring) > len(pts) + 2:
                    break
            if len(ring) >= 3 and cur == start:
                r = np.array([pts[k] for k in ring])
                if abs(signed_area(r)) > 0:
                    out.append(r)
        return out if out else rings

    def _union_all(rings):
        merged = []
        for ring in rings:
            if len(ring) < 3:
                continue
            merged = [ring] if not merged else _merge_faces(
                boolean_rings(merged, [ring], "union"))
        return merged

    def _capsule_ring(a, b, r, steps=64):
        a = np.asarray(a, float)
        b = np.asarray(b, float)
        u = b - a
        L = float(np.linalg.norm(u))
        if L == 0:
            return _disk_ring(a, r)
        u = u / L
        n = np.array([-u[1], u[0]])
        base = math.atan2(n[1], n[0])
        pts = []
        for k in range(steps + 1):  # arc around b, n -> -n via u
            ang = base - np.pi * k / steps
            pts.append(b + r * np.array([np.cos(ang),
                                         np.sin(ang)]))
        for k in range(1, steps + 1):  # arc around a, -n -> n
            ang = base - np.pi - np.pi * k / steps
            pts.append(a + r * np.array([np.cos(ang),
                                         np.sin(ang)]))
        return np.array(pts)

    def _joint_pts(v, n1, n2, dist, jt, lim, d1=None, d2=None):
        """Outer join point(s) at vertex v for offset normals
        n1/n2 (unit, solid-expanding side) and travel directions
        d1/d2.  Miter point is the offset-line intersection,
        truncated where it would exceed lim*|dist| from v
        (documented MiterLimit, default 3); square join extends
        each offset end by dist along its segment, squaring off
        the corner (full expanded corner at a right angle)."""
        if jt == "square":
            return [v + dist * n1 + dist * d1,
                    v + dist * n2 - dist * d2]
        denom = 1.0 + float(n1 @ n2)
        if abs(denom) < 1e-14:
            return [v + dist * n2]
        m = v + dist * (n1 + n2) / denom
        if np.linalg.norm(m - v) <= lim * abs(dist):
            return [m]
        out = []
        for p in (v + dist * n1, v + dist * n2):
            seg = m - p
            # |p + t*seg - v| = lim*|dist|, root in [0,1]
            qa = float(seg @ seg)
            qb = 2 * float((p - v) @ seg)
            qc = float((p - v) @ (p - v)) - (lim * dist) ** 2
            disc = qb * qb - 4 * qa * qc
            t = 1.0
            if qa > 0 and disc >= 0:
                t = min(1.0, max(0.0,
                                 (-qb + math.sqrt(disc))
                                 / (2 * qa)))
            out.append(p + t * seg)
        return out

    def _offset_ring_joint(ring, dist, jt, lim):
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
            p1, p2 = cur + dist * n1, cur + dist * n2
            cross = d1[0] * d2[1] - d1[1] * d2[0]
            if cross * dist > 1e-14:
                # expanding corner: joint treatment applies
                if jt == "round":
                    a1 = math.atan2(n1[1], n1[0])
                    a2 = math.atan2(n2[1], n2[0])
                    sweep = (a2 - a1) % (2 * np.pi) \
                        if dist > 0 else -((a1 - a2)
                                           % (2 * np.pi))
                    steps = max(2, int(abs(sweep)
                                       / (np.pi / 32)) + 1)
                    for k in range(steps + 1):
                        ang = a1 + sweep * k / steps
                        out.append(cur + dist * np.array(
                            [np.cos(ang), np.sin(ang)]))
                else:
                    out.append(p1)
                    out.extend(_joint_pts(cur, n1, n2, dist,
                                          jt, lim, d1, d2))
                    out.append(p2)
            elif abs(cross) < 1e-14:
                out.append(p2)
            else:
                # contracting corner: intersect offset lines
                A = np.column_stack([d1, -d2])
                try:
                    t = np.linalg.solve(A, p2 - p1)
                    out.append(p1 + t[0] * d1)
                except np.linalg.LinAlgError:
                    out.append(p2)
        dedup = []
        for p in out:
            if not dedup or np.linalg.norm(p - dedup[-1]) > 0:
                dedup.append(p)
        if len(dedup) > 1 and np.linalg.norm(
                dedup[0] - dedup[-1]) == 0:
            dedup.pop()
        return np.array(dedup)

    def _joint_opts(rest):
        opts = parse_name_value("polybuffer", list(rest),
                                ["JointType", "MiterLimit"])
        jt = "round"
        if "JointType" in opts:
            t = text_of(opts["JointType"])
            if t is None or t.strip().lower() not in (
                    "round", "square", "miter"):
                err("polybuffer",
                    "JointType یکی از 'round' و 'square' و "
                    "'miter' است")
            jt = t.strip().lower()
        lim = 3.0
        if "MiterLimit" in opts:
            lim = scalar_of("polybuffer", opts["MiterLimit"],
                            "MiterLimit")
            if lim < 2:
                err("polybuffer",
                    "MiterLimit دست‌کم 2 است")
        return jt, lim

    def h_polybuffer(it, args, requested):
        # Documented forms (MathWorks): polybuffer(pgon,d[,...]),
        # polybuffer(P,'points',d), polybuffer(P,'lines',d[,...])
        # with 'JointType' round/square/miter and 'MiterLimit'.
        # Plain polyshape and (x,y,d) forms delegate to owners.
        if is_poly(args[0]):
            if len(args) == 2:
                return None
            jt, lim = _joint_opts(args[2:])
            dist = scalar_of("polybuffer", args[1], "d")
            rings = poly_rings(args[0], "polybuffer")
            if not rings:
                err("polybuffer", "polyshape ناتهی می‌خواهد")
            if dist == 0:
                return make_polyshape(rings)
            return make_polyshape(
                [_offset_ring_joint(r, dist, jt, lim)
                 for r in rings])
        if len(args) >= 2 and text_of(args[0]) is None \
                and not isinstance(args[0], (StructArray,
                                             CellArray)):
            kind = text_of(args[1]) if len(args) >= 3 else None
            if kind is not None:
                kind = kind.strip().lower()
                if kind not in ("points", "lines"):
                    err("polybuffer",
                        "صورت دوم یکی از 'points' و 'lines' است")
                P = numeric("polybuffer", args[0], "P")
                if P.ndim != 2 or P.shape[1] != 2:
                    err("polybuffer", "P ماتریس دو ستونی است")
                dist = scalar_of("polybuffer", args[2], "d")
                if dist < 0:
                    err("polybuffer",
                        "فاصلهٔ بافر نقطه و خط نامنفی است")
                if kind == "points":
                    if len(args) != 3:
                        err("polybuffer",
                            "polybuffer(P,'points',d) می‌خواهد")
                    if dist == 0 or len(P) == 0:
                        return make_polyshape([])
                    return make_polyshape(_union_all(
                        [_disk_ring(c, dist) for c in P
                         if np.all(np.isfinite(c))]))
                jt, lim = _joint_opts(args[3:])
                if dist == 0 or len(P) == 0:
                    return make_polyshape([])
                # NaN rows separate independent polylines
                chains, cur = [], []
                for row_ in list(P) + [[np.nan, np.nan]]:
                    if np.any(np.isnan(row_)):
                        if cur:
                            chains.append(np.array(cur))
                            cur = []
                    else:
                        cur.append(row_)
                rings = []
                for chain in chains:
                    if len(chain) == 1:
                        rings.append(_disk_ring(chain[0], dist))
                        continue
                    for a, b in zip(chain[:-1], chain[1:]):
                        rings.append(_capsule_ring(a, b, dist))
                    if jt in ("miter", "square"):
                        for i in range(1, len(chain) - 1):
                            v = chain[i]
                            d1 = v - chain[i - 1]
                            d2 = chain[i + 1] - v
                            if np.linalg.norm(d1) == 0 or \
                                    np.linalg.norm(d2) == 0:
                                continue
                            d1 = d1 / np.linalg.norm(d1)
                            d2 = d2 / np.linalg.norm(d2)
                            cross = d1[0] * d2[1] - d1[1] * d2[0]
                            if abs(cross) < 1e-14:
                                continue
                            s = 1.0 if cross > 0 else -1.0
                            n1 = s * np.array([d1[1], -d1[0]])
                            n2 = s * np.array([d2[1], -d2[0]])
                            pts = _joint_pts(v, n1, n2, dist,
                                             jt, lim, d1, d2)
                            rings.append(np.array(
                                [v + dist * n1] + list(pts)
                                + [v + dist * n2]))
                return make_polyshape(_union_all(rings))
            if len(args) == 2:
                # legacy local form polybuffer(P,d): points
                P = numeric("polybuffer", args[0], "P")
                d = numeric("polybuffer", args[1], "d")
                if P.ndim == 2 and P.shape[1] == 2 \
                        and d.size == 1:
                    dist = float(d.ravel()[0])
                    if dist < 0:
                        err("polybuffer",
                            "فاصلهٔ بافر نقطه‌ها نامنفی است")
                    if dist == 0 or len(P) == 0:
                        return make_polyshape([])
                    return make_polyshape(_union_all(
                        [_disk_ring(c, dist) for c in P]))
        return None

    def fn_sortboundaries(it, args):
        if not args or not is_poly(args[0]):
            err("sortboundaries",
                "sortboundaries(pgon) می‌خواهد")
        sortby = "area"
        direction = "descend"
        for a in args[1:]:
            t = text_of(a)
            if t is None:
                err("sortboundaries",
                    "sortboundaries(pgon,sortby,direction)")
            t = t.strip().lower()
            if t in ("area", "perimeter"):
                sortby = t
            elif t in ("ascend", "descend"):
                direction = t
            else:
                err("sortboundaries",
                    "sortby یکی از 'area' و 'perimeter' و "
                    "direction یکی از 'ascend' و 'descend' است")
        rings = poly_rings(args[0], "sortboundaries")
        key = (lambda r: abs(signed_area(r))) \
            if sortby == "area" else ring_perimeter
        rings = sorted(rings, key=key,
                       reverse=(direction == "descend"))
        return make_polyshape(rings)

    def fn_rmslivers(it, args):
        if not args or not is_poly(args[0]):
            err("rmslivers", "rmslivers(pgon) می‌خواهد")
        tol = 0.0
        if len(args) == 2:
            tol = scalar_of("rmslivers", args[1], "tol")
            if tol < 0:
                err("rmslivers", "tol نامنفی است")
        elif len(args) > 2:
            err("rmslivers", "rmslivers(pgon,tol) می‌خواهد")
        rings = poly_rings(args[0], "rmslivers")
        if tol == 0:
            # default: drop only degenerate slivers whose area
            # is negligible against the shape's own scale
            scale = max([abs(signed_area(r)) for r in rings]
                        + [0.0])
            tol = 1e-12 * scale
        kept = [r for r in rings
                if abs(signed_area(r)) > tol]
        return make_polyshape(kept)

    def _turning_samples(ring, n=720):
        """Turning function theta(s), s = arclength fraction,
        sampled at n uniform points (piecewise constant)."""
        ring = np.asarray(ring, float)
        if signed_area(ring) < 0:
            ring = ring[::-1]
        edges = np.roll(ring, -1, axis=0) - ring
        lengths = np.linalg.norm(edges, axis=1)
        total = float(np.sum(lengths))
        if total == 0:
            err("turningdist", "مرز تهی است")
        heading = np.arctan2(edges[:, 1], edges[:, 0])
        # cumulative turning at each vertex, unwrapped so the
        # total over the loop is 2*pi
        turn = np.zeros(len(ring))
        for i in range(1, len(ring)):
            d = heading[i] - heading[i - 1]
            turn[i] = turn[i - 1] + (d + np.pi) % (2 * np.pi) \
                - np.pi
        starts = np.concatenate(
            [[0.0], np.cumsum(lengths)[:-1]]) / total
        s = (np.arange(n) + 0.5) / n
        idx = np.searchsorted(starts, s, side="right") - 1
        # unwrapped heading of the edge containing each sample
        theta = heading[0] + turn[idx]
        return theta

    def fn_turningdist(it, args):
        if len(args) != 2 or not is_poly(args[0]) \
                or not is_poly(args[1]):
            err("turningdist",
                "turningdist(pgon1,pgon2) دو polyshape می‌خواهد")
        rings = []
        for a in args:
            rs = [r for r in poly_rings(a, "turningdist")
                  if signed_area(r) > 0]
            if len(rs) != 1:
                err("turningdist",
                    "هر polyshape یک ناحیهٔ بیرونی می‌خواهد")
            rings.append(rs[0])
        if np.array_equal(rings[0], rings[1]):
            return sc(0.0)
        t1 = _turning_samples(rings[0])
        t2 = _turning_samples(rings[1])
        n = len(t1)
        # distance = min over cyclic shift and constant angle
        # offset of the L2 norm of the turning-function
        # difference (Arkin et al.), sampled uniformly
        best = np.inf
        base = t1 - t1.mean()
        for shift in range(n):
            diff = base - np.roll(t2 - t2.mean(), shift)
            val = float(np.sqrt(np.mean(diff ** 2)))
            if val < best:
                best = val
        return sc(best)

    # ------------------------------------------------ polyarea
    def h_boundary(it, args, requested):
        # boundary(pgon,idx): idx-th stored boundary, so
        # sortboundaries order is observable (MathWorks)
        if len(args) == 2 and is_poly(args[0]):
            idx = scalar_of("boundary", args[1], "idx")
            rings = poly_rings(args[0], "boundary")
            if idx != int(idx) or not 1 <= idx <= len(rings):
                err("boundary",
                    "idx بیرون از شمار مرزهاست")
            ring = rings[int(idx) - 1]
            outs = [ring[:, [0]], ring[:, [1]]]
            return outs[0] if requested <= 1 \
                else _mr.MultiOut(outs[:requested])
        return None

    def h_polyarea(it, args, requested):
        if len(args) == 3 and text_of(args[2]) is None \
                and not isinstance(args[2], (StructArray,
                                             CellArray)):
            X = numeric("polyarea", args[0], "X")
            Y = numeric("polyarea", args[1], "Y")
            dim = scalar_of("polyarea", args[2], "dim")
            if dim not in (1.0, 2.0):
                err("polyarea", "dim یکی از 1 و 2 است")
            if X.shape != Y.shape or X.ndim != 2:
                err("polyarea", "X و Y هم‌اندازه‌اند")
            axis = int(dim) - 1
            cross = X * np.roll(Y, -1, axis=axis) \
                - np.roll(X, -1, axis=axis) * Y
            out = np.abs(np.sum(cross, axis=axis,
                                keepdims=True)) / 2.0
            return out
        return None

    def h_convhulln(it, args, requested):
        if len(args) == 2 and isinstance(args[1], CellArray):
            options = []
            for row in args[1].data:
                for cell in row:
                    t = text_of(cell)
                    if t is None:
                        err("convhulln",
                            "گزینه‌های Qhull سلول رشته‌ای‌اند")
                    options.append(t)
            # Qhull options are accepted; the hull itself is
            # the documented convhulln(P) result
            return delegate(it, "convhulln", [args[0]],
                            requested)
        return None

    # ------------------------------------------------ distances
    _METRICS = ("euclidean", "squaredeuclidean", "cityblock",
                "chebychev", "chebyshev", "minkowski", "cosine",
                "correlation", "hamming", "jaccard", "spearman",
                "seuclidean", "mahalanobis")

    def pair_dist(name, X, Y, metric, p=2.0, extra=None):
        """Rows of X to rows of Y.  'chebychev' is the MATLAB
        spelling; 'chebyshev' is accepted as an alias."""
        metric = metric.strip().lower()
        if metric == "chebyshev":
            metric = "chebychev"
        spatial = lazy_import("scipy.spatial")
        cdist = spatial.distance.cdist
        if metric == "squaredeuclidean":
            return cdist(X, Y, "sqeuclidean")
        if metric == "chebychev":
            return cdist(X, Y, "chebyshev")
        if metric == "minkowski":
            return cdist(X, Y, "minkowski", p=p)
        if metric == "seuclidean":
            if extra is not None:
                V = np.asarray(extra, float).ravel() ** 2
            else:
                V = np.var(X, axis=0, ddof=1) \
                    if len(X) > 1 else np.ones(X.shape[1])
            return cdist(X, Y, "seuclidean", V=V)
        if metric == "mahalanobis":
            if extra is not None:
                cov = np.asarray(extra, float)
            else:
                cov = np.cov(X.T) if len(X) > 1 else np.eye(
                    X.shape[1])
            try:
                VI = np.linalg.inv(np.atleast_2d(cov))
            except np.linalg.LinAlgError:
                err(name, "کوواریانس وارون‌پذیر نیست")
            return cdist(X, Y, "mahalanobis", VI=VI)
        if metric == "spearman":
            stats = lazy_import("scipy.stats")
            RX = np.apply_along_axis(stats.rankdata, 1, X)
            RY = np.apply_along_axis(stats.rankdata, 1, Y)
            return cdist(RX, RY, "correlation")
        if metric in ("euclidean", "cityblock", "cosine",
                      "correlation", "hamming", "jaccard"):
            return cdist(X, Y, metric)
        err(name, f"فاصلهٔ '{metric}' شناخته نیست؛ یکی از "
                  + "، ".join(m for m in _METRICS
                              if m != "chebyshev"))

    def h_pdist(it, args, requested):
        if len(args) >= 2:
            t = text_of(args[1])
            if t is not None and t.strip().lower() == "chebychev":
                X = numeric("pdist", args[0], "X")
                if X.ndim != 2:
                    err("pdist", "X ماتریس مشاهده‌هاست")
                if len(args) > 2:
                    err("pdist",
                        "pdist(X,'chebychev') پارامتر اضافه ندارد")
                if X.shape[0] < 2:
                    return np.empty((1, 0))
                D = pair_dist("pdist", X, X, "chebychev")
                iu = np.triu_indices(X.shape[0], 1)
                return D[iu].reshape(1, -1)
        return None

    def h_pdist2(it, args, requested):
        if len(args) >= 3:
            t = text_of(args[2])
            if t is not None and t.strip().lower() == "chebychev":
                X = numeric("pdist2", args[0], "X")
                Y = numeric("pdist2", args[1], "Y")
                if X.ndim != 2 or Y.ndim != 2 \
                        or X.shape[1] != Y.shape[1]:
                    err("pdist2",
                        "X و Y ماتریس‌های هم‌ستون‌اند")
                D = pair_dist("pdist2", X, Y, "chebychev")
                rest = list(args[3:])
                if not rest:
                    return D
                if len(rest) == 2 and text_of(rest[0]) is not None \
                        and text_of(rest[0]).strip().lower() in (
                            "smallest", "largest"):
                    k = scalar_of("pdist2", rest[1], "K")
                    if k != int(k) or not 1 <= k <= X.shape[0]:
                        err("pdist2",
                            "K عدد صحیح میان 1 و شمار سطرهای "
                            "X است")
                    k = int(k)
                    if text_of(rest[0]).strip().lower() \
                            == "smallest":
                        order = np.argsort(D, axis=0,
                                           kind="stable")[:k]
                    else:
                        order = np.argsort(-D, axis=0,
                                           kind="stable")[:k]
                    dist = np.take_along_axis(D, order, axis=0)
                    if requested > 1:
                        return _mr.MultiOut(
                            [dist, order.astype(float) + 1])
                    return dist
                err("pdist2",
                    "pdist2(X,Y,'chebychev','Smallest',K) یا "
                    "'Largest' می‌خواهد")
        return None

    # ------------------------------------------- createns / knn
    def parse_name_value(name, args, allowed):
        if len(args) % 2:
            err(name, "گزینه‌ها جفت نام و مقدارند")
        opts = {}
        for i in range(0, len(args), 2):
            key = text_of(args[i])
            if key is None:
                err(name, "نام گزینه رشته است")
            match = [a for a in allowed
                     if a.lower() == key.strip().lower()]
            if not match:
                err(name, f"گزینهٔ '{key}' شناخته نیست؛ "
                          "گزینه‌ها: " + "، ".join(allowed))
            opts[match[0]] = args[i + 1]
        return opts

    def is_handle(v):
        return type(v).__name__ == "FunctionHandle"

    def custom_dist(it, name, handle, Y, X):
        """Documented custom distance: distfun(XI,XJ) with XI
        1-by-n and XJ m-by-n returning an m-by-1 distance vector
        (step 1324, closing fuzz1314 D05)."""
        D = np.zeros((len(Y), len(X)))
        for i, q in enumerate(Y):
            try:
                out = it.call_handle(
                    handle,
                    [np.asarray(q, float).reshape(1, -1),
                     np.asarray(X, float)], 1)
            except EvalError:
                raise
            except Exception as e:  # noqa: BLE001
                err(name, f"تابع فاصله خطا داد: {e}")
            v = np.asarray(getattr(out, "data", out))
            if v.dtype == object or np.iscomplexobj(v):
                err(name, "تابع فاصله بردار m×1 برمی‌گرداند")
            if v.size == len(X):
                D[i] = np.asarray(v, float).ravel()
            elif v.size == 1 and len(X) > 1:
                # scalar-returning handle: pair form
                # distfun(xi,xj) per observation (fuzz1314 D05
                # pinned this spelling)
                for j in range(len(X)):
                    try:
                        out = it.call_handle(
                            handle,
                            [np.asarray(q, float).reshape(1, -1),
                             np.asarray(X[j], float)
                             .reshape(1, -1)], 1)
                    except EvalError:
                        raise
                    except Exception as e:  # noqa: BLE001
                        err(name, f"تابع فاصله خطا داد: {e}")
                    w = np.asarray(getattr(out, "data", out))
                    if w.dtype == object or np.iscomplexobj(w) \
                            or w.size != 1:
                        err(name,
                            "تابع فاصله اسکالر یا بردار m×1 "
                            "برمی‌گرداند")
                    D[i, j] = float(np.asarray(w, float)
                                    .ravel()[0])
            else:
                err(name, "تابع فاصله بردار m×1 برمی‌گرداند")
        return D

    def metric_of(name, opts, default="euclidean"):
        metric = default
        if "Distance" in opts:
            if is_handle(opts["Distance"]):
                return opts["Distance"]  # custom distance handle
            t = text_of(opts["Distance"])
            if t is None:
                err(name, "Distance رشته یا هندل تابع است")
            metric = t.strip().lower()
            if metric not in _METRICS:
                err(name, f"Distance یکی از "
                          + "، ".join(
                              m for m in _METRICS
                              if m != "chebyshev") + " است")
        return metric

    def h_createns(it, args, requested):
        if not args:
            return None
        X = numeric("createns", args[0], "X")
        if X.ndim != 2 or X.size == 0:
            err("createns", "X ماتریس مشاهده‌های ناتهی است")
        opts = parse_name_value(
            "createns", list(args[1:]),
            ["Distance", "NSMethod", "BucketSize", "P", "Cov",
             "Scale"])
        metric = metric_of("createns", opts)
        nsmethod = "kdtree"
        if "NSMethod" in opts:
            t = text_of(opts["NSMethod"])
            if t is None or t.strip().lower() not in (
                    "kdtree", "exhaustive"):
                err("createns",
                    "NSMethod یکی از 'kdtree' و 'exhaustive' است")
            nsmethod = t.strip().lower()
        if "BucketSize" in opts:
            bs = scalar_of("createns", opts["BucketSize"],
                           "BucketSize")
            if bs != int(bs) or bs < 1:
                err("createns", "BucketSize عدد صحیح مثبت است")
        dist_param = np.zeros((0, 0))
        if metric == "minkowski":
            p = scalar_of("createns", opts["P"], "P") \
                if "P" in opts else 2.0
            if p < 1:
                err("createns", "P دست‌کم 1 است")
            dist_param = sc(p)
        elif metric == "mahalanobis" and "Cov" in opts:
            dist_param = numeric("createns", opts["Cov"], "Cov")
        elif metric == "seuclidean" and "Scale" in opts:
            dist_param = numeric("createns", opts["Scale"],
                                 "Scale")
        return struct({
            "ModelType": "createns",
            "X": X,
            "Distance": metric,
            "DistParameter": dist_param,
            "NSMethod": nsmethod,
            "NumObservations": sc(X.shape[0]),
            "NumPredictors": sc(X.shape[1]),
        })

    def searcher_parts(name, v):
        d = fields_of(v)
        X = np.asarray(d["X"], float)
        metric = d.get("Distance", "euclidean")
        extra = None
        param = d.get("DistParameter")
        if param is not None and np.asarray(param).size:
            if metric == "minkowski":
                extra = float(np.asarray(param, float)
                              .ravel()[0])
            else:
                extra = np.asarray(param, float)
        return X, metric, extra

    def h_knnsearch(it, args, requested):
        if len(args) < 2:
            return None
        opts = parse_name_value(
            "knnsearch", list(args[2:]),
            ["K", "Distance", "P", "Cov", "Scale", "NSMethod",
             "BucketSize", "IncludeTies", "SortIndices"])
        if is_createns(args[0]):
            X, metric, extra = searcher_parts("knnsearch",
                                              args[0])
            p = extra if metric == "minkowski" \
                and isinstance(extra, float) else 2.0
            if metric != "minkowski":
                pass
            else:
                extra = None
        else:
            X = numeric("knnsearch", args[0], "X")
            if X.ndim != 2 or X.size == 0:
                err("knnsearch", "X ماتریس مشاهده‌هاست")
            metric, extra, p = "euclidean", None, 2.0
        Y = numeric("knnsearch", args[1], "Y")
        if Y.ndim != 2:
            if Y.size == X.shape[1]:
                Y = Y.reshape(1, -1)
            else:
                err("knnsearch", "Y ماتریس پرسش‌هاست")
        if X.shape[1] != Y.shape[1]:
            err("knnsearch",
                "شمار ستون‌های X و Y یکی باشد")
        if "Distance" in opts:
            metric = metric_of("knnsearch", opts, metric)
            extra = None
        if "P" in opts:
            if metric != "minkowski":
                err("knnsearch",
                    "P فقط با Distance برابر minkowski است")
            p = scalar_of("knnsearch", opts["P"], "P")
            if p < 1:
                err("knnsearch", "P دست‌کم 1 است")
        if "Cov" in opts:
            extra = numeric("knnsearch", opts["Cov"], "Cov")
        if "Scale" in opts:
            extra = numeric("knnsearch", opts["Scale"],
                            "Scale")
        if "NSMethod" in opts:
            t = text_of(opts["NSMethod"])
            if t is None or t.strip().lower() not in (
                    "kdtree", "exhaustive"):
                err("knnsearch",
                    "NSMethod یکی از 'kdtree' و 'exhaustive' است")
        k = 1
        if "K" in opts:
            kv = scalar_of("knnsearch", opts["K"], "K")
            if kv != int(kv) or not 1 <= kv <= X.shape[0]:
                err("knnsearch",
                    "K عدد صحیح میان 1 و شمار سطرهای X است")
            k = int(kv)
        include_ties = logical_of(
            "knnsearch", opts["IncludeTies"], "IncludeTies") \
            if "IncludeTies" in opts else False
        sort_indices = logical_of(
            "knnsearch", opts["SortIndices"], "SortIndices") \
            if "SortIndices" in opts else True
        D = custom_dist(it, "knnsearch", metric, Y, X) \
            if is_handle(metric) else \
            pair_dist("knnsearch", Y, X, metric, p, extra)
        order = np.argsort(D, axis=1, kind="stable")
        if include_ties:
            idx_cells, dist_cells = [], []
            for i in range(len(Y)):
                kth = D[i, order[i, k - 1]]
                chosen = [j for j in order[i]
                          if D[i, j] <= kth
                          + 1e-12 * max(1.0, abs(kth))]
                if not sort_indices:
                    chosen = sorted(chosen)
                idx_cells.append(
                    [(np.array(chosen, float) + 1)
                     .reshape(1, -1)])
                dist_cells.append(
                    [D[i, chosen].reshape(1, -1)])
            outs = [CellArray(idx_cells),
                    CellArray(dist_cells)]
            return outs[0] if requested <= 1 \
                else _mr.MultiOut(outs[:requested])
        idx = order[:, :k]
        if not sort_indices:
            idx = np.sort(idx, axis=1)
        dist = np.take_along_axis(D, idx, axis=1)
        outs = [idx.astype(float) + 1, dist]
        return outs[0] if requested <= 1 \
            else _mr.MultiOut(outs[:requested])

    def h_rangesearch(it, args, requested):
        if len(args) < 3:
            return None
        opts = parse_name_value(
            "rangesearch", list(args[3:]),
            ["Distance", "BucketSize", "NSMethod",
             "SortIndices", "P", "Cov", "Scale"])
        if is_createns(args[0]):
            X, metric, extra = searcher_parts("rangesearch",
                                              args[0])
            p = extra if metric == "minkowski" \
                and isinstance(extra, float) else 2.0
            if metric == "minkowski":
                extra = None
        else:
            X = numeric("rangesearch", args[0], "X")
            if X.ndim != 2 or X.size == 0:
                err("rangesearch", "X ماتریس مشاهده‌هاست")
            metric, extra, p = "euclidean", None, 2.0
        Y = numeric("rangesearch", args[1], "Y")
        if Y.ndim != 2:
            if Y.size == X.shape[1]:
                Y = Y.reshape(1, -1)
            else:
                err("rangesearch", "Y ماتریس پرسش‌هاست")
        if X.shape[1] != Y.shape[1]:
            err("rangesearch",
                "شمار ستون‌های Y با X نمی‌خواند")
        r = numeric("rangesearch", args[2], "r").ravel()
        if r.size == 1:
            r = np.full(len(Y), r[0])
        if r.shape != (len(Y),) or np.any(r < 0) \
                or not np.all(np.isfinite(r)):
            err("rangesearch",
                "r اسکالر یا بردار نامنفی هم‌اندازهٔ سطرهای "
                "Y است")
        if "Distance" in opts:
            metric = metric_of("rangesearch", opts, metric)
            extra = None
        if "P" in opts:
            p = scalar_of("rangesearch", opts["P"], "P")
            if p < 1:
                err("rangesearch", "P دست‌کم 1 است")
        if "Cov" in opts:
            extra = numeric("rangesearch", opts["Cov"], "Cov")
        if "Scale" in opts:
            extra = numeric("rangesearch", opts["Scale"],
                            "Scale")
        sort_indices = logical_of(
            "rangesearch", opts["SortIndices"], "SortIndices") \
            if "SortIndices" in opts else True
        D = custom_dist(it, "rangesearch", metric, Y, X) \
            if is_handle(metric) else \
            pair_dist("rangesearch", Y, X, metric, p, extra)
        idx_cells, dist_cells = [], []
        for i in range(len(Y)):
            hits = np.where(D[i] <= r[i])[0]
            if sort_indices:
                hits = hits[np.argsort(D[i, hits],
                                       kind="stable")]
            idx_cells.append(
                [(hits + 1).astype(float).reshape(1, -1)])
            dist_cells.append([D[i, hits].reshape(1, -1)])
        outs = [CellArray(idx_cells), CellArray(dist_cells)]
        return outs[0] if requested <= 1 \
            else _mr.MultiOut(outs[:requested])

    def h_fitcknn(it, args, requested):
        # only the documented 'chebychev' spelling is rewritten
        new_args = []
        changed = False
        for a in args:
            t = text_of(a)
            if t is not None and t.strip().lower() == "chebychev":
                new_args.append("chebyshev")
                changed = True
            else:
                new_args.append(a)
        if changed:
            return delegate(it, "fitcknn", new_args, requested)
        return None

    HANDLERS = {
        "alphaShape": h_alpha_shape,
        "area": h_area,
        "perimeter": h_perimeter,
        "volume": h_volume,
        "surfaceArea": h_surface_area,
        "boundaryFacets": h_boundary_facets,
        "criticalAlpha": h_critical_alpha,
        "alphaSpectrum": h_alpha_spectrum,
        "intersect": h_bool("intersect"),
        "union": h_bool("union"),
        "subtract": h_bool("subtract"),
        "xor": h_bool("xor"),
        "overlaps": h_overlaps,
        "polybool": h_polybool,
        "convhull": h_convhull,
        "triangulation": h_triangulation,
        "polybuffer": h_polybuffer,
        "polyarea": h_polyarea,
        "boundary": h_boundary,
        "convhulln": h_convhulln,
        "pdist": h_pdist,
        "pdist2": h_pdist2,
        "createns": h_createns,
        "knnsearch": h_knnsearch,
        "rangesearch": h_rangesearch,
        "fitcknn": h_fitcknn,
    }

    if not getattr(_mr, "_compat1139_installed", False):
        _mr._compat1139_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            handler = HANDLERS.get(name)
            if handler is not None and guarded(self, name):
                out = handler(self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    cat = "هندسهٔ محاسباتی"
    return {
        "numRegions": (
            fn_num_regions,
            "n = numRegions(shp) — شمار ناحیه‌های جدا از هم در "
            "alphaShape؛ ناحیه‌ها با وجه مشترک به هم پیوسته‌اند.\n"
            "مثال: shp=alphaShape([0 0;1 0;0 1;1 1],10); "
            "n = numRegions(shp)",
            (1, 1), cat),
        "numHoles": (
            fn_num_holes,
            "n = numHoles(shp) — شمار حفره‌های درونی alphaShape "
            "(مکمل کران‌دار درون پوستهٔ محدب).\n"
            "مثال: shp=alphaShape([0 0;1 0;0 1;1 1],10); "
            "n = numHoles(shp)",
            (1, 1), cat),
        "inShape": (
            fn_in_shape,
            "tf = inShape(shp,Q) — تعیین درون alphaShape بودن "
            "نقطه‌های Q (ماتریس m×2 یا m×3)؛ صورت inShape(shp,x,y) "
            "و شناسهٔ ناحیهٔ اختیاری نیز هست.\n"
            "مثال: shp=alphaShape([0 0;1 0;0 1;1 1],10); "
            "tf = inShape(shp,[0.5 0.5;2 2])",
            (-1, 1), cat),
        "alphaTriangulation": (
            fn_alpha_triangulation,
            "[T,P] = alphaTriangulation(shp) — مثلث‌ها (یا "
            "چهاروجهی‌های) دلونی پرکنندهٔ alphaShape و نقطه‌های "
            "آن؛ T شاخص رأس‌هاست.\n"
            "مثال: shp=alphaShape([0 0;1 0;0 1;1 1],10); "
            "[T,P] = alphaTriangulation(shp)",
            (1, 2), cat),
        "boundaryshape": (
            fn_boundaryshape,
            "pgon = boundaryshape(TR) — مرز مثلث‌بندی دوبعدی "
            "به‌صورت polyshape؛ مرزهای آزاد حلقه‌های بیرونی و "
            "حفره‌ها می‌شوند.\n"
            "مثال: dt=delaunayTriangulation([0 0;2 0;0 2]); "
            "pgon = boundaryshape(dt)",
            (1, 1), cat),
        "turningdist": (
            fn_turningdist,
            "d = turningdist(pgon1,pgon2) — فاصلهٔ چرخش میان دو "
            "polyshape بر پایهٔ تابع چرخش مرز، ناوردا نسبت به "
            "انتقال و مقیاس و چرخش.\n"
            "مثال: pg=polyshape([0 1 1 0],[0 0 1 1]); "
            "d = turningdist(pg,pg)",
            (2, 1), cat),
        "sortboundaries": (
            fn_sortboundaries,
            "pgon2 = sortboundaries(pgon,sortby,direction) — "
            "مرتب‌سازی مرزهای polyshape بر حسب 'area' یا "
            "'perimeter' و جهت 'descend' یا 'ascend'.\n"
            "مثال: pg=polyshape({[0 1 1 0],[2 5 5 2]},"
            "{[0 0 1 1],[0 0 3 3]}); "
            "pg2 = sortboundaries(pg,'area','descend')",
            (-1, 1), cat),
        "rmslivers": (
            fn_rmslivers,
            "pgon2 = rmslivers(pgon,tol) — حذف مرزهای باریک و "
            "تبهگن polyshape با مساحت نابیشتر از tol.\n"
            "مثال: pg=polyshape([0 1 1 0],[0 0 1 1]); "
            "pg2 = rmslivers(pg)",
            (-1, 1), cat),
    }
