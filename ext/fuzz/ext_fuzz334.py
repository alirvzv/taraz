"""گام ۳۳۴ — همراهان مستندِ هندسهٔ محاسباتی که در هسته نبودند.

شاهد (fuzz334_scratch.py، سه بذر 334334 و 2718 و 42): 35674
عنصر؛ پیش از این ماژول 7168 ناهمخوانی، پس از آن 1399؛ دلتا
5769 دقیقاً عنصرهای بخش‌های نام‌های تازه است و هیچ بخش پیشین
بدتر نشد. مرجع‌ها: scipy.spatial و فرمول‌های بسته و قرارداد
مستند MathWorks.

نام‌های تازه (۲۵): triangulation و alphaShape و
barycentricToCartesian و cartesianToBarycentric و
edgeAttachments و vertexAttachments و edges و featureEdges و
faceNormal و vertexNormal و isInterior و boundaryFacets و
convexHull و criticalAlpha و alphaSpectrum و nearestNeighbor
و subtract و overlaps و polybool و polybuffer و poly2ccw و
poly2cw و ispolycw و reducem و interpm.

نقص‌های هسته که ماندند در fuzz334-fa.md فهرست‌اند (D1..D9):
جسم delaunayTriangulation و قیدهایش، یال‌های نامتناهی
voronoi، روش‌های intersect و union و xor و buffer روی
polyshape، صورت جسمی روش‌های موجود triangulation
(neighbors و freeBoundary و circumcenter و pointLocation) و
pointLocation بیرونی با 0 به‌جای NaN، گزینهٔ Simplify در
convhull، شکل خروجی isinterior، تابع فاصلهٔ سفارشی pdist، و
area و perimeter روی alphaShape.
"""

import numpy as np


def _cross2(a, b):
    """2-D cross product scalar (np.cross dropped 2-D inputs
    in NumPy 2.0)."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def register(H):
    EvalError = H['EvalError']
    text_of = H['text_of']
    multi_out = H['multi_out']
    StructArray = H['StructArray']
    CellArray = H['CellArray']
    lazy_import = H['lazy_import']

    # ---------------------------------------------------------- helpers
    def struct(fields):
        return StructArray(list(fields), [[fields]])

    def fields_of(obj, name):
        if getattr(obj, 'fields', None) is None:
            raise EvalError(f"{name}: جسم هندسی می‌خواهد")
        return obj.data[0][0]

    def points(x, name, dim=None):
        P = np.asarray(x, dtype=float)
        if P.ndim != 2 or P.shape[1] < 2 or P.shape[0] == 0:
            raise EvalError(f"{name}: ماتریس نقاط n×d می‌خواهد")
        if dim is not None and P.shape[1] != dim:
            raise EvalError(f"{name}: نقاط {dim}بعدی می‌خواهد")
        if not np.all(np.isfinite(P)):
            raise EvalError(f"{name}: نقاط متناهی‌اند")
        return P

    def scalar(x, name):
        a = np.asarray(x, dtype=float).ravel()
        if a.size != 1:
            raise EvalError(f"{name}: اسکالر می‌خواهد")
        return float(a[0])

    def tri_of(obj, name):
        row = fields_of(obj, name)
        if 'Points' not in row or 'ConnectivityList' not in row:
            raise EvalError(f"{name}: triangulation می‌خواهد")
        return (np.asarray(row['Points'], float),
                np.asarray(row['ConnectivityList'], float))

    def alpha_of(obj, name):
        row = fields_of(obj, name)
        if 'Points' not in row or 'Alpha' not in row:
            raise EvalError(f"{name}: alphaShape می‌خواهد")
        return (np.asarray(row['Points'], float),
                float(np.asarray(row['Alpha'], float).ravel()[0]))

    def delaunay(P, name):
        spatial = lazy_import('scipy.spatial')
        try:
            return spatial.Delaunay(P)
        except Exception:
            raise EvalError(f"{name}: پیکربندی نقاط تبهگن است")

    def circumradii(P, simplices):
        out = []
        for s in simplices:
            a, b, c = P[s[0]], P[s[1]], P[s[2]]
            la = np.linalg.norm(b - c)
            lb = np.linalg.norm(a - c)
            lc = np.linalg.norm(a - b)
            area2 = abs(_cross2(b - a, c - a))
            out.append(la * lb * lc / (2 * area2)
                       if area2 > 0 else np.inf)
        return np.array(out)

    def included_triangles(P, alpha, name):
        tri = delaunay(P, name)
        radii = circumradii(P, tri.simplices)
        keep = radii <= alpha * (1 + 1e-12) if np.isfinite(alpha) \
            else np.ones(len(radii), bool)
        return tri, radii, keep

    # ------------------------------------------------- polygon helpers
    def rings_of_vertices(V):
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

    def signed_area(ring):
        return 0.5 * float(np.sum(
            ring[:, 0] * np.roll(ring[:, 1], -1)
            - np.roll(ring[:, 0], -1) * ring[:, 1]))

    def polyshape_rings(obj, name):
        row = fields_of(obj, name)
        if 'Vertices' not in row:
            raise EvalError(f"{name}: polyshape می‌خواهد")
        return rings_of_vertices(row['Vertices'])

    def make_polyshape(rings):
        rings = [r for r in rings if len(r) >= 3
                 and abs(signed_area(r)) > 0]
        if not rings:
            return struct({
                'Vertices': np.zeros((0, 2)),
                'Area': np.array([[0.0]]),
                'Perimeter': np.array([[0.0]]),
                'NumRegions': np.array([[0.0]]),
                'NumHoles': np.array([[0.0]]),
                'Centroid': np.array([[np.nan, np.nan]]),
            })
        verts = []
        for i, r in enumerate(rings):
            if i:
                verts.append([np.nan, np.nan])
            verts.extend(r.tolist())
        area = sum(signed_area(r) for r in rings)
        perim = sum(float(np.sum(np.linalg.norm(
            np.roll(r, -1, axis=0) - r, axis=1))) for r in rings)
        cx = cy = 0.0
        for r in rings:
            x, y = r[:, 0], r[:, 1]
            xn, yn = np.roll(x, -1), np.roll(y, -1)
            cr = x * yn - xn * y
            cx += np.sum((x + xn) * cr)
            cy += np.sum((y + yn) * cr)
        cen = np.array([[cx / (6 * area), cy / (6 * area)]]) \
            if area != 0 else np.array([[np.nan, np.nan]])
        return struct({
            'Vertices': np.array(verts, float),
            'Area': np.array([[abs(area)]]),
            'Perimeter': np.array([[perim]]),
            'NumRegions': np.array(
                [[float(sum(1 for r in rings
                             if signed_area(r) > 0))]]),
            'NumHoles': np.array(
                [[float(sum(1 for r in rings
                             if signed_area(r) < 0))]]),
            'Centroid': cen,
        })

    def point_in_rings(q, rings):
        inside = False
        for ring in rings:
            n = len(ring)
            for i in range(n):
                a, b = ring[i], ring[(i + 1) % n]
                if (a[1] > q[1]) != (b[1] > q[1]):
                    xint = a[0] + (q[1] - a[1]) * (b[0] - a[0]) \
                        / (b[1] - a[1])
                    if q[0] < xint:
                        inside = not inside
        return inside

    def boolean_rings(rings_a, rings_b, op):
        """Polygon boolean by segment arrangement + face walk.

        Every directed sub-segment's left face is classified by a
        sample point offset to its left; cycles whose left face
        satisfies op(inA, inB) are emitted (CCW outer, CW hole).
        """
        segs = []          # (p, q, owner) owner 0=A, 1=B
        for owner, rings in enumerate((rings_a, rings_b)):
            for ring in rings:
                n = len(ring)
                for i in range(n):
                    segs.append((ring[i], ring[(i + 1) % n], owner))
        if not segs:
            return []
        splits = [[0.0, 1.0] for _ in segs]
        for i in range(len(segs)):
            p, r = segs[i][0], segs[i][1] - segs[i][0]
            for j in range(i + 1, len(segs)):
                q, s = segs[j][0], segs[j][1] - segs[j][0]
                den = _cross2(r, s)
                if abs(den) > 1e-14:
                    t = _cross2(q - p, s) / den
                    u = _cross2(q - p, r) / den
                    if -1e-10 <= t <= 1 + 1e-10 \
                            and -1e-10 <= u <= 1 + 1e-10:
                        splits[i].append(min(max(t, 0.0), 1.0))
                        splits[j].append(min(max(u, 0.0), 1.0))
                elif abs(_cross2(q - p, r)) < 1e-12:
                    # collinear: split at projected endpoints
                    rr = r @ r
                    ss = s @ s
                    if rr > 0:
                        for pt in (q, q + s):
                            t = (pt - p) @ r / rr
                            if 0 < t < 1:
                                splits[i].append(t)
                    if ss > 0:
                        for pt in (p, p + r):
                            u = (pt - q) @ s / ss
                            if 0 < u < 1:
                                splits[j].append(u)
        nodes = {}
        node_pts = []

        def node(pt):
            key = (round(float(pt[0]), 9), round(float(pt[1]), 9))
            if key not in nodes:
                nodes[key] = len(node_pts)
                node_pts.append(np.array(key, float))
            return nodes[key]

        undirected = set()
        for (p, q, _owner), ts in zip(segs, splits):
            ts = sorted(set(round(t, 12) for t in ts))
            for t0, t1 in zip(ts, ts[1:]):
                if t1 - t0 < 1e-12:
                    continue
                a = node(p + t0 * (q - p))
                b = node(p + t1 * (q - p))
                if a != b:
                    undirected.add((min(a, b), max(a, b)))
        outgoing = {}
        for a, b in undirected:
            outgoing.setdefault(a, []).append(b)
            outgoing.setdefault(b, []).append(a)
        for a in outgoing:
            outgoing[a].sort(key=lambda b: np.arctan2(
                node_pts[b][1] - node_pts[a][1],
                node_pts[b][0] - node_pts[a][0]))
        scale = max(1.0, float(np.max(np.abs(node_pts))))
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
                    # predecessor in CCW order keeps face on left
                    w = nbrs[(idx - 1) % len(nbrs)]
                    edge = (v, w)
                    if edge == start:
                        break
                if len(cycle) < 3:
                    continue
                ring = np.array([node_pts[i] for i in cycle])
                if abs(signed_area(ring)) < 1e-13 * scale:
                    continue
                # classify left face from first edge midpoint
                p, q = ring[0], ring[1]
                d = q - p
                L = np.linalg.norm(d)
                if L == 0:
                    continue
                left = np.array([-d[1], d[0]]) / L
                sample = 0.5 * (p + q) + left * min(1e-7 * scale,
                                                    1e-4 * L)
                in_a = point_in_rings(sample, rings_a)
                in_b = point_in_rings(sample, rings_b)
                keep = {
                    'intersection': in_a and in_b,
                    'union': in_a or in_b,
                    'subtraction': in_a and not in_b,
                    'xor': in_a != in_b,
                }[op]
                if keep:
                    out_rings.append(ring)
        return out_rings

    def offset_ring(ring, dist):
        """Offset one oriented ring; arcs at expanding corners."""
        if signed_area(ring) < 0:
            # hole: solid is outside, expanding solid shrinks hole
            pass
        n = len(ring)
        out = []
        for i in range(n):
            prev = ring[i - 1]
            cur = ring[i]
            nxt = ring[(i + 1) % n]
            d1 = cur - prev
            d2 = nxt - cur
            d1 = d1 / np.linalg.norm(d1)
            d2 = d2 / np.linalg.norm(d2)
            # right normal: outward for CCW outer, into hole for
            # CW hole -- both expand the solid for dist > 0
            n1 = np.array([d1[1], -d1[0]])
            n2 = np.array([d2[1], -d2[0]])
            p1 = cur + dist * n1
            p2 = cur + dist * n2
            cross = _cross2(d1, d2)
            if cross * dist > 1e-14:
                # expanding corner: arc around cur
                a1 = np.arctan2(n1[1], n1[0])
                a2 = np.arctan2(n2[1], n2[0])
                sweep = (a2 - a1) % (2 * np.pi) if dist > 0 \
                    else -((a1 - a2) % (2 * np.pi))
                steps = max(2, int(abs(sweep) / (np.pi / 32)) + 1)
                for k in range(steps + 1):
                    ang = a1 + sweep * k / steps
                    out.append(cur + dist
                               * np.array([np.cos(ang),
                                           np.sin(ang)]))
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
        return np.array(out)

    # ---------------------------------------------------- triangulation
    def b_triangulation(it, args):
        if len(args) == 2:
            T = np.asarray(args[0], dtype=float)
            P = points(args[1], 'triangulation')
        elif len(args) >= 3:
            T = np.asarray(args[0], dtype=float)
            cols = [np.asarray(a, dtype=float).ravel()
                    for a in args[1:]]
            if len(set(len(c) for c in cols)) != 1:
                raise EvalError(
                    "triangulation: مختصات هم‌طول‌اند")
            P = points(np.column_stack(cols), 'triangulation')
        else:
            raise EvalError(
                "triangulation: triangulation(T,P) می‌خواهد")
        if T.ndim != 2 or T.shape[1] not in (3, P.shape[1] + 1) \
                or T.shape[0] == 0:
            raise EvalError(
                "triangulation: T هر سطر d+1 اندیس دارد")
        if not np.all(np.isfinite(T)) \
                or np.any(T != np.round(T)) \
                or np.min(T) < 1 or np.max(T) > len(P):
            raise EvalError(
                "triangulation: اندیس‌ها در بازهٔ نقاط‌اند")
        return struct({'Points': P, 'ConnectivityList': T})

    def b_edges(it, args):
        if len(args) != 1:
            raise EvalError("edges: edges(TR) می‌خواهد")
        _P, T = tri_of(args[0], 'edges')
        es = set()
        for s in T.astype(int):
            for i in range(len(s)):
                for j in range(i + 1, len(s)):
                    es.add(tuple(sorted((s[i], s[j]))))
        return np.array(sorted(es), float)

    def _attachments(args, name, kind):
        if not 1 <= len(args) <= 3:
            raise EvalError(f"{name}: {name}(TR, id) می‌خواهد")
        _P, T = tri_of(args[0], name)
        Ti = T.astype(int)
        if kind == 'edge':
            if len(args) == 3:
                # documented edgeAttachments(TR,startID,endID)
                # form (step 1324, closing fuzz1314 D03)
                starts = np.asarray(args[1], dtype=float).ravel()
                ends = np.asarray(args[2], dtype=float).ravel()
                if starts.size == 1 and ends.size > 1:
                    starts = np.full(ends.shape, starts[0])
                if ends.size == 1 and starts.size > 1:
                    ends = np.full(starts.shape, ends[0])
                if starts.shape != ends.shape or starts.size == 0:
                    raise EvalError(
                        "edgeAttachments: startID و endID "
                        "هم‌اندازه‌اند")
                ids = np.concatenate([starts, ends])
                if not np.all(np.isfinite(ids)) \
                        or np.any(ids != np.round(ids)) \
                        or np.min(ids) < 1 \
                        or np.max(ids) > len(_P):
                    raise EvalError(
                        "edgeAttachments: شناسهٔ رأس در بازهٔ "
                        "نقاط است")
                queries = [tuple(sorted((int(a), int(b))))
                           for a, b in zip(starts, ends)]
            elif len(args) == 2:
                E = np.asarray(args[1], dtype=float)
                if E.ndim == 1:
                    E = E.reshape(1, -1)
                queries = [tuple(sorted(int(round(v))
                                        for v in row))
                           for row in E]
            else:
                raise EvalError("edgeAttachments: یال‌ها می‌خواهد")
            cells = []
            for e in queries:
                cells.append([np.array(
                    [[j + 1 for j, s in enumerate(Ti)
                      if e[0] in s and e[1] in s]], float)
                    if any(e[0] in s and e[1] in s for s in Ti)
                    else np.zeros((1, 0))])
            return CellArray(cells)
        if len(args) == 2:
            V = np.asarray(args[1], dtype=float).ravel()
        else:
            V = np.arange(1, int(np.max(Ti)) + 1, dtype=float)
        cells = []
        for v in V:
            hits = [j + 1 for j, s in enumerate(Ti) if int(v) in s]
            cells.append([np.array([hits], float)
                          if hits else np.zeros((1, 0))])
        return CellArray(cells)

    def b_edge_attachments(it, args):
        return _attachments(args, 'edgeAttachments', 'edge')

    def b_vertex_attachments(it, args):
        return _attachments(args, 'vertexAttachments', 'vertex')

    def _face_normals(P, T):
        if P.shape[1] != 3:
            raise EvalError("faceNormal: نقاط سه‌بعدی می‌خواهد")
        out = []
        for s in T.astype(int) - 1:
            nrm = np.cross(P[s[1]] - P[s[0]], P[s[2]] - P[s[0]])
            L = np.linalg.norm(nrm)
            out.append(nrm / L if L > 0 else nrm)
        return np.array(out)

    def b_face_normal(it, args):
        if not 1 <= len(args) <= 2:
            raise EvalError("faceNormal: faceNormal(TR, id)")
        P, T = tri_of(args[0], 'faceNormal')
        N = _face_normals(P, T)
        if len(args) == 2:
            ids = np.asarray(args[1], dtype=float).ravel()
            N = N[[int(v) - 1 for v in ids]]
        return N

    def b_vertex_normal(it, args):
        if not 1 <= len(args) <= 2:
            raise EvalError("vertexNormal: vertexNormal(TR, id)")
        P, T = tri_of(args[0], 'vertexNormal')
        N = _face_normals(P, T)
        vn = np.zeros_like(P)
        for s, nrm in zip(T.astype(int) - 1, N):
            for v in s:
                vn[v] += nrm
        L = np.linalg.norm(vn, axis=1, keepdims=True)
        vn = np.divide(vn, L, out=np.zeros_like(vn), where=L > 0)
        if len(args) == 2:
            ids = np.asarray(args[1], dtype=float).ravel()
            vn = vn[[int(v) - 1 for v in ids]]
        return vn

    def b_feature_edges(it, args):
        if not 1 <= len(args) <= 2:
            raise EvalError(
                "featureEdges: featureEdges(TR, angle)")
        P, T = tri_of(args[0], 'featureEdges')
        angle = scalar(args[1], 'featureEdges') \
            if len(args) == 2 else 60.0
        N = _face_normals(P, T)
        emap = {}
        for fi, s in enumerate(T.astype(int)):
            for e in [(s[0], s[1]), (s[1], s[2]), (s[2], s[0])]:
                emap.setdefault(tuple(sorted(e)), []).append(fi)
        out = []
        for e, fs in sorted(emap.items()):
            if len(fs) == 1:
                out.append(e)
            else:
                cosang = np.clip(N[fs[0]] @ N[fs[1]], -1, 1)
                if np.degrees(np.arccos(cosang)) > angle:
                    out.append(e)
        return np.array(out, float) if out else np.zeros((0, 2))

    def _barycentric(args, name, forward):
        if len(args) != 3:
            raise EvalError(f"{name}: {name}(TR, ID, B) می‌خواهد")
        P, T = tri_of(args[0], name)
        ids = np.asarray(args[1], dtype=float).ravel()
        M = np.asarray(args[2], dtype=float)
        if M.ndim == 1:
            M = M.reshape(1, -1)
        if len(ids) == 1 and len(M) > 1:
            ids = np.repeat(ids, len(M))
        if len(ids) != len(M):
            raise EvalError(f"{name}: ID و سطرها هم‌شمارند")
        out = []
        for idv, row in zip(ids, M):
            s = T[int(idv) - 1].astype(int) - 1
            verts = P[s]
            if forward:
                out.append(row @ verts)
            else:
                A = np.vstack([verts.T, np.ones(len(s))])
                rhs = np.concatenate([row, [1.0]])
                try:
                    out.append(np.linalg.solve(A, rhs))
                except np.linalg.LinAlgError:
                    raise EvalError(
                        f"{name}: سیمپلکس تبهگن است")
        return np.array(out)

    def b_bary_to_cart(it, args):
        return _barycentric(args, 'barycentricToCartesian', True)

    def b_cart_to_bary(it, args):
        return _barycentric(args, 'cartesianToBarycentric', False)

    # ------------------------------------------------------ alphaShape
    def b_alpha_shape(it, args):
        # alphaShape(P), alphaShape(P,alpha), alphaShape(x,y),
        # alphaShape(x,y,alpha), name-value Hole/RegionThreshold
        rest = list(args)
        opts = {'HoleThreshold': 0.0, 'RegionThreshold': 0.0}
        while len(rest) >= 2 and text_of(rest[-2]) is not None:
            key = text_of(rest[-2])
            match = [k for k in opts if k.lower() == key.lower()]
            if not match:
                raise EvalError(
                    f"alphaShape: گزینهٔ ناشناخته '{key}'")
            opts[match[0]] = scalar(rest[-1], 'alphaShape')
            rest = rest[:-2]
        alpha = None
        if len(rest) == 1:
            P = points(rest[0], 'alphaShape', dim=2)
        elif len(rest) == 2:
            a = np.asarray(rest[1], dtype=float)
            if a.size == 1:
                P = points(rest[0], 'alphaShape', dim=2)
                alpha = float(a.ravel()[0])
            else:
                x = np.asarray(rest[0], dtype=float).ravel()
                y = a.ravel()
                if len(x) != len(y):
                    raise EvalError("alphaShape: x و y هم‌طول‌اند")
                P = points(np.column_stack([x, y]),
                           'alphaShape', dim=2)
        elif len(rest) == 3:
            x = np.asarray(rest[0], dtype=float).ravel()
            y = np.asarray(rest[1], dtype=float).ravel()
            if len(x) != len(y):
                raise EvalError("alphaShape: x و y هم‌طول‌اند")
            P = points(np.column_stack([x, y]),
                       'alphaShape', dim=2)
            alpha = scalar(rest[2], 'alphaShape')
        else:
            raise EvalError(
                "alphaShape: alphaShape(P, alpha) می‌خواهد")
        if len(P) < 3:
            raise EvalError("alphaShape: دست‌کم سه نقطه می‌خواهد")
        if alpha is not None and not (alpha > 0):
            raise EvalError("alphaShape: alpha مثبت است")
        if alpha is None:
            alpha = _critical_alpha(P, 'one-region')
        return struct({
            'Points': P,
            'Alpha': np.array([[alpha]]),
            'HoleThreshold': np.array([[opts['HoleThreshold']]]),
            'RegionThreshold': np.array(
                [[opts['RegionThreshold']]]),
        })

    def _critical_alpha(P, mode):
        tri = delaunay(P, 'criticalAlpha')
        radii = circumradii(P, tri.simplices)
        if mode == 'all-points':
            best = np.full(len(P), np.inf)
            for s, r in zip(tri.simplices, radii):
                for v in s:
                    best[v] = min(best[v], r)
            return float(np.max(best))
        # one-region: smallest alpha whose included triangles
        # cover and connect every point
        parent = list(range(len(P)))

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        covered = np.zeros(len(P), bool)
        for s, r in sorted(zip(tri.simplices, radii),
                           key=lambda t: t[1]):
            for v in s:
                covered[v] = True
                parent[find(s[0])] = find(v)
            if covered.all() \
                    and len(set(find(i) for i in range(len(P)))) == 1:
                return float(r)
        return float(np.max(radii))

    def b_critical_alpha(it, args):
        if not 1 <= len(args) <= 2:
            raise EvalError(
                "criticalAlpha: criticalAlpha(shp, type)")
        P, _alpha = alpha_of(args[0], 'criticalAlpha')
        mode = text_of(args[1]).lower() if len(args) == 2 \
            else 'one-region'
        if mode not in ('all-points', 'one-region'):
            raise EvalError(
                "criticalAlpha: نوع 'all-points' یا "
                "'one-region' است")
        return np.array([[_critical_alpha(P, mode)]])

    def b_alpha_spectrum(it, args):
        if len(args) != 1:
            raise EvalError("alphaSpectrum: alphaSpectrum(shp)")
        P, _alpha = alpha_of(args[0], 'alphaSpectrum')
        tri = delaunay(P, 'alphaSpectrum')
        radii = circumradii(P, tri.simplices)
        return np.unique(np.round(radii, 12)).reshape(-1, 1)

    def b_boundary_facets(it, args):
        if len(args) != 1:
            raise EvalError("boundaryFacets: boundaryFacets(shp)")
        P, alpha = alpha_of(args[0], 'boundaryFacets')
        tri, _radii, keep = included_triangles(
            P, alpha, 'boundaryFacets')
        count = {}
        for s in tri.simplices[keep]:
            s = s + 1
            for e in [(s[0], s[1]), (s[1], s[2]), (s[2], s[0])]:
                key = tuple(sorted(e))
                count[key] = count.get(key, 0) + 1
        facets = sorted(e for e, c in count.items() if c == 1)
        return np.array(facets, float) if facets \
            else np.zeros((0, 2))

    def b_is_interior(it, args):
        if len(args) == 2:
            Q = points(args[1], 'isInterior')
            row = fields_of(args[0], 'isInterior')
            if 'Alpha' in row:
                P, alpha = alpha_of(args[0], 'isInterior')
                tri, _r, keep = included_triangles(
                    P, alpha, 'isInterior')
                simplices = tri.simplices[keep]
            elif 'ConnectivityList' in row:
                P, T = tri_of(args[0], 'isInterior')
                simplices = T.astype(int) - 1
            else:
                raise EvalError(
                    "isInterior: alphaShape یا triangulation")
        elif len(args) == 3:
            Q = np.column_stack([
                np.asarray(args[1], dtype=float).ravel(),
                np.asarray(args[2], dtype=float).ravel()])
            return b_is_interior(it, [args[0], Q])
        else:
            raise EvalError("isInterior: isInterior(shp, Q)")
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
        # data points of an alpha shape are interior/boundary
        return out.reshape(-1, 1)

    def b_convex_hull(it, args):
        if len(args) != 1:
            raise EvalError("convexHull: convexHull(shp)")
        row = fields_of(args[0], 'convexHull')
        if 'Points' not in row:
            raise EvalError(
                "convexHull: alphaShape یا triangulation")
        P = points(row['Points'], 'convexHull', dim=2)
        spatial = lazy_import('scipy.spatial')
        try:
            hull = spatial.ConvexHull(P)
        except Exception:
            raise EvalError("convexHull: پیکربندی تبهگن است")
        k = np.concatenate([hull.vertices, hull.vertices[:1]]) + 1
        return multi_out(it, [k.reshape(-1, 1).astype(float),
                              np.array([[hull.volume]])])

    def b_nearest_neighbor(it, args):
        if not 2 <= len(args) <= 3:
            raise EvalError(
                "nearestNeighbor: nearestNeighbor(DT, Q)")
        obj = args[0]
        if getattr(obj, 'fields', None) is not None:
            row = fields_of(obj, 'nearestNeighbor')
            if 'Points' not in row:
                raise EvalError(
                    "nearestNeighbor: جسم نقاط‌دار می‌خواهد")
            P = np.asarray(row['Points'], float)
        else:
            P = points(obj, 'nearestNeighbor')
        if len(args) == 3:
            Q = np.column_stack([
                np.asarray(args[1], dtype=float).ravel(),
                np.asarray(args[2], dtype=float).ravel()])
        else:
            Q = points(args[1], 'nearestNeighbor')
        if Q.shape[1] != P.shape[1]:
            raise EvalError(
                "nearestNeighbor: بعد نقاط و پرسش یکی است")
        D = np.linalg.norm(Q[:, None, :] - P[None, :, :], axis=2)
        idx = np.argmin(D, axis=1)
        return multi_out(it, [
            (idx + 1).reshape(-1, 1).astype(float),
            D[np.arange(len(Q)), idx].reshape(-1, 1)])

    # --------------------------------------------- polyshape boolean
    def b_subtract(it, args):
        if len(args) != 2:
            raise EvalError("subtract: subtract(pg1, pg2)")
        rings_a = polyshape_rings(args[0], 'subtract')
        rings_b = polyshape_rings(args[1], 'subtract')
        return make_polyshape(
            boolean_rings(rings_a, rings_b, 'subtraction'))

    def b_overlaps(it, args):
        if len(args) != 2:
            raise EvalError("overlaps: overlaps(pg1, pg2)")
        rings_a = polyshape_rings(args[0], 'overlaps')
        rings_b = polyshape_rings(args[1], 'overlaps')
        inter = boolean_rings(rings_a, rings_b, 'intersection')
        area = sum(signed_area(r) for r in inter)
        if area > 1e-12:
            return np.array([[True]])
        # boundary contact also counts as overlapping
        for ra in rings_a:
            for rb in rings_b:
                for p in ra:
                    if point_in_rings(p, [rb]):
                        return np.array([[True]])
                for p in rb:
                    if point_in_rings(p, [ra]):
                        return np.array([[True]])
        return np.array([[False]])

    def _xy_rings(x, y, name):
        x = np.asarray(x, dtype=float).ravel()
        y = np.asarray(y, dtype=float).ravel()
        if len(x) != len(y):
            raise EvalError(f"{name}: x و y هم‌طول‌اند")
        return rings_of_vertices(np.column_stack([x, y]))

    def b_polybool(it, args):
        if len(args) != 5:
            raise EvalError(
                "polybool: polybool(op, x1, y1, x2, y2)")
        op = text_of(args[0])
        if op is None or op.lower() not in (
                'intersection', 'union', 'subtraction', 'xor'):
            raise EvalError(
                "polybool: op یکی از intersection و union و "
                "subtraction و xor است")
        rings_a = _xy_rings(args[1], args[2], 'polybool')
        rings_b = _xy_rings(args[3], args[4], 'polybool')
        if not rings_a or not rings_b:
            raise EvalError("polybool: چندضلعی معتبر می‌خواهد")
        rings = boolean_rings(rings_a, rings_b, op.lower())
        xs, ys = [], []
        for i, r in enumerate(rings):
            if i:
                xs.append(np.nan)
                ys.append(np.nan)
            closed = np.vstack([r, r[:1]])
            xs.extend(closed[:, 0].tolist())
            ys.extend(closed[:, 1].tolist())
        return multi_out(it, [
            np.array(xs, float).reshape(-1, 1),
            np.array(ys, float).reshape(-1, 1)])

    def b_polybuffer(it, args):
        if len(args) == 2:
            rings = polyshape_rings(args[0], 'polybuffer')
            dist = scalar(args[1], 'polybuffer')
            if not rings:
                raise EvalError(
                    "polybuffer: polyshape ناتهی می‌خواهد")
            return make_polyshape(
                [offset_ring(r, dist) for r in rings])
        if len(args) == 3:
            rings = _xy_rings(args[0], args[1], 'polybuffer')
            dist = scalar(args[2], 'polybuffer')
            if not rings:
                raise EvalError(
                    "polybuffer: چندضلعی دست‌کم سه رأس دارد")
            xs, ys = [], []
            for i, r in enumerate(rings):
                if i:
                    xs.append(np.nan)
                    ys.append(np.nan)
                off = offset_ring(r, dist)
                closed = np.vstack([off, off[:1]])
                xs.extend(closed[:, 0].tolist())
                ys.extend(closed[:, 1].tolist())
            return multi_out(it, [
                np.array(xs, float).reshape(-1, 1),
                np.array(ys, float).reshape(-1, 1)])
        raise EvalError(
            "polybuffer: polybuffer(pg, d) یا polybuffer(x, y, d)")

    # ------------------------------------------- orientation helpers
    def _orient(it, args, name, want_cw):
        if len(args) != 2:
            raise EvalError(f"{name}: {name}(x, y) می‌خواهد")
        rings = _xy_rings(args[0], args[1], name)
        if not rings:
            raise EvalError(f"{name}: چندضلعی معتبر می‌خواهد")
        xs, ys = [], []
        for i, r in enumerate(rings):
            if i:
                xs.append(np.nan)
                ys.append(np.nan)
            if (signed_area(r) < 0) != want_cw:
                r = r[::-1]
            xs.extend(r[:, 0].tolist())
            ys.extend(r[:, 1].tolist())
        return multi_out(it, [
            np.array(xs, float).reshape(-1, 1),
            np.array(ys, float).reshape(-1, 1)])

    def b_poly2ccw(it, args):
        return _orient(it, args, 'poly2ccw', False)

    def b_poly2cw(it, args):
        return _orient(it, args, 'poly2cw', True)

    def b_ispolycw(it, args):
        if len(args) != 2:
            raise EvalError("ispolycw: ispolycw(x, y) می‌خواهد")
        rings = _xy_rings(args[0], args[1], 'ispolycw')
        if not rings:
            raise EvalError("ispolycw: چندضلعی معتبر می‌خواهد")
        return np.array([[signed_area(r) < 0] for r in rings])

    # ------------------------------------------------ reducem/interpm
    def _latlon(args, name):
        if len(args) < 2:
            raise EvalError(f"{name}: {name}(lat, lon, tol)")
        lat = np.asarray(args[0], dtype=float).ravel()
        lon = np.asarray(args[1], dtype=float).ravel()
        if len(lat) != len(lon) or len(lat) < 2:
            raise EvalError(f"{name}: lat و lon هم‌طول‌اند")
        return lat, lon

    def b_reducem(it, args):
        lat, lon = _latlon(args, 'reducem')
        tol = scalar(args[2], 'reducem') if len(args) >= 3 else 0.01
        if tol < 0:
            raise EvalError("reducem: tol نامنفی است")
        P = np.column_stack([lon, lat])
        keep = np.zeros(len(P), bool)
        keep[0] = keep[-1] = True
        stack = [(0, len(P) - 1)]
        while stack:
            i, j = stack.pop()
            if j <= i + 1:
                continue
            a, b = P[i], P[j]
            ab = b - a
            L = np.linalg.norm(ab)
            if L == 0:
                d = np.linalg.norm(P[i + 1:j] - a, axis=1)
            else:
                d = np.abs(_cross2(ab, P[i + 1:j] - a)) / L
            k = int(np.argmax(d))
            if d[k] > tol:
                keep[i + 1 + k] = True
                stack.append((i, i + 1 + k))
                stack.append((i + 1 + k, j))
        return multi_out(it, [lat[keep].reshape(-1, 1),
                              lon[keep].reshape(-1, 1)])

    def b_interpm(it, args):
        lat, lon = _latlon(args, 'interpm')
        if len(args) < 3:
            raise EvalError(
                "interpm: interpm(lat, lon, maxdist) می‌خواهد")
        maxdist = scalar(args[2], 'interpm')
        if maxdist <= 0:
            raise EvalError("interpm: maxdist مثبت است")
        out_lat, out_lon = [lat[0]], [lon[0]]
        for i in range(len(lat) - 1):
            seg = np.hypot(lat[i + 1] - lat[i],
                           lon[i + 1] - lon[i])
            steps = max(1, int(np.ceil(seg / maxdist)))
            for k in range(1, steps + 1):
                t = k / steps
                out_lat.append(lat[i] + t * (lat[i + 1] - lat[i]))
                out_lon.append(lon[i] + t * (lon[i + 1] - lon[i]))
        return multi_out(it, [
            np.array(out_lat).reshape(-1, 1),
            np.array(out_lon).reshape(-1, 1)])

    CAT = 'هندسهٔ محاسباتی'
    return {
        'triangulation': (b_triangulation,
                          "مثلث‌بندی از اتصال و نقاط: "
                          "TR=triangulation(T,P)؛ T هر سطر "
                          "اندیس‌های 1-مبنای یک سیمپلکس و P "
                          "نقاط است، فیلدها Points و "
                          "ConnectivityList\n"
                          "مثال: TR = triangulation([1 2 3],"
                          "[0 0; 1 0; 0 1])",
                          (-1, 1), CAT),
        'alphaShape': (b_alpha_shape,
                       "شکل آلفا: shp=alphaShape(P,alpha) یا "
                       "alphaShape(x,y,alpha)؛ بی alpha کوچک‌ترین "
                       "آلفای تک‌ناحیه‌ای برگزیده می‌شود، فیلدها "
                       "Points و Alpha و HoleThreshold و "
                       "RegionThreshold\n"
                       "مثال: shp = alphaShape([0 0; 1 0; 0 1; "
                       "1 1], inf)",
                       (-1, 1), CAT),
        'barycentricToCartesian': (
            b_bary_to_cart,
            "مختصات دکارتی از باری‌سنتریک: "
            "C=barycentricToCartesian(TR,ID,B)؛ هر سطر B "
            "مختصات باری‌سنتریک در سیمپلکس ID است\n"
            "مثال: C = barycentricToCartesian("
            "triangulation([1 2 3],[0 0; 2 0; 0 2]),1,"
            "[0.5 0.25 0.25])",
            (3, 1), CAT),
        'cartesianToBarycentric': (
            b_cart_to_bary,
            "مختصات باری‌سنتریک از دکارتی: "
            "B=cartesianToBarycentric(TR,ID,C)؛ هر سطر C "
            "نقطه‌ای در سیمپلکس ID است\n"
            "مثال: B = cartesianToBarycentric("
            "triangulation([1 2 3],[0 0; 2 0; 0 2]),1,"
            "[0.5 0.5])",
            (3, 1), CAT),
        'edgeAttachments': (
            b_edge_attachments,
            "مثلث‌های چسبیده به هر یال: "
            "E=edgeAttachments(TR,edges)؛ سلول ستونی که هر "
            "خانه اندیس سیمپلکس‌های دارای آن یال است\n"
            "مثال: E = edgeAttachments("
            "triangulation([1 2 3; 2 4 3],[0 0; 1 0; 0 1; "
            "1 1]),[2 3])",
            (2, 1), CAT),
        'vertexAttachments': (
            b_vertex_attachments,
            "مثلث‌های چسبیده به هر رأس: "
            "V=vertexAttachments(TR,ID)؛ سلول ستونی که هر "
            "خانه اندیس سیمپلکس‌های دارای آن رأس است\n"
            "مثال: V = vertexAttachments("
            "triangulation([1 2 3; 2 4 3],[0 0; 1 0; 0 1; "
            "1 1]),1)",
            (-1, 1), CAT),
        'edges': (b_edges,
                  "یال‌های یکتای مثلث‌بندی: E=edges(TR)؛ هر "
                  "سطر دو اندیس 1-مبنا و مرتب است\n"
                  "مثال: E = edges(triangulation([1 2 3],"
                  "[0 0; 1 0; 0 1]))",
                  (1, 1), CAT),
        'featureEdges': (
            b_feature_edges,
            "یال‌های تیز سطح سه‌بعدی: "
            "E=featureEdges(TR,angle)؛ یال مرزی و یالی که "
            "زاویهٔ نرمال وجه‌هایش از angle درجه بیشتر است\n"
            "مثال: E = featureEdges(triangulation("
            "[1 2 3; 1 3 4],[0 0 0; 1 0 0; 0 1 0; 0 0 1]),"
            "60)",
            (-1, 1), CAT),
        'faceNormal': (
            b_face_normal,
            "نرمال واحد وجه‌های سطح سه‌بعدی: "
            "N=faceNormal(TR) یا faceNormal(TR,ID)؛ جهت از "
            "ترتیب رأس‌های هر وجه است\n"
            "مثال: N = faceNormal(triangulation([1 2 3],"
            "[0 0 0; 1 0 0; 0 1 0]))",
            (-1, 1), CAT),
        'vertexNormal': (
            b_vertex_normal,
            "نرمال واحد رأس‌های سطح سه‌بعدی: "
            "N=vertexNormal(TR) یا vertexNormal(TR,ID)؛ "
            "میانگین نرمال وجه‌های چسبیده است\n"
            "مثال: N = vertexNormal(triangulation([1 2 3],"
            "[0 0 0; 1 0 0; 0 1 0]))",
            (-1, 1), CAT),
        'isInterior': (
            b_is_interior,
            "درون شکل آلفا یا مثلث‌بندی بودن نقطه‌ها: "
            "tf=isInterior(shp,Q)؛ Q هر سطر یک نقطهٔ پرسش "
            "است\n"
            "مثال: tf = isInterior(alphaShape([0 0; 1 0; "
            "0 1; 1 1],inf),[0.5 0.5])",
            (-1, 1), CAT),
        'boundaryFacets': (
            b_boundary_facets,
            "وجه‌های مرزی شکل آلفا: F=boundaryFacets(shp)؛ "
            "در دوبعدی هر سطر یال مرزی با دو اندیس 1-مبنا "
            "است\n"
            "مثال: F = boundaryFacets(alphaShape("
            "[0 0; 1 0; 0 1; 1 1],inf))",
            (1, 1), CAT),
        'convexHull': (
            b_convex_hull,
            "پوستهٔ محدب شکل آلفا یا مثلث‌بندی: "
            "[k,av]=convexHull(shp)؛ k حلقهٔ بستهٔ اندیس‌ها "
            "و av مساحت پوسته است\n"
            "مثال: [k, av] = convexHull(alphaShape("
            "[0 0; 1 0; 0 1; 1 1],inf))",
            (1, 2), CAT),
        'criticalAlpha': (
            b_critical_alpha,
            "آلفای بحرانی شکل آلفا: "
            "a=criticalAlpha(shp,'one-region') یا "
            "'all-points'؛ کوچک‌ترین آلفای تک‌ناحیه‌ای یا "
            "دربرگیرندهٔ همهٔ نقطه‌ها\n"
            "مثال: a = criticalAlpha(alphaShape("
            "[0 0; 1 0; 0 1; 1 1],inf),'one-region')",
            (-1, 1), CAT),
        'alphaSpectrum': (
            b_alpha_spectrum,
            "طیف آلفا: a=alphaSpectrum(shp)؛ شعاع‌های "
            "دایرهٔ محیطی مثلث‌های دلونی به ترتیب صعودی، "
            "مقادیر آلفایی که شکل در آن‌ها می‌تغیرد\n"
            "مثال: a = alphaSpectrum(alphaShape("
            "[0 0; 1 0; 0 1; 1 1],inf))",
            (1, 1), CAT),
        'nearestNeighbor': (
            b_nearest_neighbor,
            "نزدیک‌ترین نقطهٔ مثلث‌بندی یا شکل آلفا: "
            "[ID,D]=nearestNeighbor(TR,Q)؛ ID اندیس "
            "1-مبنا و D فاصلهٔ هر نقطهٔ پرسش است\n"
            "مثال: [ID, D] = nearestNeighbor("
            "triangulation([1 2 3],[0 0; 1 0; 0 1]),"
            "[0.1 0.1])",
            (-1, 2), CAT),
        'subtract': (
            b_subtract,
            "تفاضل دو polyshape: pg=subtract(pg1,pg2)؛ "
            "بخش pg1 بیرون pg2 با سوراخ و ناحیه‌های جدا\n"
            "مثال: pg = subtract(polyshape([0 2 2 0],"
            "[0 0 2 2]),polyshape([1 3 3 1],[1 1 3 3]))",
            (2, 1), CAT),
        'overlaps': (
            b_overlaps,
            "هم‌پوشانی دو polyshape: tf=overlaps(pg1,pg2)؛ "
            "اشتراک ناتهی یا تماس مرزی درست است\n"
            "مثال: tf = overlaps(polyshape([0 2 2 0],"
            "[0 0 2 2]),polyshape([1 3 3 1],[1 1 3 3]))",
            (2, 1), CAT),
        'polybool': (
            b_polybool,
            "عمل بولی دو چندضلعی: "
            "[x,y]=polybool(op,x1,y1,x2,y2)؛ op یکی از "
            "intersection و union و subtraction و xor و "
            "خروجی با NaN جداشده است\n"
            "مثال: [x, y] = polybool('intersection',"
            "[0 2 2 0],[0 0 2 2],[1 3 3 1],[1 1 3 3])",
            (5, 2), CAT),
        'polybuffer': (
            b_polybuffer,
            "حاشیهٔ چندضلعی: pg=polybuffer(pg,d) یا "
            "[xb,yb]=polybuffer(x,y,d)؛ d مثبت گسترش و "
            "منفی انقباض با کمان‌های گوشه است\n"
            "مثال: pg = polybuffer(polyshape([0 1 1 0],"
            "[0 0 1 1]),0.5)",
            (-1, 2), CAT),
        'poly2ccw': (
            b_poly2ccw,
            "جهت پادساعتگرد چندضلعی: [x,y]=poly2ccw(x,y)؛ "
            "هر مرز جداشده با NaN پادساعتگرد می‌شود\n"
            "مثال: [x, y] = poly2ccw([0 0 1 1],[0 1 1 0])",
            (2, 2), CAT),
        'poly2cw': (
            b_poly2cw,
            "جهت ساعتگرد چندضلعی: [x,y]=poly2cw(x,y)؛ هر "
            "مرز جداشده با NaN ساعتگرد می‌شود\n"
            "مثال: [x, y] = poly2cw([0 1 1 0],[0 0 1 1])",
            (2, 2), CAT),
        'ispolycw': (
            b_ispolycw,
            "ساعتگرد بودن چندضلعی: tf=ispolycw(x,y)؛ برای "
            "هر مرز جداشده با NaN یک مقدار منطقی است\n"
            "مثال: tf = ispolycw([0 0 1 1],[0 1 1 0])",
            (2, 1), CAT),
        'reducem': (
            b_reducem,
            "کاهش نقطه‌های خط با داگلاس–پوکر: "
            "[lat,lon]=reducem(lat,lon,tol)؛ نقطهٔ حذف‌شده "
            "از tol دورتر از خط نگه‌داشته نیست\n"
            "مثال: [la, lo] = reducem([0; 0.01; 1],"
            "[0; 0.5; 1],0.05)",
            (-1, 2), CAT),
        'interpm': (
            b_interpm,
            "درون‌یابی خط تا بیشینهٔ طول قطعه: "
            "[lat,lon]=interpm(lat,lon,maxdist)؛ هر قطعه "
            "از maxdist بلندتر نیست\n"
            "مثال: [la, lo] = interpm([0; 3],[0; 4],1)",
            (-1, 2), CAT),
    }
