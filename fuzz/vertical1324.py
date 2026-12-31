#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1324 vertical probe (Lane 2): computational geometry depth.

Family choice: curve fitting (330/330), statistics (256/256), control
(448/448), signal and optimization are vertical-done; geometry still
carries 200 pinned cases from fuzz1314 (classes D01/D02/D03/D05/D06,
40 each; D04 numholes was closed by the coordinator, 240 -> 200).
This probe goes vertical on exactly those classes plus a baseline
section, so closing them is witness-grade, not name-counting:

  G01 polybuffer(P,'points',d)     (fuzz1314 D01)
  G02 polybuffer(P,'lines',d)      (fuzz1314 D01)
  G03 polybuffer JointType/MiterLimit, polyshape and lines (D02)
  G04 edgeAttachments(TR,startID,endID)  (D03)
  G05 custom 'Distance' function handle in knnsearch /
      rangesearch / createns       (D05)
  G06 voronoin(X,options) Qhull options cell  (D06)
  G07 baseline depth (polyarea/inpolygon/convhull/delaunay/
      tsearchn/pdist/polyshape booleans/alphaShape/knnsearch/
      voronoin) as a no-regression floor.

Oracle: documented MATLAB semantics (MathWorks polybuffer page:
'points' = union of circles radius d; 'lines' = circle of radius d
moved along the segments, JointType round/square/miter applies at
segment joints, not open endpoints; MiterLimit >= 2, default miter
ratio limit 3; edgeAttachments(TR,startID,endID) documented beside
the edge-ID form; knnsearch/rangesearch/createns 'Distance' accepts
a handle distfun(XI,XJ) with XI 1-by-n, XJ m-by-n returning m-by-1;
voronoin(X,options) takes a Qhull options cell like delaunayn /
convhulln) plus independent numeric oracles: analytic disk/capsule/
lens areas, offset-line intersections for miter polygons, a
distance-to-polyline grid integration for bent-line buffers, scipy
Delaunay/Voronoi/ConvexHull, brute-force neighbours, shoelace.
Octave is absent on this boot (checked `which octave`), so no
Octave differential is claimed.  Arc discretisation is
implementation-defined, so round-join areas are compared against
the analytic value with a discretisation tolerance, never exactly.
"""
import math

import numpy as np
from scipy import spatial

import mr

rng = np.random.default_rng(13241324)
CASES = 0
MISMATCHES = []
GREEN = {}
TOTAL = {}


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def check(sec, label, src, want, tol=1e-6):
    global CASES
    CASES += 1
    TOTAL[sec] = TOTAL.get(sec, 0) + 1
    want = np.asarray(want, dtype=float).ravel()
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((sec, label, src,
                           f"ERROR {type(e).__name__}: {e}"[:150],
                           np.array2string(want, precision=6)[:150]))
        return
    flat = got.ravel()
    if flat.shape == want.shape and np.allclose(
            flat, want, rtol=tol, atol=tol, equal_nan=True):
        GREEN[sec] = GREEN.get(sec, 0) + 1
    else:
        MISMATCHES.append((sec, label, src,
                           np.array2string(flat, precision=6)[:150],
                           np.array2string(want, precision=6)[:150]))


def check_pred(sec, label, src, pred):
    global CASES
    CASES += 1
    TOTAL[sec] = TOTAL.get(sec, 0) + 1
    try:
        got = run(src).ravel()
        ok = bool(pred(got))
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((sec, label, src,
                           f"ERROR {type(e).__name__}: {e}"[:150],
                           "pred"))
        return
    if ok:
        GREEN[sec] = GREEN.get(sec, 0) + 1
    else:
        MISMATCHES.append((sec, label, src,
                           np.array2string(got, precision=6)[:150],
                           "pred"))


def check_err(sec, label, src):
    global CASES
    CASES += 1
    TOTAL[sec] = TOTAL.get(sec, 0) + 1
    try:
        got = run(src)
    except Exception:  # noqa: BLE001
        GREEN[sec] = GREEN.get(sec, 0) + 1
        return
    MISMATCHES.append((sec, label, src,
                       np.array2string(got.ravel(),
                                       precision=6)[:150], "ERROR"))


def mat(a):
    a = np.atleast_2d(np.asarray(a, dtype=float))
    return "[" + ";".join(
        " ".join("NaN" if np.isnan(v) else repr(float(v))
                 for v in row) for row in a) + "]"


def row(a):
    return mat(np.asarray(a, float).reshape(1, -1))


# ---- G01 polybuffer points: union of circles (documented) ----
for k in range(10):
    c = rng.uniform(-3, 3, 2)
    r = rng.uniform(0.2, 2.0)
    check("G01", f"disk{k}",
          f"pg=polybuffer({mat(c)},'points',{r!r});"
          " y=[area(pg) perimeter(pg) centroid(pg) numregions(pg)];",
          [np.pi * r * r, 2 * np.pi * r, c[0], c[1], 1], tol=2e-3)
for k in range(8):  # disjoint disks: areas add, regions count
    P = np.array([[0.0, 0.0], [5.0, 0.0], [0.0, 5.0]]) \
        + rng.uniform(-0.5, 0.5, (3, 2))
    r = rng.uniform(0.3, 1.0)
    check("G01", f"disjoint{k}",
          f"pg=polybuffer({mat(P)},'points',{r!r});"
          " y=[area(pg) numregions(pg)];",
          [3 * np.pi * r * r, 3], tol=2e-3)
for k in range(10):  # overlapping pair: analytic lens union
    r = rng.uniform(0.8, 1.5)
    d = rng.uniform(0.3, 1.8) * r
    lens = 2 * r * r * np.arccos(d / (2 * r)) \
        - 0.5 * d * np.sqrt(4 * r * r - d * d)
    P = np.array([[0.0, 0.0], [d, 0.0]])
    check("G01", f"lens{k}",
          f"pg=polybuffer({mat(P)},'points',{r!r});"
          " y=[area(pg) numregions(pg)];",
          [2 * np.pi * r * r - lens, 1], tol=3e-3)
for k in range(4):  # duplicate point adds nothing
    r = 1.0 + 0.3 * k
    P = np.array([[0.0, 0.0], [0.0, 0.0]])
    check("G01", f"contained{k}",
          f"pg=polybuffer({mat(P)},'points',{r!r}); y=area(pg);",
          [np.pi * r * r], tol=2e-3)
check("G01", "zero-d", "pg=polybuffer([0 0;1 1],'points',0);"
      " y=[area(pg) numregions(pg)];", [0, 0], tol=0)
check_err("G01", "bad-kind", "pg=polybuffer([0 0],'blobs',1); y=area(pg);")
check_err("G01", "joint-on-points",
          "pg=polybuffer([0 0],'points',1,'JointType','miter');"
          " y=area(pg);")

# ---- G02 polybuffer lines: capsule along segments ----
for k in range(12):
    a = rng.uniform(-2, 2, 2)
    b = a + rng.uniform(-3, 3, 2)
    if np.linalg.norm(b - a) < 0.5:
        b = a + np.array([1.5, 0.5])
    L = float(np.linalg.norm(b - a))
    r = rng.uniform(0.1, 0.8)
    check("G02", f"capsule{k}",
          f"pg=polybuffer({mat([a, b])},'lines',{r!r});"
          " y=[area(pg) perimeter(pg) numregions(pg)];",
          [2 * r * L + np.pi * r * r, 2 * L + 2 * np.pi * r, 1],
          tol=3e-3)
for k in range(6):  # collinear chain = one capsule
    a = rng.uniform(-2, 2, 2)
    u = rng.normal(size=2)
    u /= np.linalg.norm(u)
    ts = np.sort(rng.uniform(0, 4, 4))
    P = a + np.outer(ts, u)
    L = ts[-1] - ts[0]
    r = rng.uniform(0.1, 0.6)
    check("G02", f"collinear{k}",
          f"pg=polybuffer({mat(P)},'lines',{r!r}); y=area(pg);",
          [2 * r * L + np.pi * r * r], tol=3e-3)
for k in range(6):  # NaN-separated disjoint segments
    r = rng.uniform(0.1, 0.5)
    P = np.array([[0.0, 0.0], [2.0, 0.0], [np.nan, np.nan],
                  [0.0, 5.0], [0.0, 8.0]])
    check("G02", f"nansep{k}",
          f"pg=polybuffer({mat(P)},'lines',{r!r});"
          " y=[area(pg) numregions(pg)];",
          [2 * r * 5 + 2 * np.pi * r * r, 2], tol=3e-3)


def grid_line_area(P, r, jt="round", lim=3.0, h=0.004):
    """Independent oracle: grid integration of {dist to polyline
    <= r} plus, for miter/square, the join polygon at each bend
    (offset endpoints + join point; miter truncated at lim*r)."""
    P = np.asarray(P, float)
    lo = P.min(axis=0) - r - 0.1
    hi = P.max(axis=0) + r + 0.1
    xs = np.arange(lo[0], hi[0], h)
    ys = np.arange(lo[1], hi[1], h)
    gx, gy = np.meshgrid(xs, ys)
    Q = np.column_stack([gx.ravel(), gy.ravel()])
    inside = np.zeros(len(Q), bool)
    for a, b in zip(P[:-1], P[1:]):
        ab = b - a
        t = np.clip((Q - a) @ ab / (ab @ ab), 0, 1)
        inside |= np.linalg.norm(Q - (a + np.outer(t, ab)),
                                 axis=1) <= r
    if jt in ("miter", "square"):
        for i in range(1, len(P) - 1):
            v = P[i]
            d1 = (v - P[i - 1]) / np.linalg.norm(v - P[i - 1])
            d2 = (P[i + 1] - v) / np.linalg.norm(P[i + 1] - v)
            # outer side is opposite the turn
            s = np.sign(d1[0] * d2[1] - d1[1] * d2[0]) or 1.0
            n1 = s * np.array([d1[1], -d1[0]])
            n2 = s * np.array([d2[1], -d2[0]])
            if jt == "miter":
                jp = v + r * (n1 + n2) / (1 + n1 @ n2)
                if np.linalg.norm(jp - v) > lim * r:
                    jp = v + (jp - v) * lim * r \
                        / np.linalg.norm(jp - v)
            else:
                jp = v + r * n1 + r * d1  # square: extended ends
            tri = np.array([v + r * n1, jp, v + r * n2]) \
                if jt == "miter" else np.array(
                    [v + r * n1, v + r * n1 + r * d1,
                     v + r * n2 - r * d2, v + r * n2])
            # even-odd point-in-polygon for the join polygon
            pin = np.zeros(len(Q), bool)
            for i in range(len(tri)):
                a, b = tri[i], tri[(i + 1) % len(tri)]
                cond = (a[1] > Q[:, 1]) != (b[1] > Q[:, 1])
                xin = a[0] + (Q[:, 1] - a[1]) * (b[0] - a[0]) \
                    / (b[1] - a[1] if b[1] != a[1] else 1.0)
                pin ^= cond & (xin > Q[:, 0])
            inside |= pin
    return float(inside.sum()) * h * h


for k in range(8):  # bent line, round joints (grid oracle)
    ang = rng.uniform(0.5, 2.4)
    P = np.array([[0.0, 0.0], [2.0, 0.0],
                  [2.0 + 1.6 * np.cos(ang), 1.6 * np.sin(ang)]])
    r = rng.uniform(0.15, 0.4)
    check("G02", f"bend{k}",
          f"pg=polybuffer({mat(P)},'lines',{r!r}); y=area(pg);",
          [grid_line_area(P, r)], tol=8e-3)
check("G02", "single-point-line",
      "pg=polybuffer([1 2],'lines',0.5); y=area(pg);",
      [np.pi * 0.25], tol=2e-3)

# ---- G03 JointType / MiterLimit ----
for k in range(8):  # rectangle: miter and square give full offset
    w, hgt = rng.uniform(0.5, 3, 2)
    d = rng.uniform(0.05, 0.6)
    rect = f"polyshape({row([0, w, w, 0])},{row([0, 0, hgt, hgt])})"
    full = (w + 2 * d) * (hgt + 2 * d)
    check("G03", f"rect-miter{k}",
          f"pg=polybuffer({rect},{d!r},'JointType','miter');"
          " y=[area(pg) perimeter(pg)];",
          [full, 2 * (w + hgt + 4 * d)], tol=1e-9)
    check("G03", f"rect-square{k}",
          f"pg=polybuffer({rect},{d!r},'JointType','square');"
          " y=area(pg);", [full], tol=1e-9)
    check("G03", f"rect-round{k}",
          f"pg=polybuffer({rect},{d!r},'JointType','round');"
          " y=area(pg);",
          [full - (4 - np.pi) * d * d], tol=3e-3)
for k in range(6):  # triangle miter: offset-line intersections
    T = np.array([[0.0, 0.0], [3.0, 0.0], [0.4, 2.0]]) \
        + rng.uniform(-0.2, 0.2, (3, 2))
    if np.linalg.det(np.column_stack([T[1] - T[0],
                                      T[2] - T[0]])) < 0:
        T = T[::-1]
    d = rng.uniform(0.05, 0.3)
    off = []
    for i in range(3):
        prev, cur, nxt = T[i - 1], T[i], T[(i + 1) % 3]
        d1 = (cur - prev) / np.linalg.norm(cur - prev)
        d2 = (nxt - cur) / np.linalg.norm(nxt - cur)
        n1 = np.array([d1[1], -d1[0]])
        n2 = np.array([d2[1], -d2[0]])
        off.append(cur + d * (n1 + n2) / (1 + n1 @ n2))
    off = np.array(off)
    want = 0.5 * abs(np.sum(off[:, 0] * np.roll(off[:, 1], -1)
                            - np.roll(off[:, 0], -1) * off[:, 1]))
    check("G03", f"tri-miter{k}",
          f"pg=polybuffer(polyshape({row(T[:, 0])},"
          f"{row(T[:, 1])}),{d!r},'JointType','miter',"
          "'MiterLimit',1000); y=area(pg);",
          [want], tol=1e-8)
for k in range(4):  # negative d with miter shrinks rectangle exactly
    w, hgt = 2.0 + k, 1.5 + 0.5 * k
    d = -0.2
    rect = f"polyshape({row([0, w, w, 0])},{row([0, 0, hgt, hgt])})"
    check("G03", f"shrink{k}",
          f"pg=polybuffer({rect},{d!r},'JointType','miter');"
          " y=area(pg);", [(w + 2 * d) * (hgt + 2 * d)], tol=1e-9)
# acute triangle: default miter limit 3 truncates the sharp corner;
# explicit MiterLimit=2 truncates harder; areas strictly ordered
acute = "polyshape([0 4 0.15],[0 0 0.5])"
check_pred("G03", "miterlimit-order",
           f"a1=area(polybuffer({acute},0.2,'JointType','round'));"
           f" a2=area(polybuffer({acute},0.2,'JointType','miter',"
           "'MiterLimit',2));"
           f" a3=area(polybuffer({acute},0.2,'JointType','miter'));"
           f" a4=area(polybuffer({acute},0.2,'JointType','square'));"
           " y=[a1 a2 a3 a4];",
           lambda y: y[0] < y[3] and y[0] < y[1] < y[2])
check_pred("G03", "miterlimit-maxdist",
           f"pg=polybuffer({acute},0.2,'JointType','miter',"
           "'MiterLimit',2); V=pg.Vertices; O=[0 0;4 0;0.15 0.5];"
           " y=0; for i=1:size(V,1),"
           " y=max(y,min(sqrt(sum((O-V(i,:)).^2,2)))); end;",
           lambda y: y[0] <= 2 * 0.2 + 1e-9)
for k in range(6):  # bent lines with miter/square joints (grid)
    ang = rng.uniform(0.6, 2.2)
    P = np.array([[0.0, 0.0], [2.0, 0.0],
                  [2.0 + 1.6 * np.cos(ang), 1.6 * np.sin(ang)]])
    r = rng.uniform(0.15, 0.35)
    jt = "miter" if k % 2 == 0 else "square"
    check("G03", f"line-{jt}{k}",
          f"pg=polybuffer({mat(P)},'lines',{r!r},"
          f"'JointType','{jt}'); y=area(pg);",
          [grid_line_area(P, r, jt)], tol=8e-3)
check_err("G03", "bad-joint",
          "pg=polybuffer(polyshape([0 1 1 0],[0 0 1 1]),0.2,"
          "'JointType','bevel'); y=area(pg);")
check_err("G03", "miterlimit-lt2",
          "pg=polybuffer(polyshape([0 1 1 0],[0 0 1 1]),0.2,"
          "'JointType','miter','MiterLimit',1.5); y=area(pg);")

# ---- G04 edgeAttachments(TR,startID,endID) ----
ENC = (" y=[]; for i=1:numel(e), y=[y numel(e{i}) sort(e{i})]; end;")
for k in range(10):
    P = rng.uniform(0, 5, (14, 2))
    tri = spatial.Delaunay(P)
    S = tri.simplices + 1
    edges = sorted({tuple(sorted((int(s[i]), int(s[j]))))
                    for s in S for i in range(3)
                    for j in range(i + 1, 3)})
    pick = [edges[i] for i in rng.choice(len(edges), 5,
                                         replace=False)]
    # include one non-edge and reversed orientation
    nonedge = next((a, b) for a in range(1, 15)
                   for b in range(a + 1, 15)
                   if (a, b) not in edges)
    queries = pick + [nonedge, pick[0][::-1]]
    want = []
    for a, b in queries:
        hits = sorted(j + 1 for j, s in enumerate(S)
                      if a in s and b in s)
        want += [len(hits)] + hits
    starts = row([q[0] for q in queries])
    ends = row([q[1] for q in queries])
    check("G04", f"vec{k}",
          f"dt=delaunayTriangulation({mat(P)});"
          f" e=edgeAttachments(dt,{starts},{ends});" + ENC,
          want, tol=0)
    # equivalence with the edge-matrix form
    check("G04", f"equiv{k}",
          f"dt=delaunayTriangulation({mat(P)});"
          f" e1=edgeAttachments(dt,{starts},{ends});"
          f" e2=edgeAttachments(dt,{mat(queries)});"
          " y=double(isequal(e1,e2));", [1], tol=0)
for k in range(6):  # scalar start/end, column vectors
    P = rng.uniform(0, 5, (10, 2))
    S = spatial.Delaunay(P).simplices + 1
    a, b = int(S[0][0]), int(S[0][1])
    hits = sorted(j + 1 for j, s in enumerate(S) if a in s and b in s)
    check("G04", f"scalar{k}",
          f"dt=delaunayTriangulation({mat(P)});"
          f" e=edgeAttachments(dt,{a},{b});" + ENC,
          [len(hits)] + hits, tol=0)
    check("G04", f"col{k}",
          f"dt=delaunayTriangulation({mat(P)});"
          f" e=edgeAttachments(dt,[{a};{b}],[{b};{a}]);" + ENC,
          [len(hits)] + hits + [len(hits)] + hits, tol=0)
for k in range(4):  # 3-D triangulation edges
    P = rng.uniform(0, 5, (16, 3))
    S = spatial.Delaunay(P).simplices + 1
    a, b = int(S[0][0]), int(S[0][2])
    hits = sorted(j + 1 for j, s in enumerate(S) if a in s and b in s)
    check("G04", f"tet{k}",
          f"dt=delaunayTriangulation({mat(P)});"
          f" e=edgeAttachments(dt,{a},{b});" + ENC,
          [len(hits)] + hits, tol=0)
check_err("G04", "len-mismatch",
          "dt=delaunayTriangulation([0 0;1 0;0 1;1 1]);"
          " e=edgeAttachments(dt,[1 2],[2 3 4]); y=numel(e);")
check_err("G04", "id-out-of-range",
          "dt=delaunayTriangulation([0 0;1 0;0 1;1 1]);"
          " e=edgeAttachments(dt,1,99); y=numel(e);")

# ---- G05 custom Distance handle ----
# documented: distfun(XI,XJ), XI 1-by-n, XJ m-by-n, returns m-by-1
HANDLES = [
    ("city", "@(XI,XJ) sum(abs(XJ-XI),2)",
     lambda q, X: np.abs(X - q).sum(axis=1)),
    ("weighted", "@(XI,XJ) sqrt(sum(((XJ-XI).*[1 3]).^2,2))",
     lambda q, X: np.sqrt((((X - q) * [1, 3]) ** 2).sum(axis=1))),
    ("maxabs", "@(XI,XJ) max(abs(XJ-XI),[],2)",
     lambda q, X: np.abs(X - q).max(axis=1)),
    ("shifted", "@(XI,XJ) sqrt(sum((XJ-XI).^2,2))+abs(XJ(:,1))",
     lambda q, X: np.linalg.norm(X - q, axis=1) + np.abs(X[:, 0])),
]
for k in range(8):
    name, handle, fn = HANDLES[k % len(HANDLES)]
    X = rng.uniform(-3, 3, (20, 2))
    Y = rng.uniform(-3, 3, (4, 2))
    D = np.array([fn(q, X) for q in Y])
    order = np.argsort(D, axis=1, kind="stable")
    for kk in (1, 3):
        idx = order[:, :kk] + 1
        dist = np.take_along_axis(D, order[:, :kk], axis=1)
        check("G05", f"knn-{name}-{kk}-{k}",
              f"[idx,dd]=knnsearch({mat(X)},{mat(Y)},'K',{kk},"
              f"'Distance',{handle}); y=[idx(:); dd(:)];",
              np.concatenate([idx.ravel(order="F"),
                              dist.ravel(order="F")]), tol=1e-9)
    r = float(np.median(D))
    want = []
    for i in range(len(Y)):
        hits = np.where(D[i] <= r)[0]
        hits = hits[np.argsort(D[i, hits], kind="stable")]
        want += [len(hits)] + list(hits + 1) + list(D[i, hits])
    check("G05", f"range-{name}-{k}",
          f"[idx,dd]=rangesearch({mat(X)},{mat(Y)},{r!r},"
          f"'Distance',{handle}); y=[];"
          " for i=1:numel(idx),"
          " y=[y numel(idx{i}) idx{i} dd{i}]; end;",
          want, tol=1e-9)
    # createns stores the handle; search on the object uses it
    idx1 = order[:, :2] + 1
    dist1 = np.take_along_axis(D, order[:, :2], axis=1)
    check("G05", f"createns-{name}-{k}",
          f"ns=createns({mat(X)},'Distance',{handle});"
          f" [idx,dd]=knnsearch(ns,{mat(Y)},'K',2);"
          " y=[idx(:); dd(:)];",
          np.concatenate([idx1.ravel(order="F"),
                          dist1.ravel(order="F")]), tol=1e-9)
    check("G05", f"createns-range-{name}-{k}",
          f"ns=createns({mat(X)},'Distance',{handle});"
          f" [idx,dd]=rangesearch(ns,{mat(Y)},{r!r}); y=[];"
          " for i=1:numel(idx),"
          " y=[y numel(idx{i}) idx{i} dd{i}]; end;",
          want, tol=1e-9)
check_err("G05", "handle-wrong-shape",
          "idx=knnsearch([0 0;1 0;0 1],[0 0],'Distance',"
          "@(XI,XJ) [1;2]); y=idx;")
# pair-form scalar handle (the spelling fuzz1314 D05 pinned)
check("G05", "pair-form-handle",
      "[idx,dd]=knnsearch([0 0;1 0;0 1],[0.1 0.2],'Distance',"
      "@(x,y) abs(x(1)-y(1))+3*abs(x(2)-y(2))); y=[idx dd];",
      [1, 0.1 + 0.6], tol=1e-12)
check_err("G05", "distance-not-text-or-handle",
          "idx=knnsearch([0 0;1 0;0 1],[0 0],'Distance',42); y=idx;")

# ---- G06 voronoin options cell ----
for k in range(8):
    X = rng.uniform(0, 5, (12, 2))
    for opts in ("{'Qbb','Qc','Qz'}", "{'Qbb'}", "{}"):
        qopts = " ".join(o.strip("'{}") for o in opts.split(",")
                         if o.strip("'{}"))
        vor = spatial.Voronoi(X, qhull_options=qopts or None)
        # sortrows order for the oracle: lexicographic
        finite = vor.vertices[np.lexsort((vor.vertices[:, 1],
                                          vor.vertices[:, 0]))]
        cell_lens = [len(vor.regions[vor.point_region[i]])
                     for i in range(len(X))]
        check("G06", f"opts{k}-{opts}",
              f"[V,C]=voronoin({mat(X)},{opts});"
              " Vf=sortrows(V(isfinite(V(:,1)),:));"
              " y=[size(V,1); Vf(:);"
              " cellfun(@numel,C)];",
              np.concatenate([[len(vor.vertices) + 1],
                              finite.ravel(order="F"), cell_lens]),
              tol=1e-6)
for k in range(4):  # 3-D with options
    X = rng.uniform(0, 5, (14, 3))
    vor = spatial.Voronoi(X, qhull_options="Qbb Qc Qz")
    check("G06", f"3d{k}",
          f"[V,C]=voronoin({mat(X)},{{'Qbb','Qc','Qz'}});"
          " y=[size(V,1) size(V,2) numel(C)];",
          [len(vor.vertices) + 1, 3, len(X)], tol=0)
check_err("G06", "bad-option",
          "[V,C]=voronoin([0 0;1 0;0 1;1 1;0.5 0.5],{'ZZZ'});"
          " y=size(V,1);")
check_err("G06", "option-not-text",
          "[V,C]=voronoin([0 0;1 0;0 1;1 1;0.5 0.5],{42});"
          " y=size(V,1);")

# ---- G07 baseline depth (no-regression floor) ----
for k in range(10):
    P = rng.uniform(0, 4, (16, 2))
    hull = spatial.ConvexHull(P)
    check("G07", f"convhull{k}",
          f"[kk,av]=convhull({mat(P)}); y=[av numel(kk)];",
          [hull.volume, len(hull.vertices) + 1], tol=1e-9)
    tri = spatial.Delaunay(P)
    q = rng.uniform(0, 4, (5, 2))
    simp = tri.find_simplex(q).astype(float) + 1
    simp[simp == 0] = np.nan  # MATLAB: NaN outside the hull
    check("G07", f"tsearchn{k}",
          f"tri=delaunay({mat(P)});"
          f" y=tsearchn({mat(P)},tri,{mat(q)});",
          simp, tol=0)
for k in range(10):
    x = rng.uniform(0, 3, 8)
    yv = rng.uniform(0, 3, 8)
    a = 0.5 * abs(np.sum(x * np.roll(yv, -1)
                         - np.roll(x, -1) * yv))
    check("G07", f"polyarea{k}",
          f"y=polyarea({row(x)},{row(yv)});", [a], tol=1e-10)
    rect = np.array([[0.0, 0.0], [2.0, 0.0], [2.0, 1.0],
                     [0.0, 1.0]])
    q = rng.uniform(-1, 3, (6, 2))
    inside = ((q[:, 0] >= 0) & (q[:, 0] <= 2)
              & (q[:, 1] >= 0) & (q[:, 1] <= 1)).astype(float)
    check("G07", f"inpolygon{k}",
          f"y=inpolygon({row(q[:, 0])},{row(q[:, 1])},"
          f"{row(rect[:, 0])},{row(rect[:, 1])});",
          inside, tol=0)
for k in range(8):
    X = rng.uniform(-2, 2, (9, 3))
    for metric, scipy_name in (("euclidean", "euclidean"),
                               ("cityblock", "cityblock"),
                               ("chebychev", "chebyshev")):
        want = spatial.distance.pdist(X, scipy_name)
        check("G07", f"pdist-{metric}{k}",
              f"y=pdist({mat(X)},'{metric}');", want, tol=1e-10)
for k in range(8):  # rectangle booleans, analytic overlap
    w1, h1 = rng.uniform(1, 3, 2)
    dx, dy = rng.uniform(0, 1.5, 2)
    w2, h2 = rng.uniform(1, 3, 2)
    ox = max(0.0, min(w1, dx + w2) - dx)
    oy = max(0.0, min(h1, dy + h2) - dy)
    inter = ox * oy
    a = f"polyshape({row([0, w1, w1, 0])},{row([0, 0, h1, h1])})"
    b = (f"polyshape({row([dx, dx + w2, dx + w2, dx])},"
         f"{row([dy, dy, dy + h2, dy + h2])})")
    check("G07", f"bool{k}",
          f"y=[area(intersect({a},{b})) area(union({a},{b}))"
          f" area(subtract({a},{b}))];",
          [inter, w1 * h1 + w2 * h2 - inter, w1 * h1 - inter],
          tol=1e-9)
for k in range(6):  # alphaShape infinite alpha = convex hull area
    P = rng.uniform(0, 4, (18, 2))
    hull = spatial.ConvexHull(P)
    check("G07", f"alpha-inf{k}",
          f"shp=alphaShape({mat(P)},Inf); y=area(shp);",
          [hull.volume], tol=1e-9)
    X = rng.uniform(-3, 3, (15, 2))
    Y = rng.uniform(-3, 3, (3, 2))
    D = spatial.distance.cdist(Y, X, "cityblock")
    order = np.argsort(D, axis=1, kind="stable")[:, :2]
    check("G07", f"knn-city{k}",
          f"[idx,dd]=knnsearch({mat(X)},{mat(Y)},'K',2,"
          "'Distance','cityblock'); y=[idx(:); dd(:)];",
          np.concatenate([(order + 1).ravel(order="F"),
                          np.take_along_axis(D, order, 1)
                          .ravel(order="F")]), tol=1e-10)
    vor = spatial.Voronoi(X)
    check("G07", f"voronoin{k}",
          f"[V,C]=voronoin({mat(X)});"
          " y=[size(V,1) numel(C) V(1,1)];",
          [len(vor.vertices) + 1, len(X), np.inf], tol=0)

if __name__ == "__main__":
    print(f"cases={CASES} green={sum(GREEN.values())} "
          f"mismatches={len(MISMATCHES)}")
    for sec in sorted(TOTAL):
        print(f"  {sec}: {GREEN.get(sec, 0)}/{TOTAL[sec]}")
    for m in MISMATCHES[:25]:
        print("MISMATCH", m)
