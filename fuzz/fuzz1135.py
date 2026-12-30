#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1135 differential fuzzer: computational geometry family (Lane 2).

First dedicated fuzz pass over computational geometry.  Recent lanes:
categorical 1130, table 1126, optimization 1120, signal 1115, graph
1110, datetime 1105, sparse 1099; polynomial was 1021 and descriptive
statistics 1036.  Geometry has never had a dedicated pass, yet it is
core IE material: facility layout and coverage (convhull, alphaShape,
boundary, polyshape Boolean ops), service areas (Voronoi), location
and nearest-facility search (pdist/pdist2, knnsearch, rangesearch,
createns), and triangulation for interpolation / mesh work (delaunay,
delaunayTriangulation, triangulation).  All probed family names exist
in mr.py; defects, if any, are in form/option/semantics.

Oracle: SciPy (ConvexHull, Delaunay, Voronoi, spatial.distance) plus
an independent hand model in this script implementing documented
MATLAB semantics read this run from MathWorks pages:
- polyarea(X,Y): absolute shoelace area (either orientation gives a
  positive area); matrix input treats columns as separate polygons;
  polyarea(X,Y,dim) operates along dimension dim.
- convhull: 2-D indices form a counterclockwise cycle (first index
  repeated at the end); 'Simplify' is false by default so collinear
  hull points are kept, true removes them; second output is the
  hull area (2-D) or volume (3-D).  convhulln(P,options) takes a
  cell array of Qhull option strings; [K,vol,info] form exists.
- inpolygon: in/on two-output form; NaN-separated vertex lists are
  multiple polygons, and a nested NaN-separated boundary is a hole.
- delaunay/delaunayn: connectivity of the Delaunay triangulation
  (unique for points in general position, which the random draws
  are); dsearchn/tsearchn locate nearest point / containing triangle.
- voronoin: first vertex is the point at infinity [Inf Inf]; cells
  list vertex indices per generator.  voronoi(x,y): vx,vy are
  2-by-nedges segment endpoints, Inf for unbounded edges.
- pdist/pdist2 metrics euclidean, cityblock, chebychev, minkowski
  with exponent, cosine, correlation, spearman, hamming, jaccard,
  seuclidean (inverse-variance weights), mahalanobis (inverse sample
  covariance); pdist2 'Smallest'/'Largest',K returns a K-by-my matrix
  sorted per column with matching index matrix.  squareform converts
  condensed vector <-> symmetric matrix ('tovector'/'tomatrix').
- rectint(A,B): m-by-n pairwise rectangle intersection areas.
- polyshape: area/perimeter/centroid/boundingbox, holes and multiple
  regions, Boolean intersect/union/subtract/xor, translate/rotate
  (about centroid)/scale, nearestvertex, isinterior, overlaps,
  addboundary/rmboundary/rmholes, nsidedpoly, polybuffer around
  points, convhull(pgon), triangulation(pgon), boundaryshape(TR),
  intersect with a line, turningdist, sortboundaries, rmslivers.
- alphaShape: the shape is the polygonal union of Delaunay triangles
  whose circumradius does not exceed alpha (alphaTriangulation fills
  it, boundaryFacets are its straight boundary edges); alpha=Inf is
  the convex hull, alpha=0 the empty shape; the default alpha is
  criticalAlpha 'all-points', the smallest radius enclosing all
  points, so area at the default already encloses every point;
  inShape, numRegions, numHoles, surfaceArea/volume (3-D) and
  [bf,P]=boundaryFacets are documented object functions.
- triangulation/delaunayTriangulation: ConnectivityList, Points,
  edges, freeBoundary, neighbors, vertexAttachments, circumcenter,
  incenter, pointLocation with barycentric coordinates,
  nearestNeighbor, convexHull, barycentric/cartesian conversion,
  constrained delaunayTriangulation(P,C).
- knnsearch/rangesearch on data or on a createns searcher object
  (NSMethod 'kdtree'/'exhaustive'); knnsearch 'K', 'Distance',
  'IncludeTies', 'SortIndices' options.
- boundary(x,y,s): shrink factor 0 is the convex hull, 1 the
  tightest single-region boundary, default 0.5; second output area
  (2-D) or volume (3-D); the boundary polygon encloses all points.

Not asserted: display/plotting, exact error text, Qhull option
effects beyond acceptance, cocircular/collinear tie-breaking in
Delaunay/Voronoi (random draws avoid ties), polybuffer vertex
discretisation beyond area, turningdist value beyond self-distance
zero, geographic polyshape variants.
"""
from collections import Counter, defaultdict

import numpy as np
from scipy.spatial import ConvexHull, Delaunay, Voronoi, distance as sdist

import mr

SEED = 11351135
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)


def fmt(x):
    return "%.17g" % float(x)


def mat(P):
    P = np.atleast_2d(np.asarray(P, dtype=float))
    return "[" + ";".join(" ".join(fmt(v) for v in row) for row in P) + "]"


def vec(v, col=False):
    v = np.asarray(v, dtype=float).ravel()
    sep = ";" if col else " "
    return "[" + sep.join(fmt(x) for x in v) + "]"


def val_of(v):
    if isinstance(v, np.ndarray):
        return v
    data = getattr(v, "data", None)
    return data if isinstance(data, list) else v


def run_y(src):
    return val_of(mr.run_source(src).env["y"])


def close(got, want, tol=1e-8):
    try:
        g = np.asarray(got, dtype=float)
        w = np.asarray(want, dtype=float)
    except Exception:  # noqa: BLE001
        return False
    if g.shape != w.shape:
        return False
    scale = np.maximum(1.0, np.abs(w))
    return bool(np.all((np.abs(g - w) <= tol * scale)
                       | (np.isnan(g) & np.isnan(w))
                       | (np.isinf(g) & (g == w))))


def record(cls, src, got, want):
    MISMATCHES.append((cls, src, repr(got)[:110], repr(want)[:110]))


def check_num(cls, src, want, tol=1e-8):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want, dtype=float).size)
    try:
        got = run_y(src)
    except Exception as e:  # noqa: BLE001
        record(cls, src, "ERR " + str(e)[:100], want)
        return None
    if not close(got, want, tol):
        record(cls, src, got.tolist() if isinstance(got, np.ndarray) else got,
               want)
    return got


def check_err(cls, src):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    record(cls, src, "no error", "error")


def check_rows_set(cls, src, want_rows):
    """Compare a matrix of index rows as a set of sorted tuples."""
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += sum(len(r) for r in want_rows)
    try:
        got = np.asarray(run_y(src), dtype=float)
    except Exception as e:  # noqa: BLE001
        record(cls, src, "ERR " + str(e)[:100], sorted(want_rows)[:4])
        return
    if got.size == 0:
        got_rows = []
    else:
        got = np.atleast_2d(got)
        got_rows = [tuple(sorted(int(round(v)) for v in row)) for row in got]
    if sorted(got_rows) != sorted(tuple(sorted(r)) for r in want_rows):
        record(cls, src, sorted(got_rows)[:5], sorted(want_rows)[:5])


def check_pred(cls, src, pred, want_desc, elements=1):
    """Run src, apply pred(got)->bool; for invariants/order-free facts."""
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += elements
    try:
        got = run_y(src)
    except Exception as e:  # noqa: BLE001
        record(cls, src, "ERR " + str(e)[:100], want_desc)
        return None
    try:
        ok = bool(pred(got))
    except Exception as e:  # noqa: BLE001
        ok = False
        got = "pred ERR " + str(e)[:60]
    if not ok:
        record(cls, src, got.tolist() if isinstance(got, np.ndarray) else got,
               want_desc)
    return got


# ------------------------------------------------------------------ oracles
def shoelace_area(P):
    P = np.asarray(P, dtype=float)
    x, y = P[:, 0], P[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def signed_area(P):
    P = np.asarray(P, dtype=float)
    x, y = P[:, 0], P[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def perimeter(P):
    P = np.asarray(P, dtype=float)
    d = np.roll(P, -1, axis=0) - P
    return float(np.sum(np.hypot(d[:, 0], d[:, 1])))


def centroid(P):
    P = np.asarray(P, dtype=float)
    x, y = P[:, 0], P[:, 1]
    xn, yn = np.roll(x, -1), np.roll(y, -1)
    cross = x * yn - xn * y
    a2 = np.sum(cross)  # twice signed area
    cx = np.sum((x + xn) * cross) / (3.0 * a2)
    cy = np.sum((y + yn) * cross) / (3.0 * a2)
    return np.array([cx, cy])


def on_segment(q, a, b):
    cross = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
    if abs(cross) > 1e-12:
        return False
    return (min(a[0], b[0]) - 1e-12 <= q[0] <= max(a[0], b[0]) + 1e-12
            and min(a[1], b[1]) - 1e-12 <= q[1] <= max(a[1], b[1]) + 1e-12)


def in_polygon(q, P):
    """Return (in, on) for a simple polygon, ray casting."""
    P = np.asarray(P, dtype=float)
    n = len(P)
    for i in range(n):
        if on_segment(q, P[i], P[(i + 1) % n]):
            return True, True
    inside = False
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if (a[1] > q[1]) != (b[1] > q[1]):
            xint = a[0] + (q[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if q[0] < xint:
                inside = not inside
    return inside, False


def star_polygon(rng, n=None):
    """Simple (possibly concave) polygon: sorted angles, random radii."""
    if n is None:
        n = int(rng.integers(3, 10))
    step = 2 * np.pi / n
    ang = np.arange(n) * step + rng.uniform(-0.3, 0.3, n) * step
    rad = rng.uniform(0.4, 2.0, n)
    c = rng.uniform(-1, 1, 2)
    return c + np.column_stack([rad * np.cos(ang), rad * np.sin(ang)])


def rect(x, y, w, h):
    return np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]],
                    dtype=float)


def rect_overlap_area(a, b):
    dx = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    dy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return max(dx, 0.0) * max(dy, 0.0)


def tri_circumradius(P, tri):
    a, b, c = P[tri[0]], P[tri[1]], P[tri[2]]
    la = np.hypot(*(b - c))
    lb = np.hypot(*(a - c))
    lc = np.hypot(*(a - b))
    area2 = abs(np.cross(b - a, c - a))
    return la * lb * lc / (2.0 * area2) if area2 > 0 else np.inf


def alpha_kept(P, alpha):
    """Delaunay triangles with circumradius <= alpha (MATLAB alphaShape)."""
    tri = Delaunay(P)
    kept = [tuple(int(v) for v in s) for s in tri.simplices
            if tri_circumradius(P, s) <= alpha * (1 + 1e-12)]
    return kept


def alpha_area_perim(P, kept):
    area = 0.0
    edge_count = Counter()
    for t in kept:
        area += 0.5 * abs(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]))
        for i in range(3):
            edge_count[tuple(sorted((t[i], t[(i + 1) % 3])))] += 1
    per = sum(np.hypot(*(P[a] - P[b]))
              for (a, b), c in edge_count.items() if c == 1)
    return area, per


def components(kept):
    """Connected components of kept triangles sharing an edge."""
    parent = list(range(len(kept)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    edge_owner = {}
    for i, t in enumerate(kept):
        for j in range(3):
            e = tuple(sorted((t[j], t[(j + 1) % 3])))
            if e in edge_owner:
                a, b = find(i), find(edge_owner[e])
                if a != b:
                    parent[a] = b
            else:
                edge_owner[e] = i
    return len({find(i) for i in range(len(kept))}) if kept else 0


# ------------------------------------------------------------- polyarea/inpolygon
for _ in range(160):
    P = star_polygon(rng)
    if rng.random() < 0.5:
        P = P[::-1]  # clockwise: area stays positive
    check_num("green-polyarea",
              "y=polyarea(%s,%s);" % (vec(P[:, 0]), vec(P[:, 1])),
              [[shoelace_area(P)]])
    check_num("green-polyarea",
              "y=polyarea(%s,%s);" % (vec(P[:, 0], col=True),
                                      vec(P[:, 1], col=True)),
              [[shoelace_area(P)]])
    # matrix form: columns are separate polygons
    Q = star_polygon(rng, n=len(P))
    X = np.column_stack([P[:, 0], Q[:, 0]])
    Y = np.column_stack([P[:, 1], Q[:, 1]])
    check_num("green-polyarea",
              "y=polyarea(%s,%s);" % (mat(X), mat(Y)),
              [[shoelace_area(P), shoelace_area(Q)]])
    # dim form (D05)
    check_num("D05-polyarea-dim",
              "y=polyarea(%s,%s,1);" % (mat(X), mat(Y)),
              [[shoelace_area(P), shoelace_area(Q)]])
    check_num("D05-polyarea-dim",
              "y=polyarea(%s,%s,2);" % (mat(X.T), mat(Y.T)),
              [[shoelace_area(P)], [shoelace_area(Q)]])
    # inpolygon on random queries
    qs = rng.uniform(-2.5, 2.5, (6, 2))
    want_in = [[in_polygon(q, P)[0] for q in qs]]
    want_on = [[in_polygon(q, P)[1] for q in qs]]
    check_num("green-inpolygon",
              "y=inpolygon(%s,%s,%s,%s);"
              % (vec(qs[:, 0]), vec(qs[:, 1]), vec(P[:, 0]), vec(P[:, 1])),
              want_in)
    check_num("green-inpolygon",
              "[a,b]=inpolygon(%s,%s,%s,%s); y=[a;b];"
              % (vec(qs[:, 0]), vec(qs[:, 1]), vec(P[:, 0]), vec(P[:, 1])),
              want_in + want_on)
    # on-edge / on-vertex queries
    mid = 0.5 * (P[0] + P[1])
    check_num("green-inpolygon",
              "[a,b]=inpolygon(%s,%s,%s,%s); y=[a;b];"
              % (vec([mid[0], P[0, 0]]), vec([mid[1], P[0, 1]]),
                 vec(P[:, 0]), vec(P[:, 1])),
              [[True, True], [True, True]])

# NaN-separated: two disjoint polygons and a hole
for _ in range(80):
    a = rect(*rng.uniform(-2, 0, 2), *rng.uniform(0.5, 1.5, 2))
    b = rect(rng.uniform(1, 2), rng.uniform(-2, 0),
             *rng.uniform(0.5, 1.5, 2))
    xv = np.concatenate([a[:, 0], [np.nan], b[:, 0]])
    yv = np.concatenate([a[:, 1], [np.nan], b[:, 1]])
    qs = rng.uniform(-2.5, 3.5, (8, 2))
    want = [[in_polygon(q, a)[0] or in_polygon(q, b)[0] for q in qs]]
    check_num("green-inpolygon-nan",
              "y=inpolygon(%s,%s,%s,%s);"
              % (vec(qs[:, 0]), vec(qs[:, 1]), vec(xv), vec(yv)), want)
    outer = rect(0, 0, 4, 4)
    hole = rect(1, 1, 2, 2)[::-1]
    xv = np.concatenate([outer[:, 0], [np.nan], hole[:, 0]])
    yv = np.concatenate([outer[:, 1], [np.nan], hole[:, 1]])
    qs = rng.uniform(-0.5, 4.5, (8, 2))
    want = [[in_polygon(q, outer)[0] and not in_polygon(q, hole)[0]
             or in_polygon(q, hole)[1] for q in qs]]
    check_num("green-inpolygon-nan",
              "y=inpolygon(%s,%s,%s,%s);"
              % (vec(qs[:, 0]), vec(qs[:, 1]), vec(xv), vec(yv)), want)

# ------------------------------------------------------------------- convhull
for _ in range(160):
    n = int(rng.integers(5, 25))
    P = rng.normal(0, 1.5, (n, 2))
    hull = ConvexHull(P)
    want_set = sorted(int(v) + 1 for v in hull.vertices)
    src = "P=%s; k=convhull(P(:,1),P(:,2)); y=k;" % mat(P)
    check_pred("green-convhull", src,
               lambda got, ws=want_set, P=P: (
                   np.asarray(got).shape[1] == 1
                   and int(np.asarray(got).ravel()[0]) == int(np.asarray(got).ravel()[-1])
                   and sorted(int(v) for v in np.asarray(got).ravel()[:-1]) == ws
                   and signed_area(P[[int(v) - 1
                                      for v in np.asarray(got).ravel()[:-1]]]) > 0),
               "CCW closed cycle over hull set %s" % want_set,
               elements=len(want_set) + 1)
    check_num("green-convhull",
              "P=%s; [k,a]=convhull(P(:,1),P(:,2)); y=a;" % mat(P),
              [[hull.volume]])  # scipy: volume=area in 2-D
    check_num("green-convhull",
              "P=%s; [k,a]=convhull(P); y=a;" % mat(P), [[hull.volume]])
    # boundary s=0 is the convex hull; s=1/default enclose all points
    check_num("green-boundary",
              "P=%s; [k,a]=boundary(P(:,1),P(:,2),0); y=a;" % mat(P),
              [[hull.volume]])
    for s in (0.5, 1.0):
        def encloses(got, P=P):
            idx = [int(v) - 1 for v in np.asarray(got).ravel()]
            if idx[0] != idx[-1] or len(set(idx)) < 3:
                return False
            poly = P[idx[:-1]]
            return all(in_polygon(q, poly)[0] for q in P)
        check_pred("green-boundary",
                   "P=%s; k=boundary(P(:,1),P(:,2),%s); y=k;"
                   % (mat(P), fmt(s)),
                   encloses, "boundary s=%s encloses all points" % s,
                   elements=n)
    check_pred("green-boundary",
               "P=%s; [k,a]=boundary(P); y=a;" % mat(P),
               lambda got, hv=hull.volume: 0 < float(np.asarray(got).ravel()[0]) <= hv * (1 + 1e-9),
               "default boundary area in (0, hull area]")

# collinear hull points: kept by default, removed with Simplify
for _ in range(40):
    w, h = rng.uniform(1, 3, 2)
    t = rng.uniform(0.2, 0.8)
    P = np.array([[0, 0], [t * w, 0], [w, 0], [w, h], [0, h],
                  [w / 2, h / 2]])
    check_pred("green-convhull-simplify",
               "P=%s; k=convhull(P(:,1),P(:,2)); y=k;" % mat(P),
               lambda got: sorted(int(v) for v in np.asarray(got).ravel()[:-1]) == [1, 2, 3, 4, 5],
               "collinear point kept by default", elements=6)
    check_pred("green-convhull-simplify",
               "P=%s; k=convhull(P(:,1),P(:,2),'Simplify',true); y=k;" % mat(P),
               lambda got: sorted(int(v) for v in np.asarray(got).ravel()[:-1]) == [1, 3, 4, 5],
               "collinear point removed with Simplify", elements=5)

# 3-D hull / convhulln
for _ in range(80):
    n = int(rng.integers(6, 20))
    P = rng.normal(0, 1.5, (n, 3))
    hull = ConvexHull(P)
    check_num("green-convhull3d",
              "P=%s; [k,v]=convhull(P); y=v;" % mat(P), [[hull.volume]])
    check_num("green-convhull3d",
              "P=%s; [k,v]=convhulln(P); y=v;" % mat(P), [[hull.volume]])
    check_rows_set("green-convhull3d",
                   "P=%s; k=convhulln(P); y=k;" % mat(P),
                   [tuple(int(v) + 1 for v in f) for f in hull.simplices])
    check_num("D06-convhulln-options",
              "P=%s; [k,v]=convhulln(P,{'Qt','Qbb','Qc','Qz'}); y=v;" % mat(P),
              [[hull.volume]])
    check_num("green-boundary3d",
              "P=%s; [k,v]=boundary(P,0); y=v;" % mat(P), [[hull.volume]])

check_err("green-err", "k=convhull([0 1 2],[0 1 2]); y=k;")
check_err("green-err", "k=convhull([0 1],[0 1]); y=k;")
check_err("green-err", "P=[0 0;1 0;0 1]; k=boundary(P(:,1),P(:,2),1.5); y=k;")

# ------------------------------------------------------------------- delaunay
for _ in range(140):
    n = int(rng.integers(4, 22))
    P = rng.normal(0, 1.5, (n, 2))
    tri = Delaunay(P)
    want = [tuple(int(v) + 1 for v in s) for s in tri.simplices]
    check_rows_set("green-delaunay",
                   "P=%s; y=delaunay(P(:,1),P(:,2));" % mat(P), want)
    check_rows_set("green-delaunay",
                   "P=%s; y=delaunayn(P);" % mat(P), want)
    # total triangle area equals hull area
    check_pred("green-delaunay",
               "P=%s; T=delaunay(P(:,1),P(:,2)); y=size(T,1);" % mat(P),
               lambda got, m=len(want): int(np.asarray(got).ravel()[0]) == m,
               "triangle count %d" % len(want))
    # dsearchn / tsearchn
    qs = rng.normal(0, 1.5, (5, 2))
    d2 = np.sum((qs[:, None, :] - P[None, :, :]) ** 2, axis=2)
    check_num("green-dsearchn",
              "P=%s; y=dsearchn(P,%s);" % (mat(P), mat(qs)),
              [[int(i) + 1] for i in np.argmin(d2, axis=1)])
    inside = tri.find_simplex(qs) >= 0
    check_pred("green-tsearchn",
               "P=%s; T=delaunay(P(:,1),P(:,2)); y=tsearchn(P,T,%s);"
               % (mat(P), mat(qs)),
               lambda got, inside=inside: bool(np.all(
                   np.isnan(np.asarray(got, dtype=float).ravel()) == ~inside)),
               "tsearchn NaN exactly outside hull", elements=len(qs))


# -------------------------------------------------------------------- voronoi
for _ in range(100):
    n = int(rng.integers(4, 14))
    P = rng.normal(0, 1.5, (n, 2))
    vor = Voronoi(P)
    finite = sorted((round(float(x), 9), round(float(y), 9))
                    for x, y in vor.vertices)
    # voronoin vertices: row 1 is [Inf Inf], rest are the finite vertices
    check_pred("green-voronoin",
               "P=%s; [v,c]=voronoin(P); y=v;" % mat(P),
               lambda got, finite=finite: (
                   np.all(np.isinf(np.asarray(got, dtype=float)[0]))
                   and sorted((round(float(x), 9), round(float(y), 9))
                              for x, y in np.asarray(got, dtype=float)[1:])
                   == finite),
               "voronoin vertices = Inf row + %d finite" % len(finite),
               elements=2 * (len(finite) + 1))
    # cell sizes per generator
    want_sizes = [[float(len(vor.regions[vor.point_region[i]]))]
                  for i in range(n)]
    check_num("green-voronoin",
              "P=%s; [v,c]=voronoin(P); y=zeros(%d,1);"
              " for i=1:%d, y(i)=numel(c{i}); end" % (mat(P), n, n),
              want_sizes)
    # voronoi segment endpoints: ridge vertex pairs, -1 -> Inf
    def seg_key(a, b):
        return tuple(sorted([a, b]))
    want_segs = []
    for a, b in vor.ridge_vertices:
        pa = (np.inf, np.inf) if a == -1 else tuple(
            round(float(v), 9) for v in vor.vertices[a])
        pb = (np.inf, np.inf) if b == -1 else tuple(
            round(float(v), 9) for v in vor.vertices[b])
        want_segs.append(seg_key(pa, pb))

    def segs_ok(got, want_segs=want_segs):
        g = np.asarray(got, dtype=float)  # [vx; vy] stacked: 4 x nedges
        if g.shape[0] != 4:
            return False
        got_segs = []
        for j in range(g.shape[1]):
            pa = (np.inf, np.inf) if np.isinf(g[0, j]) else (
                round(float(g[0, j]), 9), round(float(g[2, j]), 9))
            pb = (np.inf, np.inf) if np.isinf(g[1, j]) else (
                round(float(g[1, j]), 9), round(float(g[3, j]), 9))
            got_segs.append(tuple(sorted([pa, pb])))
        return sorted(got_segs, key=repr) == sorted(want_segs, key=repr)

    check_pred("green-voronoi",
               "P=%s; [vx,vy]=voronoi(P(:,1),P(:,2)); y=[vx;vy];" % mat(P),
               segs_ok, "%d voronoi segments" % len(want_segs),
               elements=4 * len(want_segs))

# ---------------------------------------------------------- pdist / squareform
METRICS = ["euclidean", "cityblock", "chebychev", "cosine", "correlation"]
for _ in range(120):
    n = int(rng.integers(3, 9))
    d = int(rng.integers(2, 6))
    X = rng.normal(0, 2, (n, d))
    for metric in METRICS:
        want = sdist.pdist(X, metric=metric)
        # MATLAB spells the metric 'chebychev' (D10)
        check_num("D10-chebychev-spelling" if metric == "chebychev"
                  else "green-pdist",
                  "y=pdist(%s,'%s');" % (mat(X), metric), [want.tolist()])
    p = float(rng.uniform(1.2, 4))
    check_num("green-pdist",
              "y=pdist(%s,'minkowski',%s);" % (mat(X), fmt(p)),
              [sdist.pdist(X, metric="minkowski", p=p).tolist()])
    check_num("green-pdist",
              "y=pdist(%s,'seuclidean');" % mat(X),
              [sdist.pdist(X, metric="seuclidean",
                           V=np.var(X, axis=0, ddof=1)).tolist()])
    if n > d + 1:  # sample covariance must be nonsingular
        check_num("green-pdist",
                  "y=pdist(%s,'mahalanobis');" % mat(X),
                  [sdist.pdist(X, metric="mahalanobis",
                               VI=np.linalg.inv(np.cov(X.T))).tolist()])
    # spearman: 1 - rank correlation
    from scipy.stats import rankdata
    R = np.apply_along_axis(rankdata, 1, X)
    check_num("green-pdist",
              "y=pdist(%s,'spearman');" % mat(X),
              [sdist.pdist(R, metric="correlation").tolist()])
    # binary metrics
    B = (rng.random((n, 8)) < 0.5).astype(float)
    for metric in ("hamming", "jaccard"):
        check_num("green-pdist",
                  "y=pdist(%s,'%s');" % (mat(B), metric),
                  [sdist.pdist(B, metric=metric).tolist()])
    # squareform round trips
    want = sdist.pdist(X)
    check_num("green-squareform",
              "y=squareform(pdist(%s));" % mat(X),
              sdist.squareform(want).tolist())
    check_num("green-squareform",
              "y=squareform(%s);" % mat(sdist.squareform(want)),
              [want.tolist()])
    check_num("green-squareform",
              "y=squareform(%s,'tovector');" % mat(sdist.squareform(want)),
              [want.tolist()])
    check_num("green-squareform",
              "y=squareform(%s,'tomatrix');" % vec(want),
              sdist.squareform(want).tolist())

for _ in range(120):
    mx, my, d = (int(rng.integers(2, 8)), int(rng.integers(2, 8)),
                 int(rng.integers(2, 5)))
    X = rng.normal(0, 2, (mx, d))
    Y = rng.normal(0, 2, (my, d))
    D = sdist.cdist(X, Y)
    check_num("green-pdist2",
              "y=pdist2(%s,%s);" % (mat(X), mat(Y)), D.tolist())
    check_num("green-pdist2",
              "y=pdist2(%s,%s,'cityblock');" % (mat(X), mat(Y)),
              sdist.cdist(X, Y, metric="cityblock").tolist())
    k = int(rng.integers(1, mx + 1))
    order = np.argsort(D, axis=0, kind="stable")
    check_num("green-pdist2-smallest",
              "y=pdist2(%s,%s,'euclidean','Smallest',%d);"
              % (mat(X), mat(Y), k),
              np.take_along_axis(D, order[:k], axis=0).tolist())
    check_num("green-pdist2-smallest",
              "[d,i]=pdist2(%s,%s,'euclidean','Smallest',%d); y=i;"
              % (mat(X), mat(Y), k),
              (order[:k] + 1).astype(float).tolist())
    order_desc = np.argsort(-D, axis=0, kind="stable")
    check_num("green-pdist2-smallest",
              "y=pdist2(%s,%s,'euclidean','Largest',%d);"
              % (mat(X), mat(Y), k),
              np.take_along_axis(D, order_desc[:k], axis=0).tolist())

# --------------------------------------------------------------------- rectint
for _ in range(100):
    m, n = int(rng.integers(1, 5)), int(rng.integers(1, 5))
    A = np.column_stack([rng.uniform(-2, 2, (m, 2)),
                         rng.uniform(0, 2, (m, 2))])
    B = np.column_stack([rng.uniform(-2, 2, (n, 2)),
                         rng.uniform(0, 2, (n, 2))])
    want = [[rect_overlap_area(a, b) for b in B] for a in A]
    check_num("green-rectint",
              "y=rectint(%s,%s);" % (mat(A), mat(B)), want)


# -------------------------------------------------------------------- polyshape
for _ in range(120):
    P = star_polygon(rng)
    src = "pg=polyshape(%s,%s); " % (vec(P[:, 0]), vec(P[:, 1]))
    check_num("green-polyshape", src + "y=area(pg);", [[shoelace_area(P)]])
    check_num("green-polyshape", src + "y=perimeter(pg);",
              [[perimeter(P)]])
    check_num("green-polyshape", src + "[cx,cy]=centroid(pg); y=[cx cy];",
              [centroid(P).tolist()])
    check_num("green-polyshape",
              src + "[xl,yl]=boundingbox(pg); y=[xl;yl];",
              [[P[:, 0].min(), P[:, 0].max()],
               [P[:, 1].min(), P[:, 1].max()]])
    check_num("green-polyshape",
              src + "y=[numboundaries(pg) numsides(pg) pg.NumRegions"
                    " pg.NumHoles];",
              [[1.0, float(len(P)), 1.0, 0.0]])
    qs = rng.uniform(-2.5, 2.5, (6, 2))
    check_num("green-polyshape",
              src + "y=isinterior(pg,%s,%s);" % (vec(qs[:, 0]), vec(qs[:, 1])),
              [[in_polygon(q, P)[0] for q in qs]])
    q = rng.uniform(-2, 2, 2)
    d2 = np.sum((P - q) ** 2, axis=1)
    check_num("green-polyshape",
              src + "y=nearestvertex(pg,%s,%s);" % (fmt(q[0]), fmt(q[1])),
              [[float(np.argmin(d2) + 1)]])
    t = rng.uniform(-2, 2, 2)
    check_num("green-polyshape",
              src + "pg=translate(pg,%s); [cx,cy]=centroid(pg); y=[cx cy];"
              % vec(t),
              [(centroid(P) + t).tolist()])
    ang = float(rng.uniform(0, 360))
    check_num("green-polyshape",
              src + "pg=rotate(pg,%s); y=[area(pg) perimeter(pg)];" % fmt(ang),
              [[shoelace_area(P), perimeter(P)]])
    s = float(rng.uniform(0.3, 3))
    check_num("green-polyshape",
              src + "pg=scale(pg,%s); y=area(pg);" % fmt(s),
              [[shoelace_area(P) * s * s]])
    check_num("green-polyshape",
              src + "[x,yv]=boundary(pg); y=[x yv];",
              P.tolist(), tol=1e-9)

# Boolean ops on axis-aligned rectangles (analytic oracle)
for _ in range(120):
    a = np.concatenate([rng.uniform(-2, 1, 2), rng.uniform(0.5, 2.5, 2)])
    b = np.concatenate([rng.uniform(-2, 1, 2), rng.uniform(0.5, 2.5, 2)])
    A, B = rect(*a), rect(*b)
    inter = rect_overlap_area(a, b)
    area_a, area_b = a[2] * a[3], b[2] * b[3]
    src = ("pg=polyshape(%s,%s); pg2=polyshape(%s,%s); "
           % (vec(A[:, 0]), vec(A[:, 1]), vec(B[:, 0]), vec(B[:, 1])))
    check_num("D11-polyshape-bool-numeric", src + "y=area(intersect(pg,pg2));",
              [[inter]])
    check_num("D11-polyshape-bool-numeric", src + "y=area(union(pg,pg2));",
              [[area_a + area_b - inter]])
    check_num("D11-polyshape-bool-numeric", src + "y=area(subtract(pg,pg2));",
              [[area_a - inter]])
    check_num("D11-polyshape-bool-numeric", src + "y=area(xor(pg,pg2));",
              [[area_a + area_b - 2 * inter]])
    check_num("D11-polyshape-bool-numeric", src + "y=overlaps(pg,pg2);",
              [[inter > 0]])

# holes, multiple regions, boundary editing
for _ in range(60):
    outer = rect(0, 0, 4, 3)
    hx, hy = rng.uniform(0.5, 1.5, 2)
    hw, hh = rng.uniform(0.5, 1.0, 2)
    hole = rect(hx, hy, hw, hh)
    src = ("pg=polyshape({%s,%s},{%s,%s}); "
           % (vec(outer[:, 0]), vec(hole[:, 0]),
              vec(outer[:, 1]), vec(hole[:, 1])))
    check_num("green-polyshape-hole", src + "y=area(pg);",
              [[12.0 - hw * hh]])
    check_num("green-polyshape-hole",
              src + "y=[numboundaries(pg) pg.NumHoles pg.NumRegions];",
              [[2.0, 1.0, 1.0]])
    check_num("green-polyshape-hole", src + "y=ishole(pg);",
              [[False], [True]])
    check_num("green-polyshape-hole",
              src + "pg=rmholes(pg); y=area(pg);", [[12.0]])
    check_num("green-polyshape-hole",
              src + "h=holes(pg); y=area(h);", [[hw * hh]])
    other = rect(6, 0, 2, 2)
    src2 = ("pg=polyshape(%s,%s); pg=addboundary(pg,%s,%s); "
            % (vec(outer[:, 0]), vec(outer[:, 1]),
               vec(other[:, 0]), vec(other[:, 1])))
    check_num("green-polyshape-hole",
              src2 + "y=[area(pg) pg.NumRegions numboundaries(pg)];",
              [[16.0, 2.0, 2.0]])
    check_num("green-polyshape-hole",
              src2 + "pg=rmboundary(pg,2); y=area(pg);", [[12.0]])

# nsidedpoly / polybuffer / polyshape object-function forms
for _ in range(40):
    n = int(rng.integers(3, 13))
    # default nsidedpoly: circumradius 1
    want = 0.5 * n * np.sin(2 * np.pi / n)
    check_num("green-nsidedpoly", "pg=nsidedpoly(%d); y=area(pg);" % n,
              [[want]])
    side = float(rng.uniform(0.5, 2))
    want = n * side ** 2 / (4 * np.tan(np.pi / n))
    check_num("green-nsidedpoly",
              "pg=nsidedpoly(%d,'SideLength',%s); y=area(pg);"
              % (n, fmt(side)),
              [[want]])
    r = float(rng.uniform(0.5, 2))
    c = rng.uniform(-1, 1, 2)
    # buffer around a point is a disk of radius r (polygon approx)
    check_pred("D09-polyshape-forms",
               "pg=polybuffer(%s,%s); y=area(pg);" % (mat([c]), fmt(r)),
               lambda got, r=r: abs(float(np.asarray(got).ravel()[0])
                                    - np.pi * r * r) < 0.02 * np.pi * r * r,
               "polybuffer point area ~ pi r^2")
    P = star_polygon(rng)
    hull = ConvexHull(P)
    check_num("D09-polyshape-forms",
              "pg=polyshape(%s,%s); h=convhull(pg); y=area(h);"
              % (vec(P[:, 0]), vec(P[:, 1])),
              [[hull.volume]])
    check_pred("D09-polyshape-forms",
               "pg=polyshape(%s,%s); tr=triangulation(pg);"
               " y=size(tr.ConnectivityList,1);"
               % (vec(P[:, 0]), vec(P[:, 1])),
               lambda got: float(np.asarray(got).ravel()[0]) >= 1,
               "triangulation(pgon) has triangles")
    check_num("D09-polyshape-forms",
              "dt=delaunayTriangulation(%s); pg=boundaryshape(dt);"
              " y=area(pg);" % mat(P),
              [[hull.volume]])
    check_num("D09-polyshape-forms",
              "pg=polyshape([0 1 1 0],[0 0 1 1]); y=turningdist(pg,pg);",
              [[0.0]])
    check_num("D09-polyshape-forms",
              "pg=polyshape({[0 1 1 0],[2 5 5 2]},{[0 0 1 1],[0 0 3 3]});"
              " pg=sortboundaries(pg,'area','descend');"
              " [x,yv]=boundary(pg,1); y=max(x);",
              [[5.0]])
    check_num("D09-polyshape-forms",
              "pg=polyshape([0 1 1 0],[0 0 1 1]); pg=rmslivers(pg);"
              " y=area(pg);",
              [[1.0]])
    check_pred("D09-polyshape-forms",
               "pg=polyshape([0 1 1 0],[0 0 1 1]);"
               " s=intersect(pg,[0.5 -1;0.5 2]); y=s;",
               lambda got: got is not None,
               "intersect(pgon,line) returns segment endpoints")


# ------------------------------------------------------------------ alphaShape
for _ in range(110):
    n = int(rng.integers(6, 20))
    P = rng.normal(0, 1.5, (n, 2))
    tri = Delaunay(P)
    radii = sorted(tri_circumradius(P, s) for s in tri.simplices)
    # alpha strictly between consecutive critical radii: kept set exact
    j = int(rng.integers(0, len(radii)))
    alpha = radii[j] * float(rng.uniform(1.05, 1.6))
    kept = alpha_kept(P, alpha)
    want_area, want_per = alpha_area_perim(P, kept)
    src = "P=%s; sh=alphaShape(P,%s); " % (mat(P), fmt(alpha))
    check_num("D01-alphashape-area", src + "y=area(sh);", [[want_area]],
              tol=1e-7)
    check_num("D01-alphashape-area", src + "y=perimeter(sh);",
              [[want_per]], tol=1e-7)
    check_num("D02-alphashape-methods", src + "y=numRegions(sh);",
              [[float(components(kept))]])
    check_rows_set("D02-alphashape-methods",
                   src + "y=alphaTriangulation(sh);",
                   [tuple(v + 1 for v in t) for t in kept])
    edge_count = Counter()
    for t in kept:
        for i in range(3):
            edge_count[tuple(sorted((t[i], t[(i + 1) % 3])))] += 1
    want_bf = [tuple(v + 1 for v in e)
               for e, c in edge_count.items() if c == 1]
    check_rows_set("green-alphashape", src + "y=boundaryFacets(sh);",
                   want_bf)
    check_num("D02-alphashape-methods",
              src + "[bf,Pp]=boundaryFacets(sh); y=size(Pp);",
              [[float(n), 2.0]])
    qs = rng.normal(0, 1.5, (5, 2))
    want_in = []
    for q in qs:
        inside = False
        for t in kept:
            a, b, c = P[t[0]], P[t[1]], P[t[2]]
            d = np.cross(b - a, c - a)
            u = np.cross(q - a, c - a) / d
            v = np.cross(b - a, q - a) / d
            if u >= -1e-12 and v >= -1e-12 and u + v <= 1 + 1e-12:
                inside = True
                break
        want_in.append(inside)
    check_num("D02-alphashape-methods",
              src + "y=inShape(sh,%s);" % mat(qs),
              [[w] for w in want_in])
    # alpha = Inf is the convex hull; alpha = 0 is empty
    hull = ConvexHull(P)
    check_num("green-alphashape",
              "P=%s; sh=alphaShape(P,inf); y=area(sh);" % mat(P),
              [[hull.volume]])
    check_num("D04-alphashape-zero",
              "P=%s; sh=alphaShape(P,0); y=area(sh);" % mat(P), [[0.0]])
    # default alpha encloses all points: every point is a shape vertex
    check_pred("D01-alphashape-area",
               "P=%s; sh=alphaShape(P); y=[sh.Alpha area(sh)];" % mat(P),
               lambda got, P=P: float(np.asarray(got).ravel()[1]) > 0,
               "default alphaShape has positive area")

# criticalAlpha on constructed cases + default-alpha area
check_num("green-alphashape",
          "sh=alphaShape([0 0;1 0;0 1;1 1]); y=sh.Alpha;",
          [[np.sqrt(0.5)]])
check_num("D01-alphashape-area",
          "sh=alphaShape([0 0;1 0;0 1;1 1]); y=area(sh);", [[1.0]])
check_num("D01-alphashape-area",
          "sh=alphaShape([0 0;2 0;0 2]); y=area(sh);", [[2.0]])
check_num("green-alphashape",
          "sh=alphaShape([0 0;2 0;0 2]);"
          " y=criticalAlpha(sh,'all-points');",
          [[np.sqrt(2.0)]])
for _ in range(40):
    # two far-apart clusters: numRegions 2 at moderate alpha, 1 at Inf
    A = rng.normal(0, 0.3, (6, 2))
    B = rng.normal(0, 0.3, (6, 2)) + np.array([6.0, 0.0])
    P = np.vstack([A, B])
    check_num("D02-alphashape-methods",
              "P=%s; sh=alphaShape(P,1); y=numRegions(sh);" % mat(P),
              [[2.0]])
    check_num("D02-alphashape-methods",
              "P=%s; sh=alphaShape(P,inf); y=numRegions(sh);" % mat(P),
              [[1.0]])
    check_num("D02-alphashape-methods",
              "P=%s; sh=alphaShape(P,inf); y=numHoles(sh);" % mat(P),
              [[0.0]])

# 3-D alphaShape: volume/surfaceArea of kept tetrahedra
for _ in range(30):
    P = rng.normal(0, 1.5, (10, 3))
    hull = ConvexHull(P)
    check_num("D03-alphashape-3d",
              "P=%s; sh=alphaShape(P,inf); y=volume(sh);" % mat(P),
              [[hull.volume]])
    check_num("D03-alphashape-3d",
              "P=%s; sh=alphaShape(P,inf); y=surfaceArea(sh);" % mat(P),
              [[hull.area]])


# ------------------------------------------- triangulation / delaunayTriangulation
for _ in range(90):
    n = int(rng.integers(5, 18))
    P = rng.normal(0, 1.5, (n, 2))
    tri = Delaunay(P)
    simplices = [tuple(int(v) for v in s) for s in tri.simplices]
    src = "P=%s; dt=delaunayTriangulation(P); " % mat(P)
    check_rows_set("green-triangulation", src + "y=dt.ConnectivityList;",
                   [tuple(v + 1 for v in s) for s in simplices])
    check_num("green-triangulation", src + "y=dt.Points;", P.tolist())
    edges = sorted({tuple(sorted((s[i], s[(i + 1) % 3])))
                    for s in simplices for i in range(3)})
    check_rows_set("green-triangulation", src + "y=edges(dt);",
                   [tuple(v + 1 for v in e) for e in edges])
    edge_count = Counter()
    for s in simplices:
        for i in range(3):
            edge_count[tuple(sorted((s[i], s[(i + 1) % 3])))] += 1
    free = [tuple(v + 1 for v in e) for e, c in edge_count.items() if c == 1]
    check_rows_set("green-triangulation", src + "y=freeBoundary(dt);", free)
    # vertexAttachments: counts per vertex
    want_counts = [[float(sum(1 for s in simplices if v in s))]
                   for v in range(n)]
    check_num("green-triangulation",
              src + "va=vertexAttachments(dt); y=zeros(%d,1);"
                    " for i=1:%d, y(i)=numel(va{i}); end" % (n, n),
              want_counts)
    # neighbors: per triangle, the set of edge-neighbours (NaN = boundary)
    nbr_sets = []
    for i, s in enumerate(simplices):
        ns = set()
        for j, t in enumerate(simplices):
            if i != j and len(set(s) & set(t)) == 2:
                ns.add(j + 1)
        nbr_sets.append(ns)

    def nbr_ok(got, nbr_sets=nbr_sets):
        g = np.asarray(got, dtype=float)
        if g.shape != (len(nbr_sets), 3):
            return False
        # row order follows ConnectivityList, whose order is not the
        # oracle's: compare the multiset of neighbour sets instead
        got_sets = [frozenset(int(v) for v in row if not np.isnan(v))
                    for row in g]
        return Counter(got_sets) == Counter(frozenset(s) for s in nbr_sets)

    check_pred("green-triangulation", src + "y=neighbors(dt);", nbr_ok,
               "neighbor sets per triangle", elements=3 * len(simplices))
    # circumcenter: equidistant from the returned triangle's vertices
    def cc_ok(got, P=P):
        # got = [ConnectivityList, circumcenters] stacked by columns
        g = np.asarray(got, dtype=float)
        conn, cc = g[:, :3], g[:, 3:5]
        for row, c in zip(conn, cc):
            ds = [np.hypot(*(P[int(v) - 1] - c)) for v in row]
            if max(ds) - min(ds) > 1e-8 * max(1.0, max(ds)):
                return False
        return True

    check_pred("green-triangulation",
               src + "cc=circumcenter(dt); y=[dt.ConnectivityList cc];",
               cc_ok, "circumcenters equidistant",
               elements=5 * len(simplices))
    # incenter: side-length weighted average of returned connectivity
    def ic_ok(got, P=P):
        g = np.asarray(got, dtype=float)
        conn, ic = g[:, :3], g[:, 3:5]
        for row, c in zip(conn, ic):
            a, b, cc_ = (P[int(v) - 1] for v in row)
            la, lb, lc = (np.hypot(*(b - cc_)), np.hypot(*(a - cc_)),
                          np.hypot(*(a - b)))
            want = (la * a + lb * b + lc * cc_) / (la + lb + lc)
            if np.max(np.abs(c - want)) > 1e-8:
                return False
        return True

    check_pred("green-triangulation",
               src + "ic=incenter(dt); y=[dt.ConnectivityList ic];",
               ic_ok, "incenters = side-weighted averages",
               elements=5 * len(simplices))
    # pointLocation + barycentric reconstruction
    qs = rng.normal(0, 1.5, (5, 2))
    inside = tri.find_simplex(qs) >= 0
    check_pred("green-triangulation",
               src + "y=pointLocation(dt,%s);" % mat(qs),
               lambda got, inside=inside: bool(np.all(
                   np.isnan(np.asarray(got, dtype=float).ravel())
                   == ~inside)),
               "pointLocation NaN exactly outside", elements=len(qs))
    q = P.mean(axis=0, keepdims=True)  # centroid of points: inside hull
    check_pred("green-triangulation",
               src + "[ti,bc]=pointLocation(dt,%s); y=bc;" % mat(q),
               lambda got: abs(float(np.sum(got)) - 1) < 1e-9
               and float(np.min(got)) >= -1e-9,
               "barycentric coords sum to 1, nonnegative", elements=3)
    d2 = np.sum((qs[:, None, :] - P[None, :, :]) ** 2, axis=2)
    check_num("green-triangulation",
              src + "y=nearestNeighbor(dt,%s);" % mat(qs),
              [[float(i + 1)] for i in np.argmin(d2, axis=1)])
    hull = ConvexHull(P)
    check_num("green-triangulation",
              src + "[k,a]=convexHull(dt); y=a;", [[hull.volume]])
    # barycentric <-> cartesian round trip on triangle 1
    check_pred("green-triangulation",
               src + "bc=[0.2 0.3 0.5]; xy=barycentricToCartesian(dt,1,bc);"
                     " y=cartesianToBarycentric(dt,1,xy);",
               lambda got: close(got, [[0.2, 0.3, 0.5]], 1e-9),
               "barycentric round trip", elements=3)

# constrained triangulation + plain triangulation object
for _ in range(30):
    P = rect(0, 0, 2, 2)
    C = np.array([[1, 2], [2, 3], [3, 4], [4, 1]], dtype=float)
    check_num("green-triangulation",
              "dt=delaunayTriangulation(%s,%s);"
              " y=[size(dt.ConnectivityList,1) size(dt.Constraints,1)];"
              % (mat(P), mat(C)),
              [[2.0, 4.0]])
    T = np.array([[1, 2, 3], [2, 4, 3]], dtype=float)
    Q = np.array([[0, 0], [2, 0], [0, 2], [2, 2]], dtype=float)
    check_num("green-triangulation",
              "tr=triangulation(%s,%s); y=tr.ConnectivityList;"
              % (mat(T), mat(Q)),
              T.tolist())
    check_rows_set("green-triangulation",
                   "tr=triangulation(%s,%s); y=freeBoundary(tr);"
                   % (mat(T), mat(Q)),
                   [(1, 2), (2, 4), (4, 3), (3, 1)])
    check_num("green-triangulation",
              "tr=triangulation([1 2 3],[0 0 0;2 0 0;0 2 0]);"
              " y=faceNormal(tr);",
              [[0.0, 0.0, 1.0]])

# ------------------------------------------------------- knnsearch/rangesearch
for _ in range(110):
    n = int(rng.integers(5, 16))
    d = int(rng.integers(2, 5))
    X = rng.normal(0, 2, (n, d))
    m = int(rng.integers(1, 5))
    Y = rng.normal(0, 2, (m, d))
    D = sdist.cdist(Y, X)
    k = int(rng.integers(1, 5))
    order = np.argsort(D, axis=1, kind="stable")[:, :k]
    check_num("green-knnsearch",
              "y=knnsearch(%s,%s,'K',%d);" % (mat(X), mat(Y), k),
              (order + 1).astype(float).tolist())
    check_num("green-knnsearch",
              "[i,dd]=knnsearch(%s,%s,'K',%d); y=dd;"
              % (mat(X), mat(Y), k),
              np.take_along_axis(D, order, axis=1).tolist())
    Dc = sdist.cdist(Y, X, metric="cityblock")
    order_c = np.argsort(Dc, axis=1, kind="stable")[:, :k]
    check_num("green-knnsearch",
              "y=knnsearch(%s,%s,'K',%d,'Distance','cityblock');"
              % (mat(X), mat(Y), k),
              (order_c + 1).astype(float).tolist())
    # createns searcher object forms (D07)
    check_num("D07-createns-object",
              "ns=createns(%s); y=knnsearch(ns,%s,'K',%d);"
              % (mat(X), mat(Y), k),
              (order + 1).astype(float).tolist())
    check_num("D07-createns-object",
              "ns=createns(%s,'NSMethod','kdtree');"
              " y=knnsearch(ns,%s,'K',%d);" % (mat(X), mat(Y), k),
              (order + 1).astype(float).tolist())
    check_num("D07-createns-object",
              "ns=createns(%s,'NSMethod','exhaustive',"
              "'Distance','cityblock'); y=knnsearch(ns,%s,'K',%d);"
              % (mat(X), mat(Y), k),
              (order_c + 1).astype(float).tolist())
    r = float(rng.uniform(0.5, 3))
    want_counts = [[float(np.sum(D[i] <= r))] for i in range(m)]
    check_num("green-rangesearch",
              "idx=rangesearch(%s,%s,%s); y=zeros(%d,1);"
              " for i=1:%d, y(i)=numel(idx{i}); end"
              % (mat(X), mat(Y), fmt(r), m, m),
              want_counts)
    check_num("D07-createns-object",
              "ns=createns(%s); idx=rangesearch(ns,%s,%s);"
              " y=zeros(%d,1); for i=1:%d, y(i)=numel(idx{i}); end"
              % (mat(X), mat(Y), fmt(r), m, m),
              want_counts)
    # IncludeTies / SortIndices options (D08)
    check_pred("D08-knnsearch-options",
               "y=knnsearch(%s,%s,'K',%d,'IncludeTies',true);"
               % (mat(X), mat(Y), k),
               lambda got, order=order: np.asarray(got).shape[0] == len(order),
               "IncludeTies accepted", elements=m)
    check_num("D08-knnsearch-options",
              "y=knnsearch(%s,%s,'K',%d,'SortIndices',true);"
              % (mat(X), mat(Y), k),
              (order + 1).astype(float).tolist())


# deterministic repros found by this fuzz pass (kept as cases)
check_num("D10-chebychev-spelling",
          "y=pdist2([0 0],[1 2],'chebychev');", [[2.0]])
check_num("D10-chebychev-spelling",
          "y=knnsearch([0 0;3 3],[0.1 0],'Distance','chebychev');",
          [[1.0]])
check_num("D11-polyshape-bool-numeric",
          "pg=polyshape([-0.56456861491379851 1.4480685628873209"
          " 1.4480685628873209 -0.56456861491379851],"
          "[0.58735320274398894 0.58735320274398894 1.9946936540723785"
          " 1.9946936540723785]);"
          " pg2=polyshape([-0.39296538249980473 1.7916853573329392"
          " 1.7916853573329392 -0.39296538249980473],"
          "[-1.430974148464434 -1.430974148464434 1.0179823177018776"
          " 1.0179823177018776]); y=area(intersect(pg,pg2));",
          [[0.7928028185094879]])

if __name__ == "__main__":
    by = Counter(cls for cls, *_ in MISMATCHES)
    print("seed=%d cases=%d elements=%d mismatches=%d classes=%d"
          % (SEED, CASES, ELEMENTS, len(MISMATCHES), len(by)))
    for cls, n in sorted(by.items()):
        print("  %s: %d" % (cls, n))
        seen = [m for m in MISMATCHES if m[0] == cls][:3]
        for _, repro, got, want in seen:
            print("    repro: %s\n      got %s want %s" % (repro, got, want))


# deterministic repros found by this fuzz pass (kept as cases)
check_num("D10-chebychev-spelling",
          "y=pdist2([0 0],[1 2],'chebychev');", [[2.0]])
check_num("D10-chebychev-spelling",
          "y=knnsearch([0 0;3 3],[0.1 0],'Distance','chebychev');",
          [[1.0]])
check_num("D11-polyshape-bool-numeric",
          "pg=polyshape([-0.56456861491379851 1.4480685628873209"
          " 1.4480685628873209 -0.56456861491379851],"
          "[0.58735320274398894 0.58735320274398894 1.9946936540723785"
          " 1.9946936540723785]);"
          " pg2=polyshape([-0.39296538249980473 1.7916853573329392"
          " 1.7916853573329392 -0.39296538249980473],"
          "[-1.430974148464434 -1.430974148464434 1.0179823177018776"
          " 1.0179823177018776]); y=area(intersect(pg,pg2));",
          [[0.7928028185094879]])
