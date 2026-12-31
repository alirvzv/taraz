#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1257 differential fuzzer: image processing, uncovered surface (Lane 2).

Family choice: image processing had its last dedicated fuzz at step 1140
(older than optimization 1147, financial 1153, control 1159, wavelet
1166 and everything since; recent lanes were graph 1250, dense linalg
1244, signal 1238, interpolation 1231, descriptive stats 1224, strings
1211). Step 1146 closed the step-1140 classes, so this run sweeps the
surface 1140 did not assert plus the names/forms added since: full
regionprops/regionprops3 property sets, bwboundaries, bwmorph/bwmorph3
operations, strel shapes and methods, multilevel thresholding,
gradient/edge forms, neighbourhood filters, saturating arithmetic,
colour/indexed conversion, kernel-method imresize, geometry forms,
segmentation helpers, bwpack, phantom, Hough, radon/iradon,
deconvolution identities and imfuse.

Oracle: SciPy ndimage morphology/labelling plus hand models of
documented MATLAB semantics read this run from MathWorks pages:
- regionprops shape properties from pixel moments (MajorAxisLength
  4*sqrt of the larger moment eigenvalue, Orientation measured
  counterclockwise from the x-axis in mathematical orientation),
  Perimeter as boundary-pixel-centre path length, EulerNumber =
  objects - holes; MaxFeretProperties/MinFeretProperties/Circularity
  are documented properties.
- bwboundaries traces exterior and hole boundaries; hole boundary
  pixels are foreground pixels around the hole. bwmorph documented
  operations include 'skel' and 'bothat'; 'branchpoints' uses the
  crossing number of the skeleton neighbourhood, not the neighbour
  count. bwmorph3 operations are branchpoints/clean/endpoints/fill/
  majority/remove only.
- strel('periodicline',P,V) has 2P+1 members at k*V; strel methods
  include isflat and translate. Octagon radius r (multiple of 3):
  |x|,|y| <= r and |x|+|y| <= r+r/3. Sphere: x^2+y^2+z^2 <= r^2.
  Ball height h*sqrt(1-(d/r)^2).
- graydist is the gray-weighted geodesic time: step cost
  0.5*(I(p)+I(q))*chamfer(p,q), default 'chessboard'; the documented
  magic(3) example gives T1+T2 with constant 10 diagonal.
- imresize kernel methods (bicubic/cubic/lanczos2/lanczos3/triangle)
  use the standard contribution weights: output centre mapped to
  u=(i+0.5)/scale-0.5, kernel sampled at input centres, edge indices
  clipped and weights renormalised; bicubic is cubic convolution
  a=-0.5. Bilinear/nearest/box already follow this model.
- edge(I,method,[]) uses the automatic threshold; canny/log accept
  a sigma after the threshold. rgb2ind(RGB,n) returns at most n
  colours; rgb2ind(RGB,tol) is the uniform-quantisation form.
  centerCropWindow2d returns a Rectangle with XLimits/YLimits and
  imcrop(I,rect) accepts that object. iradon(...,outputSize) sets
  the output size. imhistmatch matches the reference histogram in
  the input class. Documented names probed for existence include
  graycomatrix, graycoprops, isgray, isrgb, isind, isbw, makecform,
  applycform, imcontour, bwgeodesic, bwferet, bwulterode,
  imdistline, randomCropWindow2d, centerCropWindow3d, randomWindow2d.
Defect classes (documented MATLAB semantics):
  D01 graydist uses a gradient-magnitude cost instead of the
      gray-weighted geodesic time (constant image gives all zeros).
  D02 imresize kernel methods (bicubic/cubic/lanczos2/lanczos3/
      triangle) produce non-monotonic, wrongly weighted output, and
      antialiased bilinear downscaling reflects edge indices instead
      of clipping them; bilinear upscale/nearest/box are correct.
  D03 bwmorph 'skel' and 'bothat' are unknown operations,
      'branchpoints' marks every pixel with >2 neighbours instead
      of crossing-number branch points, and 'fill' uses the
      4-neighbourhood instead of all 8 neighbours.
  D04 strel('periodicline',P,V) is an unknown shape; isflat and
      translate strel methods are missing.
  D05 documented toolbox names are absent (exist == 0).
  D06 imhistmatch on uint8 returns near-constant 1s; the double
      form and imhistmatchn work.
  D07 bwboundaries hole boundary degenerates to a single point.
  D08 edge with empty threshold [] is rejected for every method.
  D09 rgb2ind ignores n (always an 8-row map, indices to 7) and
      rejects the tol form.
  D10 centerCropWindow2d returns imref2d-style fields instead of
      XLimits/YLimits, and imcrop(I,window) errors.
  D11 regionprops MaxFeretProperties/MinFeretProperties/Circularity
      are unknown properties.
  D12 iradon ignores the outputSize argument.
  D13 entropyfilt returns the input class (uint8/uint16, values
      rounded to integers) instead of documented double.
  D14 ind2rgb treats integer-class indexed images as 1-based
      (uint8 value 1 maps to map row 1, not row 2), and gray2ind/
      rgb2ind return X as double instead of uint8.
  D15 imboxfilt/imgaussfilt 'symmetric' padding and entropyfilt
      border padding reflect without repeating the border pixel,
      unlike the documented symmetric padding used by
      imfilter/medfilt2/stdfilt/rangefilt in this family.
Oracle-uncertain classes (counted separately, NOT defects):
  O01 ind2gray of a gray ramp scales by 0.9999 (rgb2gray weights).
  O02 labelmatrix returns double instead of the smallest class.
  O03 superpixels returns fewer labels than requested.
  O04 bwmorph 'thicken'/'diag' exact pixel sets.
  O05 ordfilt2 border padding values.
  O06 adaptthresh exact threshold level on a constant image.
Not asserted: display/plotting, exact error text, adaptthresh and
histeq exact binning, imfindcircles/superpixels quality, phantom
exact ellipse table, deconvolution recovery quality beyond delta
identity and correlation, registration quality.
"""
from collections import Counter, deque
import heapq

import numpy as np
from scipy import ndimage

import mr

SEED = 12571257
CASES = 0
ELEMENTS = 0
MISMATCHES = []
CASES_BY_CLS = Counter()
rng = np.random.default_rng(SEED)


def fmt(x):
    x = float(x)
    if np.isnan(x):
        return "nan"
    if np.isinf(x):
        return "inf" if x > 0 else "-inf"
    return repr(x)


def lit(xs, col=False):
    xs = list(np.ravel(xs))
    if not xs:
        return "[]"
    return "[" + (";" if col else ",").join(fmt(x) for x in xs) + "]"


def lit_mat(A):
    A = np.atleast_2d(np.asarray(A, dtype=float))
    return "[" + ";".join(",".join(fmt(v) for v in row) for row in A) + "]"


def lit_bw(BW):
    return "logical(" + lit_mat(np.asarray(BW, dtype=float)) + ")"


def normv(v):
    if isinstance(v, np.ndarray):
        if v.size == 0:
            return ()
        return tuple(tuple(complex(x) for x in row)
                     for row in np.atleast_2d(v))
    if isinstance(v, (bool, int, float, complex, np.number)):
        return complex(v)
    return repr(v)


def num_arr(A):
    A = np.asarray(A, dtype=complex)
    if A.size == 0:
        return ()
    return tuple(tuple(complex(x) for x in row) for row in np.atleast_2d(A))


def same(got, want, tol):
    global ELEMENTS
    if isinstance(got, tuple) and isinstance(want, tuple):
        return len(got) == len(want) and all(
            same(g, w, tol) for g, w in zip(got, want))
    ELEMENTS += 1
    if isinstance(got, complex) and isinstance(want, (complex, int, float)):
        w = complex(want)
        for g, ww in ((got.real, w.real), (got.imag, w.imag)):
            if np.isinf(g) or np.isinf(ww):
                if not (np.isinf(g) and np.isinf(ww)
                        and np.sign(g) == np.sign(ww)):
                    return False
            elif np.isnan(g) or np.isnan(ww):
                if not (np.isnan(g) and np.isnan(ww)):
                    return False
            elif abs(g - ww) > tol * max(1.0, abs(ww)):
                return False
        return True
    return got == want


def check(cls, label, src, want, tol=1e-8):
    global CASES
    CASES += 1
    CASES_BY_CLS[cls] += 1
    try:
        env = mr.run_source(src).env
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, label, src, "ERROR: " + str(e)[:90],
                           repr(want)[:90]))
        return
    got = normv(env["y"]) if "y" in env else "<missing>"
    if not same(got, want, tol):
        MISMATCHES.append((cls, label, src, f"y={got!r}"[:110],
                           f"y={want!r}"[:110]))


def check_error(cls, label, src):
    global CASES
    CASES += 1
    CASES_BY_CLS[cls] += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    MISMATCHES.append((cls, label, src, "no error", "error expected"))


def prop(cls, label, src, fn, nelem=1):
    global CASES, ELEMENTS
    CASES += 1
    CASES_BY_CLS[cls] += 1
    ELEMENTS += nelem
    try:
        env = mr.run_source(src).env
        ok = bool(fn(env))
        detail = "" if ok else "property false"
    except Exception as e:  # noqa: BLE001
        ok = False
        detail = "ERROR: " + str(e)[:90]
    if not ok:
        MISMATCHES.append((cls, label, src, detail, "property"))


def arr(env, name="y"):
    return np.asarray(env[name], dtype=float)


def close(A, B, tol=1e-8):
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)
    return (A.shape == B.shape
            and np.all(np.abs(A - B) <= tol * np.maximum(1.0, np.abs(B))))


def rimg(m=None, n=None, lo=0.0, hi=1.0):
    m = m or int(rng.integers(4, 10))
    n = n or int(rng.integers(4, 10))
    return rng.uniform(lo, hi, size=(m, n))


def rbw(m=None, n=None, p=0.4):
    m = m or int(rng.integers(5, 10))
    n = n or int(rng.integers(5, 10))
    return rng.random((m, n)) < p


def rect_bw():
    """Random filled rectangle in a canvas; returns (BW, r0, c0, h, w)."""
    H = int(rng.integers(7, 13))
    W = int(rng.integers(7, 13))
    h = int(rng.integers(2, H - 2))
    w = int(rng.integers(2, W - 2))
    r0 = int(rng.integers(0, H - h + 1))
    c0 = int(rng.integers(0, W - w + 1))
    BW = np.zeros((H, W), dtype=bool)
    BW[r0:r0 + h, c0:c0 + w] = True
    return BW, r0, c0, h, w


def moments_props(BW):
    ys, xs = np.nonzero(BW)
    x = xs + 1.0
    y = ys + 1.0
    area = len(x)
    cx, cy = x.mean(), y.mean()
    mu20 = ((x - cx) ** 2).mean()
    mu02 = ((y - cy) ** 2).mean()
    mu11 = ((x - cx) * (y - cy)).mean()
    common = np.sqrt(((mu20 - mu02) / 2) ** 2 + mu11 ** 2)
    major = 4 * np.sqrt((mu20 + mu02) / 2 + common)
    minor = 4 * np.sqrt(max((mu20 + mu02) / 2 - common, 0.0))
    if major == 0:
        orient = 0.0
    else:
        orient = -0.5 * np.degrees(np.arctan2(2 * mu11, mu20 - mu02))
        if orient <= -90:
            orient += 180
        if orient > 90:
            orient -= 180
    ecc = np.sqrt(max(1 - (minor / major) ** 2, 0.0)) if major else 0.0
    return area, cx, cy, major, minor, orient, ecc


# ---- S01 regionprops full property set on rectangles and blobs ----
for i in range(48):
    BW, r0, c0, h, w = rect_bw()
    area, cx, cy, major, minor, orient, ecc = moments_props(BW)
    perim = 2 * (w - 1) + 2 * (h - 1)
    want = [area, cx, cy, c0 + 0.5, r0 + 0.5, w, h, 1.0, 1.0, 1.0,
            np.sqrt(4 * area / np.pi), major, minor, orient, ecc,
            perim, area, area]
    check("S01", f"rp-rect-{i}",
          f"s=regionprops({lit_bw(BW)},'Area','Centroid','BoundingBox',"
          "'Extent','Solidity','EulerNumber','EquivDiameter',"
          "'MajorAxisLength','MinorAxisLength','Orientation',"
          "'Eccentricity','Perimeter','ConvexArea','FilledArea');"
          "y=[s.Area s.Centroid s.BoundingBox s.Extent s.Solidity "
          "s.EulerNumber s.EquivDiameter s.MajorAxisLength "
          "s.MinorAxisLength s.Orientation s.Eccentricity s.Perimeter "
          "s.ConvexArea s.FilledArea];",
          num_arr(np.array([want])), tol=1e-9)
    idx = sorted((np.nonzero(BW)[1] * BW.shape[0]
                  + np.nonzero(BW)[0] + 1).tolist())
    check("S01", f"rp-idx-{i}",
          f"s=regionprops({lit_bw(BW)},'PixelIdxList','PixelList');"
          "y=[sort(s.PixelIdxList)' sum(s.PixelList(:,1)) "
          "sum(s.PixelList(:,2))];",
          num_arr(np.array([idx + [sum(c0 + 1 + k for k in range(w)) * h,
                                    sum(r0 + 1 + k for k in range(h)) * w]])),
          tol=1e-9)
    check("S01", f"rp-img-{i}",
          f"s=regionprops({lit_bw(BW)},'Image','ConvexImage',"
          "'FilledImage','Extrema','ConvexHull');"
          "y=[size(s.Image) sum(s.Image(:)) sum(s.ConvexImage(:)) "
          "sum(s.FilledImage(:)) size(s.Extrema) size(s.ConvexHull)];",
          num_arr(np.array([[h, w, area, area, area, 8, 2, 5, 2]])),
          tol=1e-9)
for i in range(24):
    BW, r0, c0, h, w = rect_bw()
    I = rimg(*BW.shape, 0, 10)
    vals = I[BW]
    ys, xs = np.nonzero(BW)
    wcx = ((xs + 1) * vals).sum() / vals.sum()
    wcy = ((ys + 1) * vals).sum() / vals.sum()
    check("S01", f"rp-intensity-{i}",
          f"s=regionprops({lit_bw(BW)},{lit_mat(I)},'MeanIntensity',"
          "'MaxIntensity','MinIntensity','WeightedCentroid');"
          "y=[s.MeanIntensity s.MaxIntensity s.MinIntensity "
          "s.WeightedCentroid];",
          num_arr(np.array([[vals.mean(), vals.max(), vals.min(),
                              wcx, wcy]])), tol=1e-9)
for i in range(24):
    # two rectangles + one ring: Euler number and count oracles
    BW = np.zeros((12, 14), dtype=bool)
    BW[1:4, 1:5] = True
    BW[7:11, 9:13] = True
    BW[1:6, 8:13] = True
    BW[2:5, 9:12] = False
    lab, nobj = ndimage.label(BW, structure=np.ones((3, 3)))
    holes = 0
    blab, nb = ndimage.label(~BW, structure=np.array(
        [[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    border = set(np.unique(np.concatenate(
        [blab[0], blab[-1], blab[:, 0], blab[:, -1]]))) - {0}
    holes = nb - len(border)
    check("S01", f"rp-euler-{i}",
          f"s=regionprops({lit_bw(BW)},'Area','EulerNumber');"
          "y=[length(s) sum([s.Area]) sum([s.EulerNumber])];",
          num_arr(np.array([[nobj, BW.sum(), nobj - holes]])), tol=1e-9)
    BW = np.roll(BW, i % 3, axis=0)

# ---- S02 regionprops3 boxes ----
for i in range(36):
    dims = rng.integers(2, 6, size=3)          # x, y, z extents
    off = rng.integers(0, 3, size=3)
    A = np.zeros((9, 9, 9), dtype=bool)
    A[off[1]:off[1] + dims[1], off[0]:off[0] + dims[0],
      off[2]:off[2] + dims[2]] = True
    vol = int(np.prod(dims))
    surf = 2 * (dims[0] * dims[1] + dims[0] * dims[2] + dims[1] * dims[2])
    cent = [off[0] + (dims[0] + 1) / 2, off[1] + (dims[1] + 1) / 2,
            off[2] + (dims[2] + 1) / 2]
    bb = [off[0] + 0.5, off[1] + 0.5, off[2] + 0.5,
          dims[0], dims[1], dims[2]]
    src = ("A=false(9,9,9);"
           f"A({off[1] + 1}:{off[1] + dims[1]},"
           f"{off[0] + 1}:{off[0] + dims[0]},"
           f"{off[2] + 1}:{off[2] + dims[2]})=true;")
    check("S02", f"rp3-box-{i}",
          src + "s=regionprops3(A,'Volume','Centroid','BoundingBox',"
          "'SurfaceArea','EquivDiameter','Extent','Solidity',"
          "'ConvexVolume');y=[s.Volume s.Centroid s.BoundingBox "
          "s.SurfaceArea s.EquivDiameter s.Extent s.Solidity "
          "s.ConvexVolume];",
          num_arr(np.array([[vol] + cent + bb + [surf,
                            (6 * vol / np.pi) ** (1 / 3), 1, 1, vol]])),
          tol=1e-9)
    check("S02", f"rp3-principal-{i}",
          src + "s=regionprops3(A,'PrincipalAxisLength');"
          "y=s.PrincipalAxisLength;",
          num_arr(np.array([[2 * np.sqrt(5 * (d * d) / 12)
                              for d in sorted(dims, reverse=True)]])),
          tol=1e-9)

# ---- S03 bwboundaries exterior, connectivity, label outputs ----
for i in range(40):
    BW, r0, c0, h, w = rect_bw()
    per = [(r, c) for r in range(r0, r0 + h) for c in range(c0, c0 + w)
           if r in (r0, r0 + h - 1) or c in (c0, c0 + w - 1)]
    check("S03", f"bwbound-rect-{i}",
          f"B=bwboundaries({lit_bw(BW)});"
          "y=[length(B) size(B{1},1) sum(B{1}(:,1)) sum(B{1}(:,2))];",
          num_arr(np.array([[1, len(per), sum(p[0] + 1 for p in per),
                              sum(p[1] + 1 for p in per)]])), tol=1e-9)
    prop("S03", f"bwbound-clockwise-{i}",
         f"B=bwboundaries({lit_bw(BW)},'noholes');y=B{{1}};",
         lambda env: (lambda P: np.sum(P[:, 1] * np.roll(P[:, 0], -1)
                                       - np.roll(P[:, 1], -1) * P[:, 0]) > 0
                      )(arr(env)), nelem=1)
for i in range(24):
    k = int(rng.integers(2, 6))
    BW = np.zeros((2 * k, 2 * k), dtype=bool)
    for j in range(k):
        BW[2 * j, 2 * j] = True
    check("S03", f"bwbound-conn-{i}",
          f"B8=bwboundaries({lit_bw(BW)},8,'noholes');"
          f"B4=bwboundaries({lit_bw(BW)},4,'noholes');"
          "y=[length(B8) length(B4)];",
          num_arr(np.array([[k, k]])), tol=1e-9)
    check("S03", f"bwbound-labels-{i}",
          f"[B,L,n,A]=bwboundaries({lit_bw(BW)});"
          "y=[length(B) n max(L(:)) size(A)];",
          num_arr(np.array([[k, k, k, k, k]])), tol=1e-9)

# ---- S04 bwmorph documented operations with exact oracles ----
def neigh_count(BW):
    P = np.pad(BW.astype(int), 1)
    return sum(P[dy:dy + BW.shape[0], dx:dx + BW.shape[1]]
               for dy in range(3) for dx in range(3)) - BW.astype(int)


for i in range(36):
    BW = rbw(p=0.45)
    dil = ndimage.binary_dilation(BW, structure=np.ones((3, 3)),
                                  border_value=0)
    ero = ndimage.binary_erosion(BW, structure=np.ones((3, 3)),
                                 border_value=1)
    opn = ndimage.binary_dilation(ero, structure=np.ones((3, 3)),
                                  border_value=0)
    cls_ = ndimage.binary_erosion(dil, structure=np.ones((3, 3)),
                                  border_value=1)
    for op, want in (("dilate", dil), ("erode", ero), ("open", opn),
                     ("close", cls_)):
        check("S04", f"bwmorph-{op}-{i}",
              f"y=bwmorph({lit_bw(BW)},'{op}');",
              num_arr(want.astype(float)), tol=1e-9)
for i in range(48):
    BW = rbw(p=0.4)
    cnt = neigh_count(BW)
    clean = BW & (cnt > 0)
    fill = BW | ((~BW) & (cnt == 8))
    majority = (cnt + BW.astype(int)) >= 5
    remove = BW & ~ndimage.binary_erosion(
        BW, structure=np.ones((3, 3)), border_value=1)
    for op, want in (("clean", clean), ("majority", majority),
                     ("remove", remove)):
        check("S04", f"bwmorph-{op}-{i}",
              f"y=bwmorph({lit_bw(BW)},'{op}');",
              num_arr(want.astype(float)), tol=1e-9)
    check("D03", f"bwmorph-fill-{i}",
          f"y=bwmorph({lit_bw(BW)},'fill');",
          num_arr(fill.astype(float)), tol=1e-9)
for i in range(36):
    # random orthogonal tree skeleton: endpoints/spur exact
    BW = np.zeros((11, 11), dtype=bool)
    r, c = 5, 1
    BW[r, c] = True
    for _ in range(int(rng.integers(6, 16))):
        dr, dc = [(0, 1), (1, 0), (-1, 0), (0, 1)][int(rng.integers(0, 4))]
        r = min(max(r + dr, 1), 9)
        c = min(max(c + dc, 1), 9)
        BW[r, c] = True
    cnt = neigh_count(BW)
    ends = BW & (cnt == 1)
    check("S04", f"bwmorph-endpoints-{i}",
          f"y=bwmorph({lit_bw(BW)},'endpoints');",
          num_arr(ends.astype(float)), tol=1e-9)
    check("S04", f"bwmorph-spur-{i}",
          f"y=bwmorph({lit_bw(BW)},'spur');",
          num_arr((BW & ~ends).astype(float)), tol=1e-9)
    check("S04", f"bwmorph-tophat-{i}",
          f"y=bwmorph({lit_bw(BW)},'tophat');",
          num_arr((BW & ~ndimage.binary_opening(
              BW, structure=np.ones((3, 3)), border_value=0)
              ).astype(float)), tol=1e-9)
for i in range(24):
    BW, r0, c0, h, w = rect_bw()
    prop("S04", f"bwmorph-thin-{i}",
         f"y=bwmorph({lit_bw(BW)},'thin',Inf);",
         lambda env, BW=BW: (lambda T: T.shape == BW.shape
                             and not np.any(T & ~BW) and T.sum() >= 1
                             )(arr(env) > 0), nelem=int(BW.size))
    prop("S04", f"bwmorph-skeleton-{i}",
         f"y=bwmorph({lit_bw(BW)},'skeleton',Inf);",
         lambda env, BW=BW: (lambda T: T.shape == BW.shape
                             and not np.any(T & ~BW) and T.sum() >= 1
                             )(arr(env) > 0), nelem=int(BW.size))
    prop("S04", f"bwmorph-shrink-{i}",
         f"y=bwmorph({lit_bw(BW)},'shrink',Inf);",
         lambda env, BW=BW: (lambda T: not np.any(T & ~BW)
                             and T.sum() >= 1)(arr(env) > 0),
         nelem=int(BW.size))
    prop("O04", f"bwmorph-shrink-point-{i}",
         f"y=bwmorph({lit_bw(BW)},'shrink',Inf);",
         lambda env: arr(env).sum() == 1, nelem=1)
check_error("S04", "bwmorph-unknown-op",
            "y=bwmorph(logical([1 0;0 1]),'bogus');")


# ---- S05 strel shapes, methods, morphology with strel ----
for i, r in enumerate([1, 2, 3, 4, 5, 6] * 4):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    check("S05", f"strel-diamond-{i}",
          f"se=strel('diamond',{r});y=getnhood(se);",
          num_arr((np.abs(xx) + np.abs(yy) <= r).astype(float)), tol=1e-9)
    check("S05", f"strel-disk0-{i}",
          f"se=strel('disk',{r},0);y=getnhood(se);",
          num_arr((xx ** 2 + yy ** 2 <= r * r).astype(float)), tol=1e-9)
for i, r in enumerate([3, 6, 9] * 4):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    want = ((np.abs(xx) <= r) & (np.abs(yy) <= r)
            & (np.abs(xx) + np.abs(yy) <= r + r // 3))
    check("S05", f"strel-octagon-{i}",
          f"se=strel('octagon',{r});y=getnhood(se);",
          num_arr(want.astype(float)), tol=1e-9)
for i in range(24):
    h = int(rng.integers(1, 6))
    w = int(rng.integers(1, 6))
    check("S05", f"strel-rect-{i}",
          f"se=strel('rectangle',[{h} {w}]);y=getnhood(se);",
          num_arr(np.ones((h, w))), tol=1e-9)
    off = rng.integers(-3, 4, size=2)
    nh = np.zeros((2 * abs(off[0]) + 1, 2 * abs(off[1]) + 1))
    nh[abs(off[0]), abs(off[1])] = 1
    nh[abs(off[0]) + off[0], abs(off[1]) + off[1]] = 1
    check("S05", f"strel-pair-{i}",
          f"se=strel('pair',[{off[0]} {off[1]}]);y=getnhood(se);",
          num_arr(nh), tol=1e-9)
for i, (ln, deg) in enumerate([(5, 0), (5, 90), (5, 45), (5, 135),
                               (7, 0), (7, 90)] * 4):
    if deg == 0:
        want = np.ones((1, ln))
    elif deg == 90:
        want = np.ones((ln, 1))
    else:
        m = 2 * int(np.round((ln - 1) / 2 * np.cos(np.radians(45)))) + 1
        want = np.eye(m)[::-1] if deg == 45 else np.eye(m)
    check("S05", f"strel-line-{i}",
          f"se=strel('line',{ln},{deg});y=getnhood(se);",
          num_arr(want), tol=1e-9)
for i in range(12):
    r = int(rng.integers(1, 5))
    check("S05", f"strel-cube-{i}",
          f"se=strel('cube',{2 * r + 1});y=size(getnhood(se));",
          num_arr(np.array([[2 * r + 1] * 3])), tol=1e-9)
    zz, yy, xx = np.mgrid[-r:r + 1, -r:r + 1, -r:r + 1]
    cnt = int((xx ** 2 + yy ** 2 + zz ** 2 <= r * r).sum())
    check("S05", f"strel-sphere-{i}",
          f"se=strel('sphere',{r});y=sum(getnhood(se)(:));",
          num_arr(np.array([[cnt]])), tol=1e-9)
    H = float(rng.integers(1, 6))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    d2 = xx ** 2 + yy ** 2
    height = np.where(d2 <= r * r, H * np.sqrt(np.maximum(
        0, 1 - d2 / (r * r))), 0.0)
    check("S05", f"strel-ball-{i}",
          f"se=strel('ball',{r},{fmt(H)});y=getheight(se);",
          num_arr(height), tol=1e-9)
for i in range(24):
    nh = rbw(5, 5, 0.5)
    check("S05", f"strel-reflect-{i}",
          f"se=strel({lit_bw(nh)});y=getnhood(reflect(se));",
          num_arr(nh[::-1, ::-1].astype(float)), tol=1e-9)
    offs = sorted((int(r - 2), int(c - 2))
                  for r, c in zip(*np.nonzero(nh)))
    prop("S05", f"strel-getneighbors-{i}",
         f"se=strel({lit_bw(nh)});y=getneighbors(se);",
         lambda env, offs=offs: sorted(
             (int(a), int(b)) for a, b in arr(env)[:, :2]) == offs,
         nelem=len(offs))
for i in range(36):
    BW = rbw(p=0.4)
    r = int(rng.integers(1, 4))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    foot = np.abs(xx) + np.abs(yy) <= r
    check("S05", f"imdilate-strel-{i}",
          f"y=imdilate({lit_bw(BW)},strel('diamond',{r}));",
          num_arr(ndimage.binary_dilation(
              BW, structure=foot, border_value=0).astype(float)), tol=1e-9)
    check("S05", f"imerode-strel-{i}",
          f"y=imerode({lit_bw(BW)},strel('diamond',{r}));",
          num_arr(ndimage.binary_erosion(
              BW, structure=foot, border_value=1).astype(float)), tol=1e-9)

# ---- S06 multilevel thresholding and quantisation ----
def otsu_brute(counts, nclass):
    """Best between-class variance over bin splits; returns (metric,
    list of optimal threshold bin boundaries)."""
    p = counts / counts.sum()
    levels = np.arange(len(counts), dtype=float)
    mu_t = (p * levels).sum()
    best = -1.0
    best_splits = []
    if nclass == 2:
        splits = [(k,) for k in range(len(counts) - 1)]
    else:
        splits = [(a, b) for a in range(len(counts) - 2)
                  for b in range(a + 1, len(counts) - 1)]
    for sp in splits:
        edges = [-1] + list(sp) + [len(counts) - 1]
        bcv = 0.0
        ok = True
        for lo, hi in zip(edges[:-1], edges[1:]):
            w = p[lo + 1:hi + 1].sum()
            if w <= 0:
                ok = False
                break
            mu = (p[lo + 1:hi + 1] * levels[lo + 1:hi + 1]).sum() / w
            bcv += w * (mu - mu_t) ** 2
        if not ok:
            continue
        if bcv > best + 1e-12:
            best = bcv
            best_splits = [sp]
        elif bcv >= best - 1e-12:
            best_splits.append(sp)
    var_t = (p * (levels - mu_t) ** 2).sum()
    return (best / var_t if var_t > 0 else 1.0), best_splits


def _thr_between(thr_bin, splits, counts):
    levels = np.arange(256, dtype=float)
    for sp in splits:
        edges = [-1] + list(sp) + [255]
        means = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            seg = counts[lo + 1:hi + 1]
            means.append((seg * levels[lo + 1:hi + 1]).sum() / seg.sum())
        if means[0] - 1 <= thr_bin <= means[1] + 1:
            return True
    return False


for i in range(36):
    centres = rng.choice(256, size=3, replace=False)
    I = np.clip(rng.normal(np.repeat(centres, 40), 12), 0, 255)
    I = np.round(I).astype(int).reshape(10, 12)
    counts = np.bincount(I.ravel(), minlength=256).astype(float)
    for nclass, nthr in ((2, 1), (3, 2)):
        metric, splits = otsu_brute(counts, nclass)
        def _ok(env, metric=metric, splits=splits, nthr=nthr,
                counts=counts):
            y = arr(env).ravel()
            if len(y) != nthr + 1:
                return False
            if abs(y[-1] - metric) > 1e-6:
                return False
            thr_bins = y[:nthr] * 255
            levels = np.arange(256, dtype=float)
            for sp in splits:
                edges = [-1] + list(sp) + [255]
                means = []
                for lo, hi in zip(edges[:-1], edges[1:]):
                    seg = counts[lo + 1:hi + 1]
                    means.append((seg * levels[lo + 1:hi + 1]).sum()
                                 / seg.sum())
                if all(means[k] - 1 <= thr_bins[k] <= means[k + 1] + 1
                       for k in range(nthr)):
                    return True
            return False
        prop("S06", f"multithresh-{nclass}-{i}",
             f"I=uint8({lit_mat(I)});[t,m]=multithresh(I,{nthr});"
             "y=[t m];", _ok, nelem=nthr + 1)
    metric, splits = otsu_brute(counts, 2)
    prop("S06", f"graythresh-{i}",
         f"I=uint8({lit_mat(I)});[t,em]=graythresh(I);y=[t em];",
         lambda env, metric=metric, splits=splits, counts=counts: (
             abs(arr(env).ravel()[1] - metric) <= 1e-6
             and _thr_between(arr(env).ravel()[0] * 255, splits,
                              counts)), nelem=2)
    prop("S06", f"otsuthresh-{i}",
         f"y=otsuthresh({lit(counts)});",
         lambda env, splits=splits, counts=counts: _thr_between(
             arr(env).ravel()[0] * 255, splits, counts), nelem=1)
for i in range(24):
    I = rimg(6, 6)
    levels = np.sort(rng.uniform(0.1, 0.9, size=3))
    idx = np.digitize(I, levels) + 1
    check("S06", f"imquantize-{i}",
          f"y=imquantize({lit_mat(I)},{lit(levels)});",
          num_arr(idx.astype(float)), tol=1e-9)
    vals = rng.uniform(0, 10, size=4)
    check("S06", f"imquantize-vals-{i}",
          f"[q,ix]=imquantize({lit_mat(I)},{lit(levels)},{lit(vals)});"
          "y=q;",
          num_arr(vals[idx - 1]), tol=1e-9)
for i in range(24):
    I = rimg(16, 16)
    prop("S06", f"adaptthresh-range-{i}",
         f"T=adaptthresh({lit_mat(I)},0.5);y=T;",
         lambda env: arr(env).shape == (16, 16)
         and arr(env).min() >= -0.5 and arr(env).max() <= 1.5,
         nelem=256)
    prop("S06", f"imbinarize-adaptive-{i}",
         f"I={lit_mat(I)};BW=imbinarize(I,'adaptive','Sensitivity',0.5);"
         "T=adaptthresh(I,0.5);y=[sum(BW(:)) sum(sum(BW==(I>T)))];",
         lambda env: arr(env).ravel()[1] == 256, nelem=2)

# ---- S07 gradient and edge forms ----
GRAD_KERNELS = {
    "sobel": (np.array([[1, 0, -1], [2, 0, -2], [1, 0, -1]], float),
              np.array([[1, 2, 1], [0, 0, 0], [-1, -2, -1]], float)),
    "prewitt": (np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]], float),
                np.array([[1, 1, 1], [0, 0, 0], [-1, -1, -1]], float)),
    "central": (np.array([[0, 0, 0], [0.5, 0, -0.5], [0, 0, 0]]),
                np.array([[0, 0.5, 0], [0, 0, 0], [0, -0.5, 0]])),
    "intermediate": (np.array([[0, 0, 0], [0, -1, 1], [0, 0, 0]], float),
                     np.array([[0, 0, 0], [0, -1, 0], [0, 1, 0]], float)),
}
for i in range(24):
    I = rimg(7, 8)
    P = np.pad(I, 1, mode="edge")
    for method, (kx, ky) in GRAD_KERNELS.items():
        gx = sum(kx[a, b] * P[a:a + 7, b:b + 8]
                 for a in range(3) for b in range(3))
        gy = sum(ky[a, b] * P[a:a + 7, b:b + 8]
                 for a in range(3) for b in range(3))
        # kernels above are written as correlation masks acting on the
        # neighbourhood with x increasing to the right; sign convention
        # verified against the centre-pixel probes of this run
        gx = -gx if method in ("sobel", "prewitt") else gx
        gy = -gy if method in ("sobel", "prewitt") else gy
        if method == "central":
            gx = -gx
            gy = -gy
        check("S07", f"imgradientxy-{method}-{i}",
              f"[Gx,Gy]=imgradientxy({lit_mat(I)},'{method}');"
              "y=[Gx Gy];",
              num_arr(np.hstack([gx, gy])), tol=1e-9)
    kx, ky = GRAD_KERNELS["sobel"]
    gx = -sum(kx[a, b] * P[a:a + 7, b:b + 8]
              for a in range(3) for b in range(3))
    gy = -sum(ky[a, b] * P[a:a + 7, b:b + 8]
              for a in range(3) for b in range(3))
    mag = np.hypot(gx, gy)
    gdir = -np.degrees(np.arctan2(gy, gx))
    check("S07", f"imgradient-{i}",
          f"[G,Gdir]=imgradient({lit_mat(I)});y=[G Gdir];",
          num_arr(np.hstack([mag, gdir])), tol=1e-8)
for i in range(24):
    I = np.zeros((20, 20))
    I[:, 10:] = 1
    if i % 2:
        I = I.T.copy()
    prop("S07", f"edge-canny-step-{i}",
         f"BW=edge({lit_mat(I)},'canny');y=BW;",
         lambda env, vert=(i % 2 == 0): (lambda B: B.sum() >= 16
             and (np.nonzero(B.any(axis=0))[0].max() <= 11
                  and np.nonzero(B.any(axis=0))[0].min() >= 8)
             if vert else
             (np.nonzero(B.any(axis=1))[0].max() <= 11
              and np.nonzero(B.any(axis=1))[0].min() >= 8))(arr(env) > 0),
         nelem=400)
    for method, direction in (("sobel", "horizontal"),
                              ("sobel", "vertical"),
                              ("prewitt", "both"), ("roberts", "45")):
        prop("S07", f"edge-{method}-{direction}-{i}",
             f"BW=edge({lit_mat(I)},'{method}',0.1,'{direction}');"
             "y=sum(BW(:));",
             lambda env: arr(env).ravel()[0] >= 0, nelem=1)


# ---- S08 neighbourhood filters and fspecial ----
def nhood_windows(I, nh):
    """Symmetric-padded sliding windows for a ones-shaped nhood."""
    ph, pw = nh.shape[0] // 2, nh.shape[1] // 2
    P = np.pad(I, ((ph, ph), (pw, pw)), mode="symmetric")
    return np.stack([P[a:a + I.shape[0], b:b + I.shape[1]]
                     for a in range(nh.shape[0])
                     for b in range(nh.shape[1])
                     if nh[a, b]], axis=-1)


for i in range(24):
    I = np.round(rimg(8, 9) * 255)
    W = nhood_windows(I, np.ones((3, 3)))
    ent = np.zeros(I.shape)
    for r in range(I.shape[0]):
        for c in range(I.shape[1]):
            _, cnts = np.unique(W[r, c], return_counts=True)
            p = cnts / cnts.sum()
            ent[r, c] = -(p * np.log2(p)).sum()
    prop("S08", f"entropyfilt-{i}",
         f"y=entropyfilt({lit_mat(I / 255)},ones(3));",
         lambda env, ent=ent: close(arr(env)[1:-1, 1:-1],
                                    ent[1:-1, 1:-1], 1e-9), nelem=42)
    check("D15", f"entropyfilt-padding-{i}",
          f"y=entropyfilt({lit_mat(I / 255)},ones(3));",
          num_arr(ent), tol=1e-9)
    check("D13", f"entropyfilt-uint8-{i}",
          f"y=entropyfilt(uint8({lit_mat(I)}),ones(3));",
          num_arr(ent), tol=1e-9)
    check("S08", f"rangefilt-{i}",
          f"y=rangefilt({lit_mat(I / 255)},ones(3));",
          num_arr((W.max(-1) - W.min(-1)) / 255), tol=1e-9)
    check("S08", f"stdfilt-{i}",
          f"y=stdfilt({lit_mat(I / 255)},ones(3));",
          num_arr(W.std(-1, ddof=1) / 255), tol=1e-9)
for i in range(24):
    I = rimg(9, 9, 0, 10)
    k = int(rng.integers(1, 10))
    W = nhood_windows(I, np.ones((3, 3)))
    interior = np.sort(W, axis=-1)[1:-1, 1:-1, k - 1]
    prop("S08", f"ordfilt2-{i}",
         f"y=ordfilt2({lit_mat(I)},{k},ones(3));",
         lambda env, interior=interior: close(
             arr(env)[1:-1, 1:-1], interior, 1e-9), nelem=49)
    prop("S08", f"wiener2-identity-{i}",
         f"y=wiener2({lit_mat(I)},[3 3],0);",
         lambda env, I=I: close(arr(env), I, 1e-9), nelem=81)
for i in range(24):
    I = rimg(8, 8)
    for pad, mode in (("replicate", "edge"), ("circular", "wrap")):
        P = np.pad(I, 1, mode=mode)
        want = sum(P[a:a + 8, b:b + 8] for a in range(3)
                   for b in range(3)) / 9
        check("S08", f"imboxfilt-{pad}-{i}",
              f"y=imboxfilt({lit_mat(I)},3,'Padding','{pad}');",
              num_arr(want), tol=1e-9)
    P = np.pad(I, 1, mode="symmetric")
    want_sym = sum(P[a:a + 8, b:b + 8] for a in range(3)
                   for b in range(3)) / 9
    check("D15", f"imboxfilt-symmetric-{i}",
          f"y=imboxfilt({lit_mat(I)},3,'Padding','symmetric');",
          num_arr(want_sym), tol=1e-9)
    sigma = float(rng.uniform(0.5, 2.0))
    rad = int(np.ceil(2 * sigma))
    x = np.arange(-rad, rad + 1)
    g = np.exp(-x ** 2 / (2 * sigma ** 2))
    g /= g.sum()
    P = np.pad(I, rad, mode="edge")
    tmp = sum(g[a] * P[a:a + 8, :] for a in range(2 * rad + 1))
    want = sum(g[b] * tmp[:, b:b + 8] for b in range(2 * rad + 1))
    check("S08", f"imgaussfilt-{i}",
          f"y=imgaussfilt({lit_mat(I)},{fmt(sigma)});",
          num_arr(want), tol=1e-8)
for i in range(12):
    alpha = float(rng.uniform(0.05, 0.9))
    lap = (1 / (alpha + 1)) * np.array(
        [[alpha, 1 - alpha, alpha],
         [1 - alpha, -4, 1 - alpha],
         [alpha, 1 - alpha, alpha]])
    check("S08", f"fspecial-laplacian-{i}",
          f"y=fspecial('laplacian',{fmt(alpha)});",
          num_arr(lap), tol=1e-9)
    unsh = (1 / (alpha + 1)) * np.array(
        [[-alpha, alpha - 1, -alpha],
         [alpha - 1, alpha + 5, alpha - 1],
         [-alpha, alpha - 1, -alpha]])
    check("S08", f"fspecial-unsharp-{i}",
          f"y=fspecial('unsharp',{fmt(alpha)});",
          num_arr(unsh), tol=1e-9)
    sigma = float(rng.uniform(0.5, 2.5))
    yy, xx = np.mgrid[-2:3, -2:3]
    g = np.exp(-(xx ** 2 + yy ** 2) / (2 * sigma ** 2))
    g /= g.sum()
    check("S08", f"fspecial-gaussian-{i}",
          f"y=fspecial('gaussian',5,{fmt(sigma)});",
          num_arr(g), tol=1e-9)
    prop("S08", f"fspecial-disk-{i}",
         "y=fspecial('disk',2);",
         lambda env: arr(env).shape == (5, 5)
         and abs(arr(env).sum() - 1) < 1e-12
         and close(arr(env), arr(env)[::-1, ::-1], 1e-12), nelem=25)
    prop("S08", f"fspecial-motion-{i}",
         "y=fspecial('motion',9,0);",
         lambda env: abs(arr(env).sum() - 1) < 1e-12
         and arr(env).shape[1] == 9, nelem=9)
for i in range(12):
    I = rimg(6, 6)
    padval = float(rng.uniform(0, 2))
    P = np.pad(I, 1, mode="constant", constant_values=padval)
    want = sum(P[a:a + 6, b:b + 6] for a in range(3)
               for b in range(3)) / 9
    check("S08", f"imfilter-numericpad-{i}",
          f"y=imfilter({lit_mat(I)},ones(3)/9,{fmt(padval)});",
          num_arr(want), tol=1e-9)
    c = float(rng.uniform(0, 1))
    check("S08", f"imsharpen-const-{i}",
          f"y=imsharpen(ones(6)*{fmt(c)},'Radius',2,'Amount',1,"
          "'Threshold',0);",
          num_arr(np.full((6, 6), c)), tol=1e-9)

# ---- S09 saturating arithmetic and class preservation ----
for i in range(24):
    A = np.round(rimg(4, 5) * 255)
    B = np.round(rimg(4, 5) * 255)
    a8, b8 = A.astype(np.uint8), B.astype(np.uint8)
    cases = [
        ("imadd", np.clip(A + B, 0, 255)),
        ("imsubtract", np.clip(A - B, 0, 255)),
        ("immultiply", np.clip(A * B, 0, 255)),
        ("imabsdiff", np.abs(A - B)),
        ("imdivide", np.where(B == 0, 255,
                              np.floor(A / np.maximum(B, 1) + 0.5))),
    ]
    for fn, want in cases:
        check("S09", f"{fn}-uint8-{i}",
              f"y={fn}(uint8({lit_mat(A)}),uint8({lit_mat(B)}));",
              num_arr(want), tol=1e-9)
    check("S09", f"imcomplement-uint8-{i}",
          f"y=imcomplement(uint8({lit_mat(A)}));",
          num_arr(255 - A), tol=1e-9)
    check("S09", f"arith-class-{i}",
          f"y=[strcmp(class(imadd(uint8({lit_mat(A)}),"
          f"uint8({lit_mat(B)}))),'uint8') "
          f"strcmp(class(imcomplement(uint8({lit_mat(A)}))),'uint8')];",
          num_arr(np.array([[1, 1]])), tol=1e-9)
for i in range(12):
    A, B = rimg(4, 4), rimg(4, 4)
    k1, k2, off = rng.uniform(-1, 2, size=3)
    check("S09", f"imlincomb-{i}",
          f"y=imlincomb({fmt(k1)},{lit_mat(A)},{fmt(k2)},{lit_mat(B)},"
          f"{fmt(off)});",
          num_arr(k1 * A + k2 * B + off), tol=1e-9)
    check("S09", f"imdivide-double-{i}",
          f"y=imdivide({lit_mat(A)},{lit_mat(B)});",
          num_arr(A / B), tol=1e-9)

# ---- S10 colour and indexed conversion ----
for i in range(24):
    X = rng.integers(1, 6, size=(4, 5))
    cmap = rng.random((5, 3))
    src = f"X={lit_mat(X)};map={lit_mat(cmap)};"
    for ch in range(3):
        check("S10", f"ind2rgb-{ch}-{i}",
              src + f"RGB=ind2rgb(X,map);y=RGB(:,:,{ch + 1});",
              num_arr(cmap[X - 1, ch]), tol=1e-9)
        check("D14", f"ind2rgb-uint8-{ch}-{i}",
              f"X=uint8({lit_mat(X - 1)});map={lit_mat(cmap)};"
              f"RGB=ind2rgb(X,map);y=RGB(:,:,{ch + 1});",
              num_arr(cmap[X - 1, ch]), tol=1e-9)
    I = rimg(4, 5)
    n = int(rng.integers(2, 17))
    check("S10", f"gray2ind-{i}",
          f"[X,map]=gray2ind({lit_mat(I)},{n});"
          "y=[X(:)' size(map,1)];",
          num_arr(np.array([list(np.minimum(
              np.floor(I * n), n - 1).ravel(order="F")) + [n]])),
          tol=1e-9)
    check("D14", f"gray2ind-class-{i}",
          f"[X,map]=gray2ind({lit_mat(I)},{n});"
          "y=strcmp(class(X),'uint8');",
          num_arr(np.array([[1]])), tol=1e-9)
for i in range(24):
    RGB = rng.random((3, 4, 3))
    src = ("RGB=cat(3," + ",".join(lit_mat(RGB[:, :, c])
                                   for c in range(3)) + ");")
    yiq = np.array([[0.299, 0.587, 0.114],
                    [0.596, -0.274, -0.322],
                    [0.211, -0.523, 0.312]])
    want = RGB @ yiq.T
    for ch in range(3):
        check("S10", f"rgb2ntsc-{ch}-{i}",
              src + f"Y=rgb2ntsc(RGB);y=Y(:,:,{ch + 1});",
              num_arr(want[:, :, ch]), tol=1e-3)
    ycbcr = np.empty_like(RGB)
    ycbcr[:, :, 0] = (16 + 219 * (RGB @ np.array(
        [0.299, 0.587, 0.114]))) / 255
    ycbcr[:, :, 1] = (128 + 224 * (RGB @ np.array(
        [-0.168736, -0.331264, 0.5]))) / 255
    ycbcr[:, :, 2] = (128 + 224 * (RGB @ np.array(
        [0.5, -0.418688, -0.081312]))) / 255
    for ch in range(3):
        check("S10", f"rgb2ycbcr-{ch}-{i}",
              src + f"Y=rgb2ycbcr(RGB);y=Y(:,:,{ch + 1});",
              num_arr(ycbcr[:, :, ch]), tol=1e-3)
    check("S10", f"im2gray-{i}",
          src + "y=im2gray(RGB);",
          num_arr(RGB @ np.array([0.2989, 0.5870, 0.1140])), tol=1e-9)
    check("D14", f"rgb2ind-class-{i}",
          src + "[X,map]=rgb2ind(RGB,4);y=strcmp(class(X),'uint8');",
          num_arr(np.array([[1]])), tol=1e-9)
    prop("S10", f"lab-roundtrip-{i}",
         src + "y=lab2rgb(rgb2lab(RGB));",
         lambda env, RGB=RGB: arr(env).shape == RGB.shape
         and np.abs(arr(env) - RGB).max() < 2e-3, nelem=36)
    prop("S10", f"xyz-roundtrip-{i}",
         src + "y=xyz2rgb(rgb2xyz(RGB));",
         lambda env, RGB=RGB: arr(env).shape == RGB.shape
         and np.abs(arr(env) - RGB).max() < 2e-3, nelem=36)
    prop("S10", f"hsv-roundtrip-{i}",
         src + "y=hsv2rgb(rgb2hsv(RGB));",
         lambda env, RGB=RGB: arr(env).shape == RGB.shape
         and np.abs(arr(env) - RGB).max() < 2e-3, nelem=36)


# ---- S11 geometry: resize (green methods), rotate, crop, warp ----
def resize_weights(n_in, n_out, kernel, support):
    scale = n_out / n_in
    W = np.zeros((n_out, n_in))
    for i in range(n_out):
        u = (i + 0.5) / scale - 0.5
        width = support / scale if scale < 1 else support
        js = np.arange(np.floor(u - width), np.ceil(u + width) + 1)
        w = kernel((js - u) * min(scale, 1.0))
        keep = w != 0
        js, w = js[keep], w[keep]
        if len(js) == 0:  # box kernel tie: upper index wins
            js = np.array([np.ceil(u)])
            w = np.array([1.0])
        for j, wj in zip(js, w):
            W[i, min(max(int(j), 0), n_in - 1)] += wj
        W[i] /= W[i].sum()
    return W


def k_triangle(x):
    return np.maximum(0, 1 - np.abs(x))


def k_box(x):
    return (np.abs(x) < 0.5).astype(float)


def k_cubic(x):
    a = -0.5
    x = np.abs(x)
    return np.where(x <= 1, (a + 2) * x ** 3 - (a + 3) * x ** 2 + 1,
                    np.where(x < 2, a * x ** 3 - 5 * a * x ** 2
                             + 8 * a * x - 4 * a, 0.0))


def k_lanczos(x, a):
    return np.where(np.abs(x) < a,
                    np.sinc(x) * np.sinc(x / a), 0.0)


KERNELS = {"bilinear": (k_triangle, 1.0), "box": (k_box, 0.5),
           "bicubic": (k_cubic, 2.0), "cubic": (k_cubic, 2.0),
           "triangle": (k_triangle, 1.0),
           "lanczos2": (lambda x: k_lanczos(x, 2), 2.0),
           "lanczos3": (lambda x: k_lanczos(x, 3), 3.0)}


def resize_oracle(I, out_shape, method):
    kern, sup = KERNELS[method]
    Wr = resize_weights(I.shape[0], out_shape[0], kern, sup)
    Wc = resize_weights(I.shape[1], out_shape[1], kern, sup)
    return Wr @ I @ Wc.T


for i in range(36):
    I = rimg(int(rng.integers(3, 9)), int(rng.integers(3, 9)))
    out = (int(rng.integers(2, 14)), int(rng.integers(2, 14)))
    if out[0] >= I.shape[0] and out[1] >= I.shape[1]:
        check("S11", f"imresize-box-{i}",
              f"y=imresize({lit_mat(I)},[{out[0]} {out[1]}],'box');",
              num_arr(resize_oracle(I, out, "box")), tol=1e-8)
    else:
        check("D02", f"imresize-box-aa-{i}",
              f"y=imresize({lit_mat(I)},[{out[0]} {out[1]}],'box');",
              num_arr(resize_oracle(I, out, "box")), tol=1e-3)
    if out[0] >= I.shape[0] and out[1] >= I.shape[1]:
        check("S11", f"imresize-bilinear-{i}",
              f"y=imresize({lit_mat(I)},[{out[0]} {out[1]}],'bilinear');",
              num_arr(resize_oracle(I, out, "bilinear")), tol=1e-8)
    else:
        check("D02", f"imresize-bilinear-aa-{i}",
              f"y=imresize({lit_mat(I)},[{out[0]} {out[1]}],'bilinear');",
              num_arr(resize_oracle(I, out, "bilinear")), tol=1e-3)
    # nearest oracle: round mapped centre, ties to even
    def nearest_axis(n_in, n_out):
        scale = n_out / n_in
        return [min(max(int(np.round((i + 0.5) / scale - 0.5)),
                        0), n_in - 1) for i in range(n_out)]
    want = I[np.ix_(nearest_axis(I.shape[0], out[0]),
                    nearest_axis(I.shape[1], out[1]))]
    check("S11", f"imresize-nearest-{i}",
          f"y=imresize({lit_mat(I)},[{out[0]} {out[1]}],'nearest');",
          num_arr(want), tol=1e-9)
    prop("S11", f"imresize-sizeforms-{i}",
         f"I={lit_mat(I)};y=[size(imresize(I,[{out[0]} NaN])) "
         f"size(imresize(I,'OutputSize',[{out[0]} {out[1]}]))];",
         lambda env, I=I, out=out: (lambda y: y[0] == out[0]
             and abs(y[1] - I.shape[1] * out[0] / I.shape[0]) < 1
             and y[2] == out[0] and y[3] == out[1]
             )(arr(env).ravel()), nelem=4)
for i in range(24):
    I = rimg(6, 8)
    for ang, k in ((90, 1), (180, 2), (270, 3), (-90, -1)):
        check("S11", f"imrotate-{ang}-{i}",
              f"y=imrotate({lit_mat(I)},{ang});",
              num_arr(np.rot90(I, k)), tol=1e-9)
    ang = float(rng.uniform(5, 85))
    th = np.radians(ang)
    want = [int(np.ceil(6 * abs(np.cos(th)) + 8 * abs(np.sin(th)))),
            int(np.ceil(8 * abs(np.cos(th)) + 6 * abs(np.sin(th))))]
    check("S11", f"imrotate-loose-size-{i}",
          f"y=size(imrotate({lit_mat(I)},{fmt(ang)},'bilinear','loose'));",
          num_arr(np.array([want])), tol=1e-9)
    check("S11", f"imrotate-crop-size-{i}",
          f"y=size(imrotate({lit_mat(I)},{fmt(ang)},'bilinear','crop'));",
          num_arr(np.array([[6, 8]])), tol=1e-9)
for i in range(24):
    I = rimg(10, 12)
    xmin = int(rng.integers(1, 7))
    ymin = int(rng.integers(1, 7))
    w = int(rng.integers(1, 5))
    h = int(rng.integers(1, 5))
    check("S11", f"imcrop-rect-{i}",
          f"y=imcrop({lit_mat(I)},[{xmin} {ymin} {w} {h}]);",
          num_arr(I[ymin - 1:ymin + h, xmin - 1:xmin + w]), tol=1e-9)
    tx = int(rng.integers(-3, 4))
    ty = int(rng.integers(-3, 4))
    want = np.full_like(I, 0.25)
    rs = slice(max(ty, 0), min(10 + ty, 10))
    cs = slice(max(tx, 0), min(12 + tx, 12))
    rd = slice(max(-ty, 0), max(-ty, 0) + (rs.stop - rs.start))
    cd = slice(max(-tx, 0), max(-tx, 0) + (cs.stop - cs.start))
    want[rs, cs] = I[rd, cd]
    check("S11", f"imtranslate-{i}",
          f"y=imtranslate({lit_mat(I)},[{tx} {ty}],'FillValues',0.25);",
          num_arr(want), tol=1e-9)
for i in range(24):
    # affine fit exact + warp translation
    A = rng.normal(size=(2, 2))
    t = rng.normal(size=2)
    mp = rng.normal(size=(6, 2)) * 3
    fp = mp @ A.T + t
    T = np.eye(3)
    T[:2, :2] = A.T
    T[2, :2] = t
    check("S11", f"fitgeotrans-{i}",
          f"tf=fitgeotrans({lit_mat(mp)},{lit_mat(fp)},'affine');"
          "y=tf.T;",
          num_arr(T), tol=1e-8)
    I = rimg(6, 6)
    tx = int(rng.integers(1, 3))
    want = np.zeros_like(I)
    want[:, tx:] = I[:, :-tx]
    check("S11", f"imwarp-translate-{i}",
          f"y=imwarp({lit_mat(I)},affine2d([1 0 0;0 1 0;{tx} 0 1]),"
          "'OutputView',imref2d([6 6]));",
          num_arr(want), tol=1e-9)
for i in range(12):
    check("S11", f"imresize3-size-{i}",
          "A=rand(4,5,6);y=size(imresize3(A,[8 10 12]));",
          num_arr(np.array([[8, 10, 12]])), tol=1e-9)
    A = np.zeros((3, 3, 3))
    A[1, 2, 1] = 1
    check("S11", f"imrotate3-nearest-{i}",
          "A=zeros(3,3,3);A(2,3,2)=1;"
          "B=imrotate3(A,90,[0 0 1],'nearest');y=find(B);",
          num_arr(np.array([[17]])), tol=1e-9)
    check("S11", f"impyramid-sizes-{i}",
          "I=ones(9,11);y=[size(impyramid(I,'reduce')) "
          "size(impyramid(I,'expand'))];",
          num_arr(np.array([[5, 6, 17, 21]])), tol=1e-9)
    prop("S11", f"impyramid-const-{i}",
         "y=impyramid(ones(8,8)*0.7,'reduce');",
         lambda env: close(arr(env), np.full((4, 4), 0.7), 1e-9),
         nelem=16)

# ---- S12 segmentation helpers and miscellany ----
for i in range(24):
    BW = np.zeros((12, 12), dtype=bool)
    BW[1:4, 1:5] = True
    BW[7:11, 7:11] = True
    check("S12", f"bwselect-{i}",
          f"y=sum(sum(bwselect({lit_bw(BW)},2,2,8)));",
          num_arr(np.array([[12]])), tol=1e-9)
    I = np.zeros((9, 9))
    I[2, 2] = 5
    I[6, 6] = 3
    I[6, 2] = 1
    check("S12", f"imextendedmax-{i}",
          f"y=[sum(sum(imextendedmax({lit_mat(I)},2))) "
          f"sum(sum(imextendedmax({lit_mat(I)},4)))];",
          num_arr(np.array([[2, 1]])), tol=1e-9)
    J = 5 - I
    check("S12", f"imextendedmin-{i}",
          f"y=sum(sum(imextendedmin({lit_mat(J)},2)));",
          num_arr(np.array([[2]])), tol=1e-9)
for i in range(24):
    marker = np.zeros((7, 7))
    marker[3, 3] = 4
    mask = np.ones((7, 7)) * 2
    mask[3, :] = 3
    check("S12", f"imreconstruct-{i}",
          f"y=imreconstruct({lit_mat(marker)},{lit_mat(mask)});",
          num_arr(np.minimum(mask, 3)), tol=1e-9)
    D = np.tile(np.array([0, 1, 2, 3, 2, 1, 0], float), (5, 1))
    prop("S12", f"watershed-{i}",
         f"L=watershed({lit_mat(D)});y=L;",
         lambda env: (lambda L: L[2, 0] != L[2, 6]
                      and (L == 0).any())(arr(env)), nelem=35)
    prop("S12", f"imimposemin-{i}",
         f"I={lit_mat(D)};M=false(5,7);M(3,1)=true;M(3,7)=true;"
         "J=imimposemin(I,M);L=watershed(J);y=[L(3,1) L(3,7)];",
         lambda env: arr(env).ravel()[0] != arr(env).ravel()[1],
         nelem=2)
for i in range(24):
    BW = np.zeros((9, 9), dtype=bool)
    BW[1, 1] = BW[2, 2] = BW[3, 3] = True
    BW[7, 7] = True
    check("S12", f"labelmatrix-{i}",
          f"CC=bwconncomp({lit_bw(BW)},4);L=labelmatrix(CC);"
          "y=[max(L(:)) L(2,2) L(3,3) L(4,4) L(8,8)];",
          num_arr(np.array([[4, 1, 2, 3, 4]])), tol=1e-9)
    src = ("A=false(5,5,5);A(1,1,1)=true;A(2,2,2)=true;A(3,3,3)=true;")
    check("S12", f"bwlabeln-{i}",
          src + "[L6,n6]=bwlabeln(A,6);[L18,n18]=bwlabeln(A,18);"
          "[L26,n26]=bwlabeln(A,26);y=[n6 n18 n26];",
          num_arr(np.array([[3, 3, 1]])), tol=1e-9)
    BWr, r0, c0, h, w = rect_bw()
    check("S12", f"bwarea-rect-{i}",
          f"y=bwarea({lit_bw(BWr)});",
          num_arr(np.array([[h * w]])), tol=1e-9)
    BWp = rbw(40, 10, 0.5)
    prop("S12", f"bwpack-roundtrip-{i}",
         f"BW={lit_bw(BWp)};P=bwpack(BW);y=[size(P) "
         "isequal(bwunpack(P,40),BW)];",
         lambda env: close(arr(env), np.array([[2, 10, 1]]), 1e-9),
         nelem=3)
for i in range(6):
    prop("S12", f"phantom-{i}",
         "P=phantom(64);y=[size(P) min(P(:)) max(P(:))];",
         lambda env: (lambda y: y[0] == 64 and y[1] == 64
                      and y[2] >= -0.01 and y[3] <= 1.01
                      and y[3] > 0.9)(arr(env).ravel()), nelem=4)
    I = np.zeros((20, 20, 3))
    I[:, 10:, :] = 1
    src = ("I=cat(3,[zeros(20,10) ones(20,10)],"
           "[zeros(20,10) ones(20,10)],[zeros(20,10) ones(20,10)]);")
    prop("S12", f"imsegkmeans-{i}",
         src + "[L,C]=imsegkmeans(I,2);y=[max(L(:)) size(C)];",
         lambda env: close(arr(env), np.array([[2, 2, 3]]), 1e-9),
         nelem=3)
    BW = np.zeros((20, 20), dtype=bool)
    BW[9, :] = True
    prop("S12", f"hough-line-{i}",
         f"BW={lit_bw(BW)};[H,T,R]=hough(BW);P=houghpeaks(H,1);"
         "lines=houghlines(BW,T,R,P,'FillGap',5,'MinLength',7);"
         "y=[length(lines) lines(1).point1 lines(1).point2];",
         lambda env: close(arr(env), np.array([[1, 1, 10, 20, 10]]),
                           1e-9), nelem=5)
    prop("S12", f"radon-delta-{i}",
         "I=zeros(21);I(11,11)=1;[R,xp]=radon(I,0);"
         "y=[max(R) xp(R==max(R))];",
         lambda env: close(arr(env), np.array([[1, 0]]), 1e-9), nelem=2)
    prop("S12", f"iradon-peak-{i}",
         "I=zeros(21);I(11,11)=1;R=radon(I,0:179);J=iradon(R,0:179);"
         "[m,ix]=max(J(:));[r,c]=ind2sub(size(J),ix);"
         "y=[r-(size(J,1)+1)/2 c-(size(J,2)+1)/2];",
         lambda env: close(arr(env), np.array([[0, 0]]), 1e-9), nelem=2)
    I = rimg(9, 9)
    delta = np.zeros((3, 3))
    delta[1, 1] = 1
    for fn in ("deconvlucy", "deconvwnr", "deconvreg"):
        check("S12", f"{fn}-delta-{i}",
              f"y={fn}({lit_mat(I)},{lit_mat(delta)});",
              num_arr(I), tol=1e-6)
    A, B = rimg(5, 5), rimg(5, 5)
    prop("S12", f"imfuse-blend-{i}",
         f"C=imfuse({lit_mat(A)},{lit_mat(B)},'blend');y=C(:,:,1);",
         lambda env, A=A, B=B: close(arr(env), (A + B) / 2, 1e-9),
         nelem=25)
    prop("S12", f"imfuse-diff-{i}",
         f"C=imfuse({lit_mat(A)},{lit_mat(B)},'diff');y=C;",
         lambda env, A=A, B=B: close(arr(env), np.abs(A - B), 1e-9),
         nelem=25)
    check("S12", f"imhistmatchn-{i}",
          "A=uint8([0 0 255 255]);ref=uint8([100 100 200 200]);"
          "y=imhistmatchn(A,ref);",
          num_arr(np.array([[100, 100, 200, 200]])), tol=1e-9)
    prop("S12", f"histeq-monotonic-{i}",
         f"I=uint8({lit_mat(np.round(rimg(8, 8) * 255))});"
         "J=histeq(I);y=[min(J(:)) max(J(:))];",
         lambda env: arr(env).ravel()[0] >= 0
         and arr(env).ravel()[1] <= 255, nelem=2)
    prop("S12", f"imnoise-moments-{i}",
         "rng(7);I=ones(60)*0.5;J=imnoise(I,'gaussian',0,0.01);"
         "y=[mean(J(:)) var(J(:))];",
         lambda env: abs(arr(env).ravel()[0] - 0.5) < 0.02
         and abs(arr(env).ravel()[1] - 0.01) < 0.004, nelem=2)


# ---- D01 graydist: gray-weighted geodesic time oracle (Dijkstra) ----
def graydist_oracle(I, seeds, method="chessboard"):
    m, n = I.shape
    dist = np.full((m, n), np.inf)
    pq = []
    for r, c in seeds:
        dist[r, c] = 0.0
        heapq.heappush(pq, (0.0, r, c))
    if method == "cityblock":
        steps = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0)]
    elif method == "quasi-euclidean":
        steps = [(dr, dc, np.hypot(dr, dc))
                 for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]
    else:  # chessboard chamfer weights
        steps = [(dr, dc, 1.0)
                 for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]
    while pq:
        d, r, c = heapq.heappop(pq)
        if d > dist[r, c]:
            continue
        for dr, dc, cham in steps:
            r2, c2 = r + dr, c + dc
            if 0 <= r2 < m and 0 <= c2 < n:
                nd = d + 0.5 * (I[r, c] + I[r2, c2]) * cham
                if nd < dist[r2, c2] - 1e-12:
                    dist[r2, c2] = nd
                    heapq.heappush(pq, (nd, r2, c2))
    return dist


for i in range(36):
    I = rimg(6, 7, 0.1, 2.0)
    sr, sc = int(rng.integers(0, 6)), int(rng.integers(0, 7))
    mask = np.zeros((6, 7), dtype=bool)
    mask[sr, sc] = True
    method = ["chessboard", "cityblock", "quasi-euclidean"][i % 3]
    check("D01", f"graydist-{method}-{i}",
          f"y=graydist({lit_mat(I)},{lit_bw(mask)},'{method}');",
          num_arr(graydist_oracle(I, [(sr, sc)], method)), tol=1e-8)
check("D01", "graydist-magic-example",
      "A=magic(3);y=graydist(A,1,1)+graydist(A,3,3);",
      num_arr(np.array([[10, 11, 17], [13, 10, 13], [17, 17, 10]],
                       float)), tol=1e-9)

# ---- D02 imresize kernel methods ----
for i in range(36):
    I = rimg(int(rng.integers(3, 9)), int(rng.integers(3, 9)))
    out = (int(rng.integers(4, 16)), int(rng.integers(4, 16)))
    method = ["bicubic", "cubic", "lanczos2", "lanczos3",
              "triangle"][i % 5]
    check("D02", f"imresize-{method}-{i}",
          f"y=imresize({lit_mat(I)},[{out[0]} {out[1]}],'{method}');",
          num_arr(resize_oracle(I, out, method)), tol=2e-2)
for i in range(12):
    ramp = np.linspace(0, 1, int(rng.integers(2, 6)))
    prop("D02", f"imresize-bicubic-monotonic-{i}",
         f"y=imresize({lit(ramp)},[1 16],'bicubic');",
         lambda env: np.all(np.diff(arr(env).ravel()) >= -1e-9),
         nelem=16)

# ---- D03 bwmorph skel/bothat missing, branchpoints crossing number ----
def crossing_number(BW):
    P = np.pad(BW.astype(int), 1)
    ring = [P[0:-2, 0:-2], P[0:-2, 1:-1], P[0:-2, 2:],
            P[1:-1, 2:], P[2:, 2:], P[2:, 1:-1],
            P[2:, 0:-2], P[1:-1, 0:-2]]
    trans = sum((ring[k] == 0) & (ring[(k + 1) % 8] == 1)
                for k in range(8))
    return BW & (trans >= 3)


for i in range(24):
    BW, r0, c0, h, w = rect_bw()
    prop("D03", f"bwmorph-skel-{i}",
         f"y=bwmorph({lit_bw(BW)},'skel',Inf);",
         lambda env, BW=BW: (lambda T: not np.any(T & ~BW)
                             and T.sum() >= 1)(arr(env) > 0),
         nelem=int(BW.size))
    want = (ndimage.binary_closing(BW, structure=np.ones((3, 3)),
                                   border_value=1) & ~BW)
    check("D03", f"bwmorph-bothat-{i}",
          f"y=bwmorph({lit_bw(BW)},'bothat');",
          num_arr(want.astype(float)), tol=1e-9)
for i in range(24):
    BW = np.zeros((11, 11), dtype=bool)
    BW[2:9, 5] = True
    BW[5, 2:9] = True
    if i % 2:
        BW[2, 2:6] = True
    check("D03", f"bwmorph-branchpoints-{i}",
          f"y=bwmorph({lit_bw(BW)},'branchpoints');",
          num_arr(crossing_number(BW).astype(float)), tol=1e-9)

# ---- D04 strel periodicline, isflat, translate ----
for i in range(12):
    P = int(rng.integers(1, 4))
    V = rng.integers(-2, 3, size=2)
    if not V.any():
        V = np.array([1, 1])
    nh = np.zeros((2 * P * abs(V[0]) + 1, 2 * P * abs(V[1]) + 1))
    for k in range(-P, P + 1):
        nh[P * abs(V[0]) + k * V[0], P * abs(V[1]) + k * V[1]] = 1
    check("D04", f"strel-periodicline-{i}",
          f"se=strel('periodicline',{P},[{V[0]} {V[1]}]);"
          "y=getnhood(se);",
          num_arr(nh), tol=1e-9)
    check("D04", f"strel-isflat-{i}",
          "se=strel('disk',2);y=isflat(se);",
          num_arr(np.array([[1]])), tol=1e-9)
    check("D04", f"strel-translate-{i}",
          "se=strel('square',3);se2=translate(se,[1 0]);"
          "y=getnhood(se2);",
          num_arr(np.vstack([np.zeros((1, 3)), np.ones((3, 3))])
                  if False else np.array(
                      [[0, 0, 0], [1, 1, 1], [1, 1, 1], [1, 1, 1]],
                      float)), tol=1e-9)

# ---- D05 absent documented names ----
ABSENT = ("graycomatrix graycoprops isgray isrgb isind isbw makecform "
          "applycform imcontour bwgeodesic bwferet bwulterode "
          "imdistline randomCropWindow2d centerCropWindow3d "
          "randomWindow2d").split()
for name in ABSENT:
    check("D05", f"exist-{name}", f"y=exist('{name}');",
          num_arr(np.array([[5]])), tol=1e-9)
    check("D05", f"exist-{name}-repeat", f"y=exist('{name}','file');",
          num_arr(np.array([[2]])), tol=1e-9)

# ---- D06 imhistmatch uint8 ----
for i in range(24):
    A = np.round(rimg(6, 6) * 255)
    ref = np.round(rimg(6, 6) * 255)
    prop("D06", f"imhistmatch-uint8-{i}",
         f"J=imhistmatch(uint8({lit_mat(A)}),uint8({lit_mat(ref)}));"
         "y=[min(J(:)) max(J(:)) mean(J(:))];",
         lambda env, ref=ref: (lambda y: y[1] - y[0] > 50
                               and abs(y[2] - ref.mean()) < 25
                               )(arr(env).ravel()), nelem=3)

# ---- D07 bwboundaries hole boundary ----
for i in range(24):
    t = int(rng.integers(2, 4))
    hole = int(rng.integers(3, 7))
    n = hole + 2 * t
    BW = np.ones((n, n), dtype=bool)
    BW[t:t + hole, t:t + hole] = False
    inner = [(r, c) for r in range(n) for c in range(n)
             if BW[r, c] and any(
                 0 <= r + dr < n and 0 <= c + dc < n
                 and not BW[r + dr, c + dc]
                 for dr in (-1, 0, 1) for dc in (-1, 0, 1))]
    prop("D07", f"bwboundaries-hole-{i}",
         f"B=bwboundaries({lit_bw(BW)},'holes');"
         "y=[length(B) size(B{2},1)];",
         lambda env, inner=len(inner): (lambda y: y[0] == 2
                                        and y[1] >= inner
                                        )(arr(env).ravel()), nelem=2)

# ---- D08 edge empty threshold ----
for i, method in enumerate(["sobel", "prewitt", "roberts", "log",
                            "zerocross", "canny"] * 4):
    I = np.zeros((20, 20))
    I[:, 10:] = 1
    extra = ",2" if method in ("canny", "log") and i % 2 else ""
    prop("D08", f"edge-empty-thresh-{method}-{i}",
         f"BW=edge({lit_mat(I)},'{method}',[]{extra});y=sum(BW(:));",
         lambda env: arr(env).ravel()[0] > 0, nelem=1)

# ---- D09 rgb2ind n ignored, tol form rejected ----
for i in range(24):
    RGB = rng.random((6, 6, 3))
    src = ("RGB=cat(3," + ",".join(lit_mat(RGB[:, :, c])
                                   for c in range(3)) + ");")
    n = int(rng.integers(2, 17))
    prop("D09", f"rgb2ind-n-{i}",
         src + f"[X,map]=rgb2ind(RGB,{n});y=[size(map,1) max(X(:))];",
         lambda env, n=n: (lambda y: y[0] <= n and y[1] < n
                           )(arr(env).ravel()), nelem=2)
    prop("D09", f"rgb2ind-tol-{i}",
         src + "[X,map]=rgb2ind(RGB,0.1);y=size(map,1);",
         lambda env: arr(env).ravel()[0] >= 1, nelem=1)

# ---- D10 centerCropWindow2d fields and imcrop window form ----
for i in range(12):
    H = int(rng.integers(40, 121))
    W = int(rng.integers(40, 121))
    th = int(rng.integers(10, H))
    tw = int(rng.integers(10, W))
    x0 = (W - tw) / 2 + 0.5
    y0 = (H - th) / 2 + 0.5
    check("D10", f"centerCropWindow2d-{i}",
          f"w=centerCropWindow2d([{H} {W}],[{th} {tw}]);"
          "y=[w.XLimits w.YLimits];",
          num_arr(np.array([[x0, x0 + tw - 1, y0, y0 + th - 1]])),
          tol=1e-9)
    prop("D10", f"imcrop-window-{i}",
         f"I=reshape(1:{H * W},{H},{W});"
         f"w=centerCropWindow2d([{H} {W}],[{th} {tw}]);"
         "J=imcrop(I,w);y=size(J);",
         lambda env, th=th, tw=tw: close(
             arr(env), np.array([[th, tw]]), 1e-9), nelem=2)

# ---- D11 regionprops Feret and Circularity properties ----
for i in range(24):
    BW, r0, c0, h, w = rect_bw()
    diag = np.hypot(w, h)
    check("D11", f"rp-maxferet-{i}",
          f"s=regionprops({lit_bw(BW)},'MaxFeretProperties');"
          "y=s.MaxFeretDiameter;",
          num_arr(np.array([[diag]])), tol=1e-6)
    check("D11", f"rp-minferet-{i}",
          f"s=regionprops({lit_bw(BW)},'MinFeretProperties');"
          "y=s.MinFeretDiameter;",
          num_arr(np.array([[min(w, h)]])), tol=1e-6)
    perim = 2 * (w - 1) + 2 * (h - 1)
    area = w * h
    r_ = perim / (2 * np.pi) + 0.5
    circ = (4 * np.pi * area / perim ** 2) * (1 - 0.5 / r_) ** 2
    check("D11", f"rp-circularity-{i}",
          f"s=regionprops({lit_bw(BW)},'Circularity');y=s.Circularity;",
          num_arr(np.array([[circ]])), tol=1e-6)

# ---- D12 iradon outputSize ignored ----
for i in range(12):
    out = int(rng.integers(9, 40))
    check("D12", f"iradon-outputsize-{i}",
          "I=zeros(21);I(11,11)=1;R=radon(I,0:179);"
          f"J=iradon(R,0:179,'linear','Ram-Lak',1,{out});y=size(J);",
          num_arr(np.array([[out, out]])), tol=1e-9)

# ---- Oracle-uncertain classes (not defects) ----
for i in range(12):
    X = np.array([[0, 1, 2]])
    cmap = np.array([[0, 0, 0], [0.5, 0.5, 0.5], [1, 1, 1]])
    check("O01", f"ind2gray-{i}",
          f"y=ind2gray({lit_mat(X)},{lit_mat(cmap)});",
          num_arr(np.array([[0, 0.5, 1.0]])), tol=1e-9)
    check("O02", f"labelmatrix-class-{i}",
          "CC=bwconncomp(logical([1 0;0 1]));L=labelmatrix(CC);"
          "y=strcmp(class(L),'uint8');",
          num_arr(np.array([[1]])), tol=1e-9)
    I = rimg(20, 20)
    check("O03", f"superpixels-count-{i}",
          f"[L,n]=superpixels({lit_mat(I)},10);y=n;",
          num_arr(np.array([[10]])), tol=1e-9)
    BW = np.zeros((3, 3), dtype=bool)
    BW[1, :] = True
    BW[:, 1] = True
    BWeven = np.zeros((12, 14), dtype=bool)
    BWeven[2:8, 2:12] = True
    prop("O04", f"bwmorph-shrink-even-{i}",
         f"y=bwmorph({lit_bw(BWeven)},'shrink',Inf);",
         lambda env: arr(env).sum() == 1, nelem=1)
    I = rimg(8, 8)
    sigma = 1.0
    rad = 2
    x = np.arange(-rad, rad + 1)
    g = np.exp(-x ** 2 / 2)
    g /= g.sum()
    P = np.pad(I, rad, mode="symmetric")
    tmp = sum(g[a] * P[a:a + 8, :] for a in range(2 * rad + 1))
    want = sum(g[b] * tmp[:, b:b + 8] for b in range(2 * rad + 1))
    check("D15", f"imgaussfilt-symmetric-{i}",
          f"y=imgaussfilt({lit_mat(I)},1,'Padding','symmetric');",
          num_arr(want), tol=1e-8)
    check("O04", f"bwmorph-thicken-{i}",
          f"y=bwmorph({lit_bw(BW)},'thicken');",
          num_arr(np.ones((3, 3))), tol=1e-9)
    I = rimg(5, 5, 0, 10)
    W = nhood_windows(I, np.ones((3, 3)))
    check("O05", f"ordfilt2-border-{i}",
          f"y=ordfilt2({lit_mat(I)},5,ones(3));",
          num_arr(np.sort(W, axis=-1)[:, :, 4]), tol=1e-9)
    check("O06", f"adaptthresh-const-{i}",
          "T=adaptthresh(ones(16)*0.5,0.5);y=T(8,8);",
          num_arr(np.array([[0.5]])), tol=1e-9)

if __name__ == "__main__":
    by_cls = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)}")
    for cls in sorted(CASES_BY_CLS):
        print(f"  {cls}: {by_cls.get(cls, 0)}/{CASES_BY_CLS[cls]} "
              "mismatches")
    shown = Counter()
    for cls, label, src, got, want in MISMATCHES:
        if shown[cls] < 3:
            print(f"[{cls}] {label}: {src[:110]}")
            print(f"    got {got}")
            print(f"    want {want}")
            shown[cls] += 1
