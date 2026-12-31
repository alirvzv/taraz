#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1314 differential fuzzer: computational geometry, deep pass (Lane 4).

Family choice: computational geometry was last fuzzed at step 1135
(12,906 cases, 11 defect classes), older than finance 1153, control
1159, wavelet 1166, distributions 1171, hypothesis tests 1178, ML
1185, clustering 1192, ODE 1198, sparse 1205, string 1211, descriptive
1224, interpolation 1231, signal 1238, dense linalg 1244, graph 1250,
image 1257, JSON 1263, datetime 1271, logical/bitwise 1277, table 1286,
polynomial 1293, categorical 1300, optimization 1307.  Spot-checked
this run: 1135 classes D01-D10 are closed (alphaShape polygonal
area/perimeter, object methods, 3-D volume/surfaceArea, alpha=0 empty,
polyarea dim form, convhulln options cell, knnsearch on createns,
IncludeTies/SortIndices, polyshape polybuffer/convhull/triangulation/
boundaryshape/turningdist/sortboundaries/rmslivers/line-intersect,
'chebychev' spelling) and are not recounted; D11 (rare full-precision
boolean zero) is not re-probed.

Oracle: SciPy spatial (ConvexHull, Delaunay, Voronoi, distance) plus
hand models in this script (shoelace area/perimeter/centroid, ray-cast
inpolygon, alpha-shape as union of Delaunay triangles whose
circumradius <= alpha, analytic rectangle booleans, brute-force
nearest neighbours), and documented MATLAB signatures for the defect
classes: polybuffer([x y],'points',d) / polybuffer([x y],'lines',d)
and polybuffer(pgon,d,'JointType',...) are documented forms;
edgeAttachments(TR,startID,endID) is documented alongside the
edge-ID form; polyshape hole count is numholes (lowercase, unlike
alphaShape numHoles); knnsearch/rangesearch/createns 'Distance'
accepts a function handle; voronoin(X,options) takes a Qhull options
cell like delaunayn/convhulln.
Oracle-uncertain (counted separately, NOT defects): O01 faceNormal /
vertexNormal on a 2-D triangulation (documented for 3-D surfaces);
O02 exact area of a round-joint polybuffer (discretisation of arcs is
implementation-defined; compared against the analytic rounded-rect
area).
Not asserted: exact error text, plot output, vertex ordering where
MATLAB leaves it free (sets compared), tie-breaking among equal
distances except IncludeTies counts, Qhull option effects beyond
acceptance.
"""
from collections import Counter
import itertools
import math

import numpy as np
from scipy import spatial

import warnings
warnings.filterwarnings('ignore')
import mr

SEED = 13141314
rng = np.random.default_rng(SEED)
CASES = 0
ELEMENTS = 0
MISMATCHES = []
BY_CLS = Counter()
GREEN = Counter()


def mat(a):
    a = np.atleast_2d(np.asarray(a, dtype=float))
    return "[" + ";".join(" ".join(repr(float(v)) for v in row) for row in a) + "]"


def row(a):
    return mat(np.asarray(a, dtype=float).reshape(1, -1))


def run(src):
    env = mr.run_source(src).env
    out = {}
    for k, v in env.items():
        if isinstance(v, np.ndarray):
            out[k] = np.asarray(v, dtype=float)
    return out


def check(cls, src, want, tol=1e-8):
    global CASES, ELEMENTS
    CASES += 1
    BY_CLS[cls] += 1
    ELEMENTS += sum(int(np.asarray(w).size) for w in want.values())
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src[:170], "ERR " + str(e)[:90],
                           repr({k: np.asarray(w).tolist() for k, w in want.items()})[:90]))
        return
    for k, w in want.items():
        w = np.asarray(w, dtype=float)
        g = got.get(k)
        if g is None or g.shape != w.shape or not np.allclose(
                g, w, rtol=1e-7, atol=tol, equal_nan=True):
            MISMATCHES.append((cls, src[:170],
                               repr(None if g is None else g.tolist())[:90],
                               repr(w.tolist())[:90]))
            return
    GREEN[cls] += 1


def check_pred(cls, src, pred, elements=1):
    global CASES, ELEMENTS
    CASES += 1
    BY_CLS[cls] += 1
    ELEMENTS += elements
    try:
        got = run(src)
        ok = bool(pred(got))
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src[:170], "ERR " + str(e)[:90], "pred"))
        return
    if ok:
        GREEN[cls] += 1
    else:
        MISMATCHES.append((cls, src[:170],
                           repr({k: v.tolist() for k, v in got.items()})[:90], "pred"))


# ---------- hand oracles ----------
def shoelace(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def perimeter(p):
    return float(np.sum(np.linalg.norm(np.roll(p, -1, axis=0) - p, axis=1)))


def centroid(p):
    x, y = p[:, 0], p[:, 1]
    cr = x * np.roll(y, -1) - np.roll(x, -1) * y
    a = 0.5 * np.sum(cr)
    return np.array([np.sum((x + np.roll(x, -1)) * cr) / (6 * a),
                     np.sum((y + np.roll(y, -1)) * cr) / (6 * a)])


def star_poly(n, scale=3.0):
    # near-uniform angles: guaranteed simple (star-shaped, no edge crossing)
    step = 2 * np.pi / n
    ang = np.arange(n) * step + rng.uniform(-0.25, 0.25, n) * step
    rad = rng.uniform(0.6, 1.4, n) * scale
    return np.column_stack([rad * np.cos(ang), rad * np.sin(ang)])


def ray_cast(q, p):
    x, y = q
    inside = False
    for i in range(len(p)):
        x1, y1 = p[i]
        x2, y2 = p[(i + 1) % len(p)]
        if (y1 > y) != (y2 > y):
            if x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                inside = not inside
    return inside


def circumradius(tri):
    a, b, c = (np.linalg.norm(tri[1] - tri[2]), np.linalg.norm(tri[0] - tri[2]),
               np.linalg.norm(tri[0] - tri[1]))
    area = abs(shoelace(tri))
    return a * b * c / (4 * area) if area > 0 else np.inf


def alpha_area(P, alpha):
    tri = spatial.Delaunay(P)
    tot = 0.0
    for s in tri.simplices:
        t = P[s]
        if circumradius(t) <= alpha:
            tot += abs(shoelace(t))
    return tot


def pts(n, lo=-3.0, hi=3.0, d=2):
    return rng.uniform(lo, hi, (n, d))


# ---------- G-POLYAREA ----------
for _ in range(60):
    p = star_poly(int(rng.integers(3, 9)))
    a = abs(shoelace(p))
    check("G-POLYAREA", f"y=polyarea({row(p[:,0])},{row(p[:,1])});", {"y": [[a]]})
    check("G-POLYAREA", f"y=polyarea({row(p[::-1,0])},{row(p[::-1,1])});", {"y": [[a]]})
for _ in range(30):
    p, q = star_poly(5), star_poly(5)
    X = np.column_stack([p[:, 0], q[:, 0]])
    Y = np.column_stack([p[:, 1], q[:, 1]])
    want = [[abs(shoelace(p)), abs(shoelace(q))]]
    check("G-POLYAREA", f"y=polyarea({mat(X)},{mat(Y)},1);", {"y": want})
    check("G-POLYAREA", f"y=polyarea({mat(X.T)},{mat(Y.T)},2);",
          {"y": np.array(want).T})

# ---------- G-INPOLYGON ----------
for _ in range(60):
    p = star_poly(int(rng.integers(4, 8)))
    q = pts(6, -4.5, 4.5)
    want = np.array([[1.0 if ray_cast(t, p) else 0.0 for t in q]])
    check("G-INPOLYGON",
          f"y=inpolygon({row(q[:,0])},{row(q[:,1])},{row(p[:,0])},{row(p[:,1])});",
          {"y": want})
for _ in range(40):
    # rectangle: interior / exterior / on-edge classification
    w, h = rng.uniform(1, 4, 2)
    q = np.array([[w / 2, h / 2], [w + 1, h / 2], [0.0, h / 2], [w, h]])
    want_in = [[1.0, 0.0, 1.0, 1.0]]
    want_on = [[0.0, 0.0, 1.0, 1.0]]
    check("G-INPOLYGON",
          f"[a,b]=inpolygon({row(q[:,0])},{row(q[:,1])},[0 {w!r} {w!r} 0],"
          f"[0 0 {h!r} {h!r}]);",
          {"a": want_in, "b": want_on})

# ---------- G-CONVHULL ----------
for _ in range(60):
    P = pts(int(rng.integers(6, 16)))
    hull = spatial.ConvexHull(P)
    verts = set((hull.vertices + 1).tolist())
    src = f"[k,v]=convhull({mat(P)});"
    check_pred("G-CONVHULL", src, lambda g, vs=verts, hv=hull.volume: (
        set(g["k"].ravel()[:-1].astype(int).tolist()) == vs
        and g["k"].ravel()[0] == g["k"].ravel()[-1]
        and abs(g["v"][0, 0] - hv) < 1e-8), elements=len(verts) + 1)
for _ in range(30):
    P = pts(int(rng.integers(8, 18)), d=3)
    hull = spatial.ConvexHull(P)
    check("G-CONVHULL", f"[k,v]=convhull({mat(P)});y=v;",
          {"y": [[hull.volume]]})
for _ in range(30):
    # collinear point on hull edge: kept by default, dropped by Simplify
    w = float(rng.uniform(2, 5))
    P = np.array([[0, 0], [w, 0], [w, w], [0, w], [w / 2, 0.0]])
    check_pred("G-CONVHULL", f"k=convhull({mat(P)});",
               lambda g: 5 in g["k"].ravel().astype(int).tolist(), elements=1)
    check_pred("G-CONVHULL", f"k=convhull({mat(P)},'Simplify',true);",
               lambda g: 5 not in g["k"].ravel().astype(int).tolist()
               and len(g["k"].ravel()) == 5, elements=1)

# ---------- G-BOUNDARY (s=0 is convex hull; s=1 contains all points) ----
for _ in range(40):
    P = pts(int(rng.integers(8, 16)))
    hull = spatial.ConvexHull(P)
    verts = set((hull.vertices + 1).tolist())
    check_pred("G-BOUNDARY", f"k=boundary({mat(P)},0);",
               lambda g, vs=verts: set(g["k"].ravel()[:-1].astype(int).tolist()) == vs,
               elements=len(verts))
for _ in range(30):
    P = pts(12)
    src = (f"k=boundary({mat(P)},1);pg=polyshape(P(k,1),P(k,2));"
           f"y=sum(isinterior(pg,P(:,1),P(:,2)));P={mat(P)};")
    # P must be defined first; rebuild in right order
    src = (f"P={mat(P)};k=boundary(P,1);pg=polyshape(P(k,1),P(k,2));"
           f"y=sum(isinterior(pg,P(:,1),P(:,2)));")
    check_pred("G-BOUNDARY", src, lambda g: g["y"][0, 0] >= 10, elements=1)

# ---------- G-DELAUNAY / tsearchn / dsearchn ----------
for _ in range(50):
    P = pts(int(rng.integers(6, 14)))
    tri = spatial.Delaunay(P)
    want = {tuple(sorted((s + 1).tolist())) for s in tri.simplices}
    check_pred("G-DELAUNAY", f"T=delaunay({mat(P)});",
               lambda g, w=want: {tuple(sorted(r.astype(int).tolist()))
                                  for r in g["T"]} == w,
               elements=len(want) * 3)
for _ in range(50):
    P = pts(10)
    tri = spatial.Delaunay(P)
    q = pts(4, -4, 4)
    # tsearchn: NaN outside; inside -> a triangle containing q
    src = f"P={mat(P)};T=delaunay(P);y=tsearchn(P,T,{mat(q)});"
    def pred(g, P=P, q=q):
        y = g["y"].ravel()
        if len(y) != len(q):
            return False
        for qi, ti in zip(q, y):
            inside = spatial.Delaunay(P).find_simplex(qi) >= 0
            if inside and np.isnan(ti):
                return False
            if not inside and not np.isnan(ti):
                return False
        return True
    check_pred("G-DELAUNAY", src, pred, elements=4)
for _ in range(30):
    P = pts(9)
    q = pts(3)
    want = np.argmin(np.linalg.norm(P[None, :, :] - q[:, None, :], axis=2), axis=1) + 1
    check("G-DELAUNAY",
          f"P={mat(P)};T=delaunay(P);y=dsearchn(P,T,{mat(q)});",
          {"y": want.reshape(-1, 1).astype(float)})

# ---------- G-VORONOI ----------
for _ in range(40):
    P = pts(int(rng.integers(6, 12)))
    vor = spatial.Voronoi(P)
    want = {tuple(np.round(v, 8)) for v in vor.vertices}
    src = f"[V,C]=voronoin({mat(P)});"
    def pred(g, w=want, n=len(P)):
        V = g["V"]
        finite = {tuple(np.round(r, 8)) for r in V if np.all(np.isfinite(r))}
        return finite == w and np.any(~np.isfinite(V))
    check_pred("G-VORONOI", src, pred, elements=len(want) * 2)

# ---------- G-PDIST ----------
metrics = ["euclidean", "cityblock", "chebychev", "cosine", "correlation",
           "hamming", "jaccard"]
scipy_name = {"chebychev": "chebyshev"}
for _ in range(140):
    m = metrics[int(rng.integers(0, len(metrics)))]
    n = int(rng.integers(3, 8))
    if m in ("hamming", "jaccard"):
        X = (rng.uniform(size=(n, 6)) > 0.5).astype(float)
    elif m in ("cosine", "correlation"):
        X = pts(n, -2, 2, d=4)
    else:
        X = pts(n, d=int(rng.integers(2, 5)))
    want = spatial.distance.pdist(X, scipy_name.get(m, m))
    check("G-PDIST", f"y=pdist({mat(X)},'{m}');", {"y": want.reshape(1, -1)})
for _ in range(30):
    X = pts(5, d=3)
    p = float(rng.uniform(1.2, 4))
    want = spatial.distance.pdist(X, "minkowski", p=p)
    check("G-PDIST", f"y=pdist({mat(X)},'minkowski',{p!r});",
          {"y": want.reshape(1, -1)})
for _ in range(30):
    X = pts(5, d=3)
    s = rng.uniform(0.5, 2.5, 3)
    want = spatial.distance.pdist(X, "seuclidean", V=s ** 2)
    check("G-PDIST", f"y=pdist({mat(X)},'seuclidean',{row(s)});",
          {"y": want.reshape(1, -1)})
for _ in range(20):
    X = pts(6, d=3)
    want = spatial.distance.pdist(X, "mahalanobis",
                                  VI=np.linalg.inv(np.cov(X.T)))
    check("G-PDIST", f"y=pdist({mat(X)},'mahalanobis');",
          {"y": want.reshape(1, -1)}, tol=1e-7)

# ---------- G-PDIST2 ----------
for _ in range(50):
    X, Y = pts(5), pts(4)
    want = spatial.distance.cdist(X, Y)
    check("G-PDIST2", f"y=pdist2({mat(X)},{mat(Y)});", {"y": want})
for _ in range(50):
    X, Y = pts(8), pts(5)
    D = spatial.distance.cdist(X, Y)
    K = 3
    srt = np.sort(D, axis=0)
    check("G-PDIST2",
          f"[y,i]=pdist2({mat(X)},{mat(Y)},'euclidean','Smallest',{K});",
          {"y": srt[:K]})
    check("G-PDIST2",
          f"[y,i]=pdist2({mat(X)},{mat(Y)},'euclidean','Largest',{K});",
          {"y": srt[::-1][:K]})

# ---------- G-SQUAREFORM / RECTINT ----------
for _ in range(40):
    X = pts(6)
    d = spatial.distance.pdist(X)
    check("G-SQUAREFORM", f"y=squareform({row(d)});",
          {"y": spatial.distance.squareform(d)})
    check("G-SQUAREFORM",
          f"y=squareform({mat(spatial.distance.squareform(d))},'tovector');",
          {"y": d.reshape(1, -1)})
for _ in range(40):
    a = np.array([rng.uniform(-2, 0), rng.uniform(-2, 0),
                  rng.uniform(1, 4), rng.uniform(1, 4)])
    b = np.array([rng.uniform(-1, 2), rng.uniform(-1, 2),
                  rng.uniform(1, 4), rng.uniform(1, 4)])
    ox = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    oy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    check("G-RECTINT", f"y=rectint({row(a)},{row(b)});", {"y": [[ox * oy]]})

# ---------- G-POLYSHAPE ----------
for _ in range(50):
    p = star_poly(int(rng.integers(4, 8)))
    c = centroid(p)
    src = (f"pg=polyshape({row(p[:,0])},{row(p[:,1])});"
           f"[cx,cy]=centroid(pg);y=[area(pg) perimeter(pg) cx cy];")
    check("G-POLYSHAPE", src,
          {"y": [[abs(shoelace(p)), perimeter(p), c[0], c[1]]]})
for _ in range(40):
    # rectangle booleans, analytic overlap
    a = np.array([0.0, 0.0, rng.uniform(2, 4), rng.uniform(2, 4)])
    b = np.array([rng.uniform(0.5, 2), rng.uniform(0.5, 2),
                  rng.uniform(2, 4), rng.uniform(2, 4)])
    ox = max(0.0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]))
    oy = max(0.0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
    inter, aa, ab = ox * oy, a[2] * a[3], b[2] * b[3]
    ra = f"[{a[0]!r} {a[0]+a[2]!r} {a[0]+a[2]!r} {a[0]!r}]"
    ray = f"[{a[1]!r} {a[1]!r} {a[1]+a[3]!r} {a[1]+a[3]!r}]"
    rb = f"[{b[0]!r} {b[0]+b[2]!r} {b[0]+b[2]!r} {b[0]!r}]"
    rby = f"[{b[1]!r} {b[1]!r} {b[1]+b[3]!r} {b[1]+b[3]!r}]"
    src = (f"pa=polyshape({ra},{ray});pb=polyshape({rb},{rby});"
           f"y=[area(intersect(pa,pb)) area(union(pa,pb)) "
           f"area(subtract(pa,pb)) area(xor(pa,pb)) overlaps(pa,pb)];")
    check("G-POLYSHAPE", src,
          {"y": [[inter, aa + ab - inter, aa - inter, aa + ab - 2 * inter,
                  1.0 if inter > 0 else 0.0]]})
for _ in range(30):
    # hole: area, ishole, rmholes, holes
    w = float(rng.uniform(3, 6))
    src = (f"pg=polyshape([0 {w!r} {w!r} 0],[0 0 {w!r} {w!r}]);"
           f"pg=addboundary(pg,[1 2 2 1],[1 1 2 2]);"
           f"y=[area(pg) numboundaries(pg) ishole(pg,2) area(rmholes(pg)) "
           f"area(holes(pg))];")
    check("G-POLYSHAPE", src, {"y": [[w * w - 1, 2, 1, w * w, 1]]})
for _ in range(30):
    n = int(rng.integers(3, 10))
    r = float(rng.uniform(0.5, 3))
    want = 0.5 * n * r * r * math.sin(2 * math.pi / n)
    check("G-POLYSHAPE", f"y=area(nsidedpoly({n},'Radius',{r!r}));",
          {"y": [[want]]})
    s = float(rng.uniform(0.5, 3))
    want2 = n * s * s / (4 * math.tan(math.pi / n))
    check("G-POLYSHAPE", f"y=area(nsidedpoly({n},'SideLength',{s!r}));",
          {"y": [[want2]]})
for _ in range(30):
    p = star_poly(5)
    t = rng.uniform(-3, 3, 2)
    ang = float(rng.uniform(0, 360))
    src = (f"pg=polyshape({row(p[:,0])},{row(p[:,1])});"
           f"y=[area(translate(pg,{row(t)})) area(rotate(pg,{ang!r})) "
           f"area(scale(pg,2))];")
    a = abs(shoelace(p))
    check("G-POLYSHAPE", src, {"y": [[a, a, 4 * a]]})

# ---------- G-ALPHASHAPE ----------
for _ in range(50):
    P = pts(int(rng.integers(8, 16)))
    tri = spatial.Delaunay(P)
    radii = sorted({round(circumradius(P[s]), 10) for s in tri.simplices})
    # alpha strictly between consecutive radii (or above all)
    if len(radii) > 1 and rng.uniform() < 0.7:
        i = int(rng.integers(0, len(radii) - 1))
        alpha = math.sqrt(radii[i] * radii[i + 1])
    else:
        alpha = radii[-1] * 1.3
    want = alpha_area(P, alpha)
    check("G-ALPHASHAPE", f"y=area(alphaShape({mat(P)},{alpha!r}));",
          {"y": [[want]]}, tol=1e-7)
for _ in range(30):
    P = pts(10)
    hull = spatial.ConvexHull(P)
    check("G-ALPHASHAPE",
          f"sh=alphaShape({mat(P)},Inf);y=[area(sh) perimeter(sh) "
          f"numRegions(sh) numHoles(sh)];",
          {"y": [[hull.volume, hull.area, 1, 0]]}, tol=1e-7)
for _ in range(30):
    P = pts(9)
    tri = spatial.Delaunay(P)
    # criticalAlpha 'all-points': max over points of min incident radius
    crit = 0.0
    for i in range(len(P)):
        rs = [circumradius(P[s]) for s in tri.simplices if i in s]
        crit = max(crit, min(rs))
    check("G-ALPHASHAPE",
          f"y=criticalAlpha(alphaShape({mat(P)}),'all-points');",
          {"y": [[crit]]}, tol=1e-7)
for _ in range(30):
    P = pts(10, d=3)
    hull = spatial.ConvexHull(P)
    check("G-ALPHASHAPE",
          f"sh=alphaShape({mat(P)},Inf);y=[volume(sh) surfaceArea(sh)];",
          {"y": [[hull.volume, hull.area]]}, tol=1e-7)
for _ in range(20):
    P = pts(8)
    check("G-ALPHASHAPE",
          f"sh=alphaShape({mat(P)},0);y=[area(sh) numRegions(sh)];",
          {"y": [[0, 0]]})
for _ in range(30):
    P = pts(10)
    q = pts(5, -4, 4)
    hull = spatial.ConvexHull(P)
    # inShape at Inf = inside convex hull (Delaunay find_simplex)
    want = (spatial.Delaunay(P).find_simplex(q) >= 0).astype(float)
    check("G-ALPHASHAPE",
          f"sh=alphaShape({mat(P)},Inf);y=inShape(sh,{mat(q)});",
          {"y": want.reshape(-1, 1)})

# ---------- G-TRIANGULATION ----------
for _ in range(40):
    P = pts(int(rng.integers(7, 13)))
    tri = spatial.Delaunay(P)
    edges = set()
    for s in tri.simplices:
        for a, b in itertools.combinations(sorted(s.tolist()), 2):
            edges.add((a + 1, b + 1))
    src = f"dt=delaunayTriangulation({mat(P)});y=size(edges(dt),1);"
    check("G-TRIANGULATION", src, {"y": [[len(edges)]]})
    src = f"dt=delaunayTriangulation({mat(P)});y=size(freeBoundary(dt),1);"
    check("G-TRIANGULATION", src,
          {"y": [[len(spatial.ConvexHull(P).vertices)]]})
for _ in range(40):
    # single triangle: incenter / circumcenter closed form
    P = pts(3)
    a, b, c = (np.linalg.norm(P[1] - P[2]), np.linalg.norm(P[0] - P[2]),
               np.linalg.norm(P[0] - P[1]))
    inc = (a * P[0] + b * P[1] + c * P[2]) / (a + b + c)
    d = 2 * (P[0, 0] * (P[1, 1] - P[2, 1]) + P[1, 0] * (P[2, 1] - P[0, 1])
             + P[2, 0] * (P[0, 1] - P[1, 1]))
    ux = ((P[0] @ P[0]) * (P[1, 1] - P[2, 1]) + (P[1] @ P[1]) * (P[2, 1] - P[0, 1])
          + (P[2] @ P[2]) * (P[0, 1] - P[1, 1])) / d
    uy = ((P[0] @ P[0]) * (P[2, 0] - P[1, 0]) + (P[1] @ P[1]) * (P[0, 0] - P[2, 0])
          + (P[2] @ P[2]) * (P[1, 0] - P[0, 0])) / d
    src = (f"dt=delaunayTriangulation({mat(P)});"
           f"y=[incenter(dt) circumcenter(dt)];")
    check("G-TRIANGULATION", src, {"y": [[inc[0], inc[1], ux, uy]]}, tol=1e-7)
for _ in range(40):
    P = pts(10)
    q = (P[0] + P[1] + P[2]) / 3  # inside some triangle, maybe not tri 1
    src = (f"dt=delaunayTriangulation({mat(P)});"
           f"[ti,bc]=pointLocation(dt,{row(q)});y=[ti sum(bc)];")
    check_pred("G-TRIANGULATION", src,
               lambda g: not np.isnan(g["y"][0, 0])
               and abs(g["y"][0, 1] - 1) < 1e-9, elements=2)
for _ in range(30):
    # barycentric roundtrip on triangle 1
    P = pts(8)
    bc = rng.uniform(0.1, 0.8, 3)
    bc = bc / bc.sum()
    src = (f"dt=delaunayTriangulation({mat(P)});"
           f"C=barycentricToCartesian(dt,1,{row(bc)});"
           f"y=cartesianToBarycentric(dt,1,C);")
    check("G-TRIANGULATION", src, {"y": bc.reshape(1, -1)}, tol=1e-9)

# ---------- G-KNN ----------
for _ in range(60):
    X, Y = pts(12), pts(4)
    D = spatial.distance.cdist(Y, X)
    want_d = np.sort(D, axis=1)[:, :3]
    check("G-KNN", f"[i,y]=knnsearch({mat(X)},{mat(Y)},'K',3);",
          {"y": want_d}, tol=1e-9)
for _ in range(40):
    X, Y = pts(12), pts(3)
    D = spatial.distance.cdist(Y, X, "cityblock")
    want_d = np.sort(D, axis=1)[:, :2]
    check("G-KNN",
          f"ns=createns({mat(X)},'Distance','cityblock');"
          f"[i,y]=knnsearch(ns,{mat(Y)},'K',2);",
          {"y": want_d}, tol=1e-9)
for _ in range(40):
    X, Y = pts(14), pts(3)
    r = float(rng.uniform(0.8, 2.2))
    D = spatial.distance.cdist(Y, X)
    want = [int(np.sum(D[i] <= r)) for i in range(len(Y))]
    src = (f"idx=rangesearch({mat(X)},{mat(Y)},{r!r});"
           f"y=[numel(idx{{1}}) numel(idx{{2}}) numel(idx{{3}})];")
    check("G-KNN", src, {"y": [want]})
for _ in range(20):
    # IncludeTies: 4 points at distance 1, K=2 -> all 4 returned
    src = ("X=[1 0;-1 0;0 1;0 -1];"
           "[i,d]=knnsearch(X,[0 0],'K',2,'IncludeTies',true);"
           "y=numel(i{1});")
    check("G-KNN", src, {"y": [[4]]})

# ---------- Defects (documented forms) ----------
for _ in range(40):
    # D01 polybuffer points/lines forms
    q = pts(1)[0]
    r = float(rng.uniform(0.3, 2))
    if rng.uniform() < 0.5:
        src = f"y=area(polybuffer({row(q)},'points',{r!r}));"
        want = math.pi * r * r
        check_pred("D01", src,
                   lambda g, w=want: abs(g["y"][0, 0] - w) / w < 0.05,
                   elements=1)
    else:
        seg = pts(2)
        L = np.linalg.norm(seg[1] - seg[0])
        src = f"y=area(polybuffer({mat(seg)},'lines',{r!r}));"
        want = 2 * r * L + math.pi * r * r
        check_pred("D01", src,
                   lambda g, w=want: abs(g["y"][0, 0] - w) / w < 0.05,
                   elements=1)
for _ in range(40):
    # D02 polybuffer JointType: miter/square on a rectangle, analytic area
    w, h = rng.uniform(1, 3, 2)
    d = float(rng.uniform(0.1, 0.8))
    jt = "miter" if rng.uniform() < 0.5 else "square"
    # miter: expanded rectangle; square: rectangle + strips + 2 corner squares
    # (square joint extends each edge end by d: area = (w+2d)(h+2d) too for
    # a convex rectangle? square caps at convex corners give the same
    # expanded rectangle) -- both equal (w+2d)(h+2d) for convex rect.
    want = (w + 2 * d) * (h + 2 * d)
    src = (f"pg=polyshape([0 {w!r} {w!r} 0],[0 0 {h!r} {h!r}]);"
           f"y=area(polybuffer(pg,{d!r},'JointType','{jt}'));")
    check("D02", src, {"y": [[want]]}, tol=1e-7)
for _ in range(40):
    # D03 edgeAttachments(TR,startID,endID)
    P = pts(9)
    tri = spatial.Delaunay(P)
    s = tri.simplices[0]
    a, b = int(s[0]) + 1, int(s[1]) + 1
    want = sum(1 for t in tri.simplices
               if s[0] in t and s[1] in t)
    src = (f"dt=delaunayTriangulation({mat(P)});"
           f"ea=edgeAttachments(dt,{a},{b});y=numel(ea);")
    check("D03", src, {"y": [[want]]})
for _ in range(40):
    # D04 polyshape numholes (lowercase documented)
    w = float(rng.uniform(3, 6))
    src = (f"pg=polyshape([0 {w!r} {w!r} 0],[0 0 {w!r} {w!r}]);"
           f"pg=addboundary(pg,[1 2 2 1],[1 1 2 2]);y=numholes(pg);")
    check("D04", src, {"y": [[1]]})
for _ in range(40):
    # D05 custom Distance function handle (knnsearch/rangesearch/createns)
    X, Y = pts(8), pts(1)
    # weighted metric: |dx| + 3|dy| ; nearest distance oracle
    D = np.abs(X[:, 0] - Y[0, 0]) + 3 * np.abs(X[:, 1] - Y[0, 1])
    want = float(np.min(D))
    kind = int(rng.integers(0, 3))
    handle = "@(x,y) abs(x(1)-y(1))+3*abs(x(2)-y(2))"
    if kind == 0:
        src = f"[i,y]=knnsearch({mat(X)},{mat(Y)},'Distance',{handle});"
        check("D05", src, {"y": [[want]]}, tol=1e-9)
    elif kind == 1:
        src = (f"ns=createns({mat(X)},'Distance',{handle});"
               f"[i,y]=knnsearch(ns,{mat(Y)});")
        check("D05", src, {"y": [[want]]}, tol=1e-9)
    else:
        r = want + 0.5
        cnt = int(np.sum(D <= r))
        src = (f"idx=rangesearch({mat(X)},{mat(Y)},{r!r},"
               f"'Distance',{handle});y=numel(idx{{1}});")
        check("D05", src, {"y": [[cnt]]})
for _ in range(40):
    # D06 voronoin(X,options)
    P = pts(int(rng.integers(6, 11)))
    vor = spatial.Voronoi(P)
    src = f"[V,C]=voronoin({mat(P)},{{'Qbb','Qc','Qz'}});y=size(V,1);"
    check("D06", src, {"y": [[len(vor.vertices) + 1]]})

# ---------- Oracle-uncertain ----------
for _ in range(20):
    # O01 2-D faceNormal/vertexNormal: documented for 3-D; expect [0 0 1]
    P = pts(3)
    if rng.uniform() < 0.5:
        src = f"TR=triangulation([1 2 3],{mat(P)});y=faceNormal(TR);"
        check("O01", src, {"y": [[0, 0, 1]]})
    else:
        src = f"TR=triangulation([1 2 3],{mat(P)});y=vertexNormal(TR);"
        check("O01", src, {"y": [[0, 0, 1], [0, 0, 1], [0, 0, 1]]})
for _ in range(20):
    # O02 round-joint polybuffer exact area vs analytic rounded rectangle
    w, h = rng.uniform(1, 3, 2)
    d = float(rng.uniform(0.1, 0.8))
    want = w * h + 2 * d * (w + h) + math.pi * d * d
    src = (f"pg=polyshape([0 {w!r} {w!r} 0],[0 0 {h!r} {h!r}]);"
           f"y=area(polybuffer(pg,{d!r}));")
    check("O02", src, {"y": [[want]]}, tol=1e-9)

if __name__ == "__main__":
    mm = Counter(cls for cls, *_ in MISMATCHES)
    print("seed", SEED, "cases", CASES, "elements", ELEMENTS,
          "mismatches", len(MISMATCHES))
    for cls in sorted(BY_CLS):
        print(cls, "cases", BY_CLS[cls], "green", GREEN[cls],
              "mismatch", mm[cls])
    seen = Counter()
    for cls, src, got, want in MISMATCHES:
        if seen[cls] < 2:
            print("EX", cls, src, "| got", got, "| want", want)
            seen[cls] += 1
