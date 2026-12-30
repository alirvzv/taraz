#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1140 differential fuzzer: image processing family (Lane 2).

Family choice: image processing had its last dedicated fuzz at step 326,
over 800 steps ago, while recent lanes were geometry 1135, categorical
1130, table 1126, optimization 1120, signal 1115, graph 1110, datetime
1105, sparse 1099, string/text 1016 and descriptive statistics 1036.
The family is large (141 im*/bw* names in the builtin table) and core
IE material (visual quality inspection: thresholding, morphology,
connected-component measurement with regionprops/bwlabel, filtering).
All probed core names exist; the question is form/option/class/semantics.

Oracle: SciPy ndimage (label, distance transforms, morphology reference
implemented by hand below) plus a hand model of documented MATLAB
semantics read this run from MathWorks pages:
- regionprops(BW,props): BW is a logical binary image; one struct per
  8-connected component, sorted left-to-right by top-left extremum;
  regionprops(CC,props) takes a bwconncomp struct, regionprops(L,props)
  a label matrix, regionprops('table',...) returns a table, and
  regionprops(BW,I,props) measures intensity properties in I.
- imfilter/imresize (and by the same documented rule imrotate,
  medfilt2, imgaussfilt, imdilate/imerode, padarray, imhistmatch,
  adapthisteq) return the same data type as the input image; im2uint8/
  im2uint16/im2int16/im2single return the named class.
- strel('disk',R,N): N=0 members are all pixels whose centres are no
  more than R from the origin; default N=4 is a periodic-line
  approximation of the same radius-R disk (neighbourhood 2R+1 wide).
  strel('ball',R,H) is a documented nonflat shape.  Morphological
  dilation pads with -Inf (0 for binary), erosion with +Inf (1);
  imdilate/imerode accept a 'same'/'full' PADOPT argument.
  bwhitmiss(BW,SE1,SE2) accepts strel objects.
- edge(I,method,threshold,direction): direction 'horizontal'/'vertical'
  /'both' for sobel/prewitt (roberts: '45'/'135'); [BW,thresh,Gx,Gy]
  returns directional gradients.
- bwareafilt(BW,n) keeps the n largest objects (n,'smallest' the n
  smallest; optional conn); bwareafilt(BW,[low high]) is the range form.
- psnr(A,ref): peak value is the maximum representable value of the
  class (255 for uint8, 65535 for uint16, 1 for double in [0,1]);
  psnr(A,ref,peakval) overrides it.
- psf2otf post-pads the PSF then circularly shifts its centre to (1,1);
  otf2psf is the inverse centring.  A centred delta PSF deconvolves to
  the identity image.
- imwarp(I,affine2d(T)): T is post-multiplied, translation in T(3,1:2);
  'FillValues' and 'OutputView' (imref2d) are documented options.
- imbinarize(I,'adaptive',...) thresholds with adaptthresh(I,...) at the
  same sensitivity/polarity: BW = I > T (the documented dark-polarity
  example is BW = imbinarize(I,T) with T from adaptthresh 'dark').
- Documented Image Processing Toolbox names probed for existence:
  bwmorph, bwmorph3, bwpack, bwunpack, phantom, superpixels,
  imhistmatchn, localtonemap, imlocalbrighten, imreducehaze,
  imnlmfilt, deconvblind, imfuse, impyramid, imresize3, imrotate3,
  radon, iradon, graydist, getneighbors, getsequence, multissim,
  imfindlines, lazysnapping, imshowpair, imregister, imregtform,
  estimateGeometricTransform2D, centerCropWindow2d, randomAffine2d.
- 'symmetric' padding is mirror reflection including the border pixel
  (Octave image: 'reflect' is the variant whose borders are not used);
  it is the only padding of stdfilt and an option of imfilter/medfilt2.
  imfilter defaults to correlation in both 'same' and 'full' output
  sizes; 'conv' flips the kernel.
- Established Taraz contracts from step 326 are NOT counted as defects:
  edge threshold is a fraction of the maximum gradient magnitude,
  imresize default method is bilinear, im2int16 maps [0,1] to
  [0,32767], wiener2 denominator max(var,noise).

Not asserted: display/plotting, exact error text, adaptthresh exact
threshold formula (only imbinarize consistency, monotonicity in
sensitivity, and range), histeq/adapthisteq exact binning (only
monotonicity, range, class), label2rgb exact colours, imfindcircles
detection quality, stochastic imnoise beyond zero-variance identity
and large-sample moments, registration/feature-detector quality.
"""
from collections import Counter

import numpy as np
from scipy import ndimage

import mr

SEED = 11401140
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
    return "[" + (";" if col else " ").join(fmt(x) for x in v) + "]"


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


def check_pred(cls, src, pred, want_desc, elements=1):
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


def rand_img(m=None, n=None, lo=0.0, hi=1.0):
    m = m or int(rng.integers(3, 8))
    n = n or int(rng.integers(3, 8))
    return rng.uniform(lo, hi, (m, n))


def rand_bw(m=None, n=None, p=0.35):
    m = m or int(rng.integers(4, 9))
    n = n or int(rng.integers(4, 9))
    return (rng.random((m, n)) < p).astype(float)


def label_oracle(bw, conn=8):
    st = np.ones((3, 3), int) if conn == 8 else np.array(
        [[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    lab, n = ndimage.label(bw > 0, structure=st)
    return lab, n


def areas_oracle(bw, conn=8):
    lab, n = label_oracle(bw, conn)
    return sorted(int((lab == k).sum()) for k in range(1, n + 1))


# ---------------------------------------------------------- arithmetic
for _ in range(90):
    A = rng.integers(0, 256, (4, 5)).astype(float)
    B = rng.integers(0, 256, (4, 5)).astype(float)
    a, b = mat(A), mat(B)
    check_num("arith", f"y=imadd(uint8({a}),uint8({b}));",
              np.clip(A + B, 0, 255))
    check_num("arith", f"y=imsubtract(uint8({a}),uint8({b}));",
              np.clip(A - B, 0, 255))
    check_num("arith", f"y=immultiply(uint8({a}),uint8({b}));",
              np.clip(A * B, 0, 255))
    check_num("arith", f"y=imabsdiff(uint8({a}),uint8({b}));", np.abs(A - B))
    k = float(rng.uniform(-2, 3))
    check_num("arith", f"y=imlincomb({fmt(k)},{a},2,{b},5);",
              k * A + 2 * B + 5)
    check_num("arith", f"y=imcomplement(uint8({a}));", 255 - A)
for _ in range(60):
    A = rand_img(4, 4)
    B = rand_img(4, 4) + 0.05
    check_num("arith", f"y=imdivide({mat(A)},{mat(B)});", A / B)
    check_num("arith", f"y=imcomplement({mat(A)});", 1 - A)
    check_num("arith", f"y=immultiply({mat(A)},3);", 3 * A)

# ---------------------------------------------------------- conversions
for _ in range(60):
    A = rand_img(4, 5, -0.2, 1.2)
    check_num("convert", f"y=im2uint8({mat(A)});",
              np.clip(np.round(A * 255), 0, 255))
    check_num("convert", f"y=im2uint16({mat(A)});",
              np.clip(np.round(A * 65535), 0, 65535))
    U = rng.integers(0, 256, (4, 5)).astype(float)
    check_num("convert", f"y=im2double(uint8({mat(U)}));", U / 255)
    check_num("convert", f"y=mat2gray({mat(A)});",
              (A - A.min()) / (A.max() - A.min()))
    lo, hi = sorted(rng.uniform(-0.1, 1.1, 2))
    check_num("convert", f"y=mat2gray({mat(A)},[{fmt(lo)} {fmt(hi)}]);",
              np.clip((A - lo) / (hi - lo), 0, 1))
for _ in range(50):
    rgb = rng.random((3, 4, 3))
    src = "cat(3,%s,%s,%s)" % (mat(rgb[:, :, 0]), mat(rgb[:, :, 1]),
                               mat(rgb[:, :, 2]))
    check_num("convert", f"y=rgb2gray({src});",
              0.2989 * rgb[:, :, 0] + 0.5870 * rgb[:, :, 1]
              + 0.1140 * rgb[:, :, 2], tol=2e-4)
    check_num("convert", f"y=hsv2rgb(rgb2hsv({src}));", rgb, tol=1e-6)
    check_num("convert", f"y=lab2rgb(rgb2lab({src}));", rgb, tol=1e-4)
    check_num("convert", f"y=xyz2rgb(rgb2xyz({src}));", rgb, tol=1e-6)
    check_num("convert", f"y=ycbcr2rgb(rgb2ycbcr({src}));", rgb, tol=1e-6)
check_num("convert", "y=rgb2lab(cat(3,1,0,0));",
          [[[53.2408, 80.0925, 67.2032]]], tol=1e-3)
check_num("convert", "y=rgb2xyz(cat(3,1,1,1));",
          [[[0.9505, 1.0, 1.0890]]], tol=1e-3)
for _ in range(40):
    A = rand_img(4, 4)
    n = int(rng.integers(2, 17))
    check_num("convert", f"[y,map]=gray2ind({mat(A)},{n});",
              np.minimum(n - 1, np.floor(A * n)))
    lv = np.sort(rng.random(3))
    want = 1 + (A > lv[0]) + (A > lv[1]) + (A > lv[2])
    check_num("convert", f"y=imquantize({mat(A)},{vec(lv)});", want)

# ------------------------------------------------- intensity / threshold
for _ in range(70):
    A = rand_img(4, 6)
    lo, hi = sorted(rng.random(2))
    gam = float(rng.uniform(0.4, 2.5))
    want = np.clip((A - lo) / (hi - lo), 0, 1) ** gam
    check_num("adjust", f"y=imadjust({mat(A)},[{fmt(lo)} {fmt(hi)}],[0 1],"
              f"{fmt(gam)});", want)
    check_num("adjust", f"y=imadjust({mat(A)},[0 1],[1 0]);", 1 - A)
    t = float(rng.random())
    check_num("adjust", f"y=imbinarize({mat(A)},{fmt(t)});", (A > t) * 1.0)
    check_num("adjust", f"y=im2bw({mat(A)},{fmt(t)});", (A > t) * 1.0)
for _ in range(50):
    # two well separated clusters: Otsu optimum is the valley, threshold
    # must separate the clusters (exact tie value not asserted)
    A = np.concatenate([rng.normal(0.2, 0.03, 60), rng.normal(0.8, 0.03, 60)])
    rng.shuffle(A)
    A = A.reshape(10, 12)
    check_pred("adjust", f"y=graythresh({mat(A)});",
               lambda t: 0.3 < float(np.asarray(t).ravel()[0]) < 0.7,
               "Otsu threshold in valley (0.3,0.7)")
    U = rng.integers(0, 256, (6, 7)).astype(float)
    counts = np.bincount(U.ravel().astype(int), minlength=256).astype(float)
    check_num("adjust", f"y=imhist(uint8({mat(U)}));", counts.reshape(-1, 1))
    p = counts[counts > 0] / counts.sum()
    check_num("adjust", f"y=entropy(uint8({mat(U)}));",
              [[-float(np.sum(p * np.log2(p)))]])
    B = rand_img(6, 7)
    check_num("adjust", f"y=immse({mat(B)},{mat(A[:6, :7])});",
              [[float(np.mean((B - A[:6, :7]) ** 2))]])
    check_num("adjust", f"y=psnr({mat(B)},{mat(A[:6, :7])});",
              [[10 * np.log10(1.0 / np.mean((B - A[:6, :7]) ** 2))]])
for _ in range(30):
    U = np.sort(rng.integers(0, 256, 40)).astype(float)
    src = vec(U)
    check_pred("adjust", f"y=histeq(uint8({src}));",
               lambda g: np.all(np.diff(np.asarray(g, float).ravel()) >= 0)
               and np.asarray(g).min() >= 0 and np.asarray(g).max() <= 255,
               "histeq monotone in [0,255]", elements=40)
    check_pred("adjust", f"y=imhistmatch({mat(U / 255)},[0 0 0 1]);",
               lambda g: set(np.round(np.asarray(g, float).ravel(), 9))
               <= {0.0, 1.0}, "histmatch values from reference", elements=40)

# ---------------------------------------------------------- fspecial
def gauss_kernel(m, n, s):
    y, x = np.mgrid[-(m // 2):m - m // 2, -(n // 2):n - n // 2]
    k = np.exp(-(x ** 2 + y ** 2) / (2 * s ** 2))
    k[k < np.finfo(float).eps * k.max()] = 0
    return k / k.sum()


for _ in range(40):
    m = int(rng.choice([3, 5, 7]))
    s = float(rng.uniform(0.5, 2.0))
    check_num("fspecial", f"y=fspecial('gaussian',{m},{fmt(s)});",
              gauss_kernel(m, m, s), tol=1e-6)
    check_num("fspecial", f"y=fspecial('average',{m});",
              np.ones((m, m)) / m ** 2)
    a = float(rng.uniform(0, 1))
    lap = np.array([[a, 1 - a, a], [1 - a, -4, 1 - a], [a, 1 - a, a]]) / (a + 1)
    check_num("fspecial", f"y=fspecial('laplacian',{fmt(a)});", lap)
    check_num("fspecial", f"y=fspecial('unsharp',{fmt(a)});",
              np.array([[-a, a - 1, -a], [a - 1, a + 5, a - 1],
                        [-a, a - 1, -a]]) / (a + 1))
check_num("fspecial", "y=fspecial('sobel');",
          [[1, 2, 1], [0, 0, 0], [-1, -2, -1]])
check_num("fspecial", "y=fspecial('prewitt');",
          [[1, 1, 1], [0, 0, 0], [-1, -1, -1]])
for _ in range(20):
    r = int(rng.integers(1, 6))
    check_pred("fspecial", f"y=fspecial('disk',{r});",
               lambda g: abs(np.asarray(g, float).sum() - 1) < 1e-9
               and np.allclose(g, np.flipud(g)) and np.allclose(g, np.fliplr(g)),
               "disk kernel sums to 1, symmetric", elements=(2 * r + 1) ** 2)
    ln = int(rng.choice([5, 9, 15]))
    check_num("fspecial", f"y=fspecial('motion',{ln},0);",
              np.ones((1, ln)) / ln, tol=1e-6)
    check_num("fspecial", f"y=fspecial('motion',{ln},90);",
              np.ones((ln, 1)) / ln, tol=1e-6)

# ---------------------------------------------------------- filtering
PAD = {"replicate": "edge", "symmetric": "symmetric", "circular": "wrap"}


def filter_oracle(A, h, mode="corr", pad="zero", shape="same"):
    hh = h if mode == "corr" else h[::-1, ::-1]
    pr, pc = hh.shape[0] // 2, hh.shape[1] // 2
    if shape == "full":
        P = np.pad(A, ((hh.shape[0] - 1, hh.shape[0] - 1),
                       (hh.shape[1] - 1, hh.shape[1] - 1)))
        return ndimage.correlate(P, hh, mode="constant")[
            hh.shape[0] - 1 - pr:hh.shape[0] - 1 - pr + A.shape[0]
            + hh.shape[0] - 1,
            hh.shape[1] - 1 - pc:hh.shape[1] - 1 - pc + A.shape[1]
            + hh.shape[1] - 1]
    if pad == "zero":
        return ndimage.correlate(A, hh, mode="constant", cval=0.0)
    if isinstance(pad, (int, float)):
        return ndimage.correlate(A, hh, mode="constant", cval=float(pad))
    P = np.pad(A, ((pr, pr), (pc, pc)), mode=PAD[pad])
    return ndimage.correlate(P, hh, mode="constant")[pr:pr + A.shape[0],
                                                    pc:pc + A.shape[1]]


for _ in range(45):
    A = rand_img(5, 6, -1, 2)
    h = rng.normal(0, 1, (3, 3))
    for pad in ["replicate", "circular"]:
        check_num("imfilter", f"y=imfilter({mat(A)},{mat(h)},'{pad}');",
                  filter_oracle(A, h, pad=pad))
    check_num("D-symmetric-pad", f"y=imfilter({mat(A)},{mat(h)},'symmetric');",
              filter_oracle(A, h, pad="symmetric"))
    check_num("imfilter", f"y=imfilter({mat(A)},{mat(h)},'conv');",
              filter_oracle(A, h, mode="conv"))
    check_num("imfilter", f"y=imfilter({mat(A)},{mat(h)});",
              filter_oracle(A, h))
    check_num("imfilter", f"y=imfilter({mat(A)},{mat(h)},'full');",
              filter_oracle(A, h, shape="full"))
    check_num("imfilter",
              f"y=imfilter({mat(A)},{mat(h)},'full','conv');",
              filter_oracle(A, h, mode="conv", shape="full"))
    check_num("imfilter", f"y=filter2({mat(h)},{mat(A)});",
              filter_oracle(A, h))
    check_num("imfilter", f"y=conv2({mat(A)},{mat(h)},'same');",
              filter_oracle(A, h, mode="conv"))
for _ in range(50):
    A = rand_img(5, 6)
    check_num("imfilter", f"y=medfilt2({mat(A)});",
              ndimage.median_filter(A, size=3, mode="constant", cval=0.0))
    check_num("D-symmetric-pad", f"y=medfilt2({mat(A)},[3 3],'symmetric');",
              ndimage.median_filter(A, size=3, mode="reflect"))
    check_num("imfilter", f"y=imboxfilt({mat(A)},3);",
              ndimage.uniform_filter(A, size=3, mode="nearest"))
    check_num("imfilter", f"y=imboxfilt({mat(A)},3,'Padding','circular');",
              ndimage.uniform_filter(A, size=3, mode="wrap"))
    s = float(rng.uniform(0.6, 1.8))
    fsz = 2 * int(np.ceil(2 * s)) + 1
    k = gauss_kernel(fsz, fsz, s)
    check_num("imfilter", f"y=imgaussfilt({mat(A)},{fmt(s)});",
              filter_oracle(A, k, pad="replicate"), tol=1e-6)
    amt = float(rng.uniform(0.2, 1.5))
    blur = filter_oracle(A, gauss_kernel(5, 5, 1.0), pad="replicate")
    check_num("imfilter",
              f"y=imsharpen({mat(A)},'Radius',1,'Amount',{fmt(amt)},"
              f"'Threshold',0);", A + amt * (A - blur), tol=1e-6)
    P = np.pad(A, 1, mode="edge")
    win = np.stack([P[i:i + 5, j:j + 6] for i in range(3) for j in range(3)])
    check_num("imfilter", f"y=rangefilt({mat(A)});",
              win.max(0) - win.min(0))
    # stdfilt documented padding is symmetric (mirror incl. border)
    Ps = np.pad(A, 1, mode="symmetric")
    wins = np.stack([Ps[i:i + 5, j:j + 6] for i in range(3) for j in range(3)])
    check_num("D-symmetric-pad", f"y=stdfilt({mat(A)});",
              wins.std(0, ddof=1))
    check_num("imfilter", f"y=ordfilt2({mat(A)},9,ones(3));",
              ndimage.maximum_filter(A, size=3, mode="constant", cval=0.0))
    check_num("imfilter", f"y=ordfilt2({mat(A)},1,ones(3));",
              ndimage.minimum_filter(A, size=3, mode="constant", cval=0.0))
check_num("imfilter", "y=wiener2(0.5*ones(5,5));", np.full((5, 5), 0.5))

# ---------------------------------------------------------- pad / geometry
for _ in range(50):
    A = rand_img(4, 5)
    pr, pc = int(rng.integers(1, 3)), int(rng.integers(1, 3))
    for mode in ["replicate", "symmetric", "circular"]:
        check_num("padarray",
                  f"y=padarray({mat(A)},[{pr} {pc}],'{mode}','both');",
                  np.pad(A, ((pr, pr), (pc, pc)), mode=PAD[mode]))
    check_num("padarray", f"y=padarray({mat(A)},[{pr} {pc}],7,'pre');",
              np.pad(A, ((pr, 0), (pc, 0)), constant_values=7))
    check_num("padarray", f"y=padarray({mat(A)},[{pr} {pc}],'post');",
              np.pad(A, ((0, pr), (0, pc))))
for _ in range(50):
    A = rand_img(6, 7)
    x = int(rng.integers(1, 4)); y0 = int(rng.integers(1, 4))
    w = int(rng.integers(0, 3)); h = int(rng.integers(0, 3))
    check_num("geometry", f"y=imcrop({mat(A)},[{x} {y0} {w} {h}]);",
              A[y0 - 1:y0 + h, x - 1:x + w])
    dx, dy = int(rng.integers(-2, 3)), int(rng.integers(-2, 3))
    want = np.zeros_like(A)
    ys = slice(max(0, dy), min(6, 6 + dy)); xs = slice(max(0, dx), min(7, 7 + dx))
    want[ys, xs] = A[ys.start - dy:ys.stop - dy, xs.start - dx:xs.stop - dx]
    check_num("geometry", f"y=imtranslate({mat(A)},[{dx} {dy}]);", want)
    ang = int(rng.choice([0, 90, 180, 270, -90]))
    check_num("geometry", f"y=imrotate({mat(A)},{ang});",
              np.rot90(A, (ang // 90) % 4))
for _ in range(40):
    A = rand_img(4, 5)
    scale = int(rng.choice([2, 3]))
    want = np.repeat(np.repeat(A, scale, 0), scale, 1)
    check_num("geometry", f"y=imresize({mat(A)},{scale},'nearest');", want)
    # bilinear upscale, pixel-centre mapping with edge clamp
    m, n = A.shape
    om, on = m * scale, n * scale
    yi = np.clip((np.arange(om) + 0.5) / scale - 0.5, 0, m - 1)
    xi = np.clip((np.arange(on) + 0.5) / scale - 0.5, 0, n - 1)
    want = ndimage.map_coordinates(A, np.meshgrid(yi, xi, indexing="ij"),
                                   order=1, mode="nearest")
    check_num("geometry", f"y=imresize({mat(A)},{scale},'bilinear');",
              want, tol=1e-6)
    check_num("geometry", f"y=size(imresize({mat(A)},0.5));",
              [[np.ceil(m * 0.5), np.ceil(n * 0.5)]])
for _ in range(30):
    m, n = int(rng.integers(4, 12)), int(rng.integers(4, 12))
    ang = float(rng.choice([15, 30, 45, 60, 75]))
    th = np.deg2rad(ang)
    want = [[int(np.ceil(m * abs(np.cos(th)) + n * abs(np.sin(th)))),
             int(np.ceil(m * abs(np.sin(th)) + n * abs(np.cos(th))))]]
    check_num("geometry", f"y=size(imrotate(ones({m},{n}),{fmt(ang)}));", want)
    check_num("geometry", f"y=size(imrotate(ones({m},{n}),{fmt(ang)},'crop'));",
              [[m, n]])

# ---------------------------------------------------------- morphology
def morph_oracle(A, nhood, op):
    """Flat dilation/erosion, origin floor((size+1)/2), pad -Inf/+Inf."""
    nh = np.asarray(nhood, bool)
    orr, occ = (nh.shape[0] - 1) // 2, (nh.shape[1] - 1) // 2
    offs = [(i - orr, j - occ) for i in range(nh.shape[0])
            for j in range(nh.shape[1]) if nh[i, j]]
    pad = -np.inf if op == "dilate" else np.inf
    P = np.pad(A, ((nh.shape[0], nh.shape[0]), (nh.shape[1], nh.shape[1])),
               constant_values=pad)
    if op == "dilate":
        offs = [(-di, -dj) for di, dj in offs]
    views = [P[nh.shape[0] + di:nh.shape[0] + di + A.shape[0],
               nh.shape[1] + dj:nh.shape[1] + dj + A.shape[1]]
             for di, dj in offs]
    return np.max(views, 0) if op == "dilate" else np.min(views, 0)


NHOODS = {
    "strel('square',3)": np.ones((3, 3), bool),
    "strel('diamond',1)": np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool),
    "strel('diamond',2)": np.array(
        [[0, 0, 1, 0, 0], [0, 1, 1, 1, 0], [1, 1, 1, 1, 1],
         [0, 1, 1, 1, 0], [0, 0, 1, 0, 0]], bool),
    "strel('line',3,0)": np.ones((1, 3), bool),
    "strel('line',3,90)": np.ones((3, 1), bool),
    "strel('rectangle',[2 3])": np.ones((2, 3), bool),
    "strel('disk',2,0)": np.array(
        [[0, 0, 1, 0, 0], [0, 1, 1, 1, 0], [1, 1, 1, 1, 1],
         [0, 1, 1, 1, 0], [0, 0, 1, 0, 0]], bool),
}
for _ in range(35):
    A = rand_img(5, 6)
    for expr, nh in NHOODS.items():
        check_num("morph", f"y=imdilate({mat(A)},{expr});",
                  morph_oracle(A, nh, "dilate"))
        check_num("morph", f"y=imerode({mat(A)},{expr});",
                  morph_oracle(A, nh, "erode"))
    expr, nh = "strel('square',3)", NHOODS["strel('square',3)"]
    opened = morph_oracle(morph_oracle(A, nh, "erode"), nh, "dilate")
    closed = morph_oracle(morph_oracle(A, nh, "dilate"), nh, "erode")
    check_num("morph", f"y=imopen({mat(A)},{expr});", opened)
    check_num("morph", f"y=imclose({mat(A)},{expr});", closed)
    check_num("morph", f"y=imtophat({mat(A)},{expr});", A - opened)
    check_num("morph", f"y=imbothat({mat(A)},{expr});", closed - A)
for expr, nh in NHOODS.items():
    check_num("morph", f"y=getnhood({expr});", nh.astype(float))


def reconstruct_oracle(marker, mask, conn=8):
    st = np.ones((3, 3), bool) if conn == 8 else np.array(
        [[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
    cur = np.minimum(marker, mask)
    while True:
        nxt = np.minimum(ndimage.grey_dilation(cur, footprint=st), mask)
        if np.array_equal(nxt, cur):
            return cur
        cur = nxt


for _ in range(40):
    A = rand_img(6, 6)
    marker = A * rng.random((6, 6))
    check_num("morph", f"y=imreconstruct({mat(marker)},{mat(A)});",
              reconstruct_oracle(marker, A))
    h = float(rng.uniform(0.05, 0.4))
    check_num("morph", f"y=imhmax({mat(A)},{fmt(h)});",
              reconstruct_oracle(A - h, A))
    check_num("morph", f"y=imhmin({mat(A)},{fmt(h)});",
              -reconstruct_oracle(-(A + h), -A))
    BW = rand_bw(6, 7)
    # imfill holes: background components not touching border, 4-conn bg
    lab, n = label_oracle(1 - BW, conn=4)
    border = set(np.unique(np.concatenate(
        [lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    filled = BW.copy()
    for k in range(1, n + 1):
        if k not in border:
            filled[lab == k] = 1
    check_num("morph", f"y=imfill({mat(BW)},'holes');", filled)
    lab8, n8 = label_oracle(BW, conn=8)
    keep = np.zeros_like(BW)
    for k in range(1, n8 + 1):
        if (lab8 == k).sum() >= 3:
            keep[lab8 == k] = 1
    check_num("morph", f"y=bwareaopen({mat(BW)},3);", keep)
    touch = set(np.unique(np.concatenate(
        [lab8[0], lab8[-1], lab8[:, 0], lab8[:, -1]]))) - {0}
    cleared = BW.copy()
    for k in touch:
        cleared[lab8 == k] = 0
    check_num("morph", f"y=imclearborder({mat(BW)});", cleared)
    # bwperim default connectivity is 4; outside the image is background
    cross = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
    eroded = ndimage.binary_erosion(BW > 0, structure=cross, border_value=0)
    check_num("D-bwperim-conn", f"y=bwperim({mat(BW)});", (BW > 0) & ~eroded)
    check_num("morph", f"y=bwperim({mat(BW)},4);", (BW > 0) & ~eroded)
    eroded8 = ndimage.binary_erosion(BW > 0, structure=np.ones((3, 3), bool),
                                     border_value=0)
    check_num("morph", f"y=bwperim({mat(BW)},8);", (BW > 0) & ~eroded8)
    rng_areas = [a for a in areas_oracle(BW) if 2 <= a <= 4]
    keep2 = np.zeros_like(BW)
    for k in range(1, n8 + 1):
        if 2 <= (lab8 == k).sum() <= 4:
            keep2[lab8 == k] = 1
    check_num("morph", f"y=bwareafilt({mat(BW)},[2 4]);", keep2)
    check_num("morph", f"y=bwpropfilt({mat(BW)},'Area',[2 4]);", keep2)

# ---------------------------------------------------------- labeling
for _ in range(60):
    BW = rand_bw(6, 8)
    for conn in (4, 8):
        lab, n = label_oracle(BW, conn)
        check_num("label", f"[L,k]=bwlabel({mat(BW)},{conn}); y=k;", [[n]])
        # partition: same-label relation, via sorted pixel counts per label
        check_pred("label", f"y=bwlabel({mat(BW)},{conn});",
                   lambda g, BW=BW, n=n: (
                       np.asarray(g).shape == BW.shape
                       and len(np.unique(np.asarray(g)[BW > 0])) == n
                       and np.all(np.asarray(g)[BW == 0] == 0)),
                   f"label partition, {n} objects", elements=BW.size)
    check_num("label", f"cc=bwconncomp({mat(BW)}); y=cc.NumObjects;",
              [[label_oracle(BW, 8)[1]]])
    check_num("label", f"cc=bwconncomp({mat(BW)},4); y=cc.NumObjects;",
              [[label_oracle(BW, 4)[1]]])
    # bwdist metrics vs scipy
    check_num("label", f"y=bwdist({mat(BW)});",
              ndimage.distance_transform_edt(BW == 0))
    check_num("label", f"y=bwdist({mat(BW)},'cityblock');",
              ndimage.distance_transform_cdt(BW == 0, metric="taxicab"))
    check_num("label", f"y=bwdist({mat(BW)},'chessboard');",
              ndimage.distance_transform_cdt(BW == 0, metric="chessboard"))
    # Euler number = objects(8) - holes(4-conn background interior)
    labb, nb = label_oracle(1 - BW, conn=4)
    border = set(np.unique(np.concatenate(
        [labb[0], labb[-1], labb[:, 0], labb[:, -1]]))) - {0}
    holes = nb - len(border)
    check_num("label", f"y=bweuler({mat(BW)});",
              [[label_oracle(BW, 8)[1] - holes]])
    check_num("label", f"y=bwarea(ones(4,5));", [[20.0]])
    # regionprops on a label matrix (documented L form)
    lab, n = label_oracle(BW, 8)
    if n >= 1:
        check_num("label",
                  f"s=regionprops({mat(lab.astype(float))},'Area');"
                  f" y=[length(s) sort([s.Area])];",
                  [[n] + areas_oracle(BW, 8)])
        cents = []
        for k in range(1, n + 1):
            ys, xs = np.nonzero(lab == k)
            cents.append([xs.mean() + 1, ys.mean() + 1])
        check_pred("label",
                   f"s=regionprops({mat(lab.astype(float))},'Centroid');"
                   f" y=reshape([s.Centroid],2,[])';",
                   lambda g, cents=cents: close(
                       np.array(sorted(np.asarray(g, float).tolist())),
                       np.array(sorted(cents)), 1e-9),
                   "label-matrix centroids", elements=2 * n)

# ---------------------------------------------------------- gradient / edge
SOBEL_X = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], float)
PREWITT_X = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]], float)
for _ in range(50):
    A = rand_img(5, 6)
    gx = filter_oracle(A, SOBEL_X, pad="replicate")
    gy = filter_oracle(A, SOBEL_X.T, pad="replicate")
    check_num("gradient", f"[gx,gy]=imgradientxy({mat(A)}); y=[gx gy];",
              np.hstack([gx, gy]))
    check_num("gradient", f"y=imgradient({mat(A)});", np.hypot(gx, gy))
    gx = filter_oracle(A, PREWITT_X, pad="replicate")
    gy = filter_oracle(A, PREWITT_X.T, pad="replicate")
    check_num("gradient",
              f"[gx,gy]=imgradientxy({mat(A)},'prewitt'); y=[gx gy];",
              np.hstack([gx, gy]))
    # edge with explicit threshold: monotone, subset relation
    check_pred("gradient",
               f"y=[sum(sum(edge({mat(A)},'sobel',0.05))) "
               f"sum(sum(edge({mat(A)},'sobel',0.5)))];",
               lambda g: np.asarray(g).ravel()[0] >= np.asarray(g).ravel()[1],
               "edge count nonincreasing in threshold")
check_num("gradient", "[g,d]=imgradient([0 0 0;1 1 1;2 2 2]); y=d(2,2);",
          [[-90.0]])
check_num("gradient", "[g,d]=imgradient([0 1 2;0 1 2;0 1 2]); y=d(2,2);",
          [[0.0]])

# ---------------------------------------------------------- misc surfaces
for _ in range(40):
    A = rand_img(5, 6)
    check_num("misc", f"y=integralImage({mat(A)});",
              np.pad(np.cumsum(np.cumsum(A, 0), 1), ((1, 0), (1, 0))))
    check_num("misc", f"y=checkerboard(2,2,3);",
              np.kron([[1, 0, 1], [0, 1, 0]], np.ones((2, 2))))
    cols = []
    for j in range(4):
        for i in range(3):
            cols.append(A[i:i + 3, j:j + 3].ravel(order="F"))
    check_num("misc", f"y=im2col({mat(A)},[3 3],'sliding');",
              np.array(cols).T)
    check_num("misc", f"y=imnoise({mat(A)},'gaussian',0,0);", A)
    check_num("misc", f"y=imnoise({mat(A)},'salt & pepper',0);", A)
    check_num("misc", f"y=imnoise({mat(A)},'speckle',0);", A)
    # hough: a full horizontal line peaks at theta=-90 (rho=-row) with
    # count = line length; single pixel peaks at 1 everywhere it votes
    check_pred("misc",
               "[H,T,R]=hough([zeros(4,9);ones(1,9);zeros(4,9)]);"
               " y=[max(H(:)) T(1) T(end)];",
               lambda g: close(g, [[9, -90, 89]], 1e-9),
               "hough peak 9, theta -90..89")
    break
for _ in range(30):
    A = rand_img(6, 6)
    check_num("misc", f"y=col2im(im2col({mat(A)},[2 2],'distinct'),[2 2],"
              f"[6 6],'distinct');", A)
    check_pred("misc", f"y=bwskel({mat(rand_bw(7, 7, 0.5))});",
               lambda g: set(np.unique(np.asarray(g, float))) <= {0.0, 1.0},
               "bwskel binary", elements=49)
    BW = rand_bw(6, 7)
    check_pred("misc", f"y=bwconvhull({mat(BW)});",
               lambda g, BW=BW: np.all(np.asarray(g, float)[BW > 0] > 0),
               "bwconvhull contains foreground", elements=BW.size)
    check_pred("misc", f"y=imsegkmeans({mat(np.where(BW > 0, 0.9, 0.1))},2);",
               lambda g, BW=BW: len(np.unique(np.asarray(g))) == 2
               and len(np.unique(np.asarray(g)[BW > 0])) == 1
               and len(np.unique(np.asarray(g)[BW == 0])) == 1,
               "imsegkmeans separates two levels", elements=BW.size)
for src in ["y=imfilter([1 2;3 4],ones(3),'bogus');",
            "y=fspecial('bogus');", "y=strel('bogus',3);",
            "y=edge([0 1;1 0],'bogus');", "y=imresize([1 2;3 4],2,'bogus');",
            "y=padarray([1 2],[1 1],'bogus');", "y=bwdist([1 0],'bogus');",
            "y=imnoise([0.5],'bogus');", "y=rgb2gray([1 2;3 4]);",
            "y=imbinarize([0.1 0.9],2);", "y=graythresh('abc');",
            "y=imdilate([1 0],strel('square',2));",
            "y=imadjust([0 1],[0.8 0.2],[0 1]);",
            "y=bwlabel([1 0],5);", "y=imgaussfilt([1 2;3 4],-1);"]:
    check_err("errors", src)

# ============================================================ defect surfaces
# D-regionprops-binary: logical BW must split into 8-connected components
for _ in range(120):
    BW = rand_bw(6, 8, 0.3)
    n = label_oracle(BW, 8)[1]
    if n < 2:
        continue
    check_num("D-regionprops-binary",
              f"s=regionprops(logical({mat(BW)}),'Area');"
              f" y=[length(s) sort([s.Area])];",
              [[n] + areas_oracle(BW, 8)])
    lab, _ = label_oracle(BW, 8)
    cents = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        cents.append([xs.mean() + 1, ys.mean() + 1])
    check_pred("D-regionprops-binary",
               f"s=regionprops(logical({mat(BW)}),'Centroid');"
               f" y=reshape([s.Centroid],2,[])';",
               lambda g, cents=cents: close(
                   np.array(sorted(np.asarray(g, float).tolist())),
                   np.array(sorted(cents)), 1e-9),
               "binary centroids per component", elements=2 * n)
# D-regionprops-forms: CC struct, 'table' format, intensity image
for _ in range(40):
    BW = rand_bw(6, 8, 0.3)
    n4 = label_oracle(BW, 4)[1]
    check_num("D-regionprops-forms",
              f"cc=bwconncomp(logical({mat(BW)}),4);"
              f" s=regionprops(cc,'Area'); y=[length(s) sort([s.Area])];",
              [[n4] + areas_oracle(BW, 4)])
    n8 = label_oracle(BW, 8)[1]
    check_num("D-regionprops-forms",
              f"t=regionprops('table',logical({mat(BW)}),'Area');"
              f" y=height(t);", [[n8]])
    I = rand_img(6, 8)
    lab, _ = label_oracle(BW, 8)
    means = sorted(float(I[lab == k].mean()) for k in range(1, n8 + 1))
    if n8 >= 1:
        check_num("D-regionprops-forms",
                  f"s=regionprops(logical({mat(BW)}),{mat(I)},"
                  f"'MeanIntensity'); y=sort([s.MeanIntensity]);",
                  [means], tol=1e-9)

# D-class-preserve: output class equals input class (documented)
UINT8_EXPRS = [
    "imfilter(uint8({A}),ones(3)/9)", "imresize(uint8({A}),2)",
    "imrotate(uint8({A}),30)", "medfilt2(uint8({A}))",
    "imgaussfilt(uint8({A}),1)", "imboxfilt(uint8({A}),3)",
    "imdilate(uint8({A}),strel('square',3))",
    "imerode(uint8({A}),strel('square',3))",
    "imopen(uint8({A}),strel('square',3))",
    "imclose(uint8({A}),strel('square',3))",
    "padarray(uint8({A}),[1 1])", "imtranslate(uint8({A}),[1 0])",
    "imcrop(uint8({A}),[1 1 2 2])", "imsharpen(uint8({A}))",
    "imhistmatch(uint8({A}),uint8({A}))", "adapthisteq(uint8({A}))",
    "imwarp(uint8({A}),affine2d(eye(3)))", "wiener2(uint8({A}))",
    "ordfilt2(uint8({A}),5,ones(3))", "imadjust(uint8({A}))",
    "histeq(uint8({A}))", "imnoise(uint8({A}),'gaussian',0,0)",
    "rgb2gray(uint8(cat(3,{A},{A},{A})))",
]
LOGICAL_EXPRS = [
    "imdilate(logical({B}),strel('square',3))",
    "imerode(logical({B}),strel('square',3))",
    "imopen(logical({B}),strel('square',3))",
    "imclose(logical({B}),strel('square',3))",
    "imfill(logical({B}),'holes')", "bwareaopen(logical({B}),2)",
    "imclearborder(logical({B}))", "bwperim(logical({B}))",
    "imcomplement(logical({B}))", "edge(logical({B}),'sobel')",
    "imresize(logical({B}),2,'nearest')",
]
for _ in range(6):
    A = rng.integers(0, 256, (5, 6)).astype(float)
    B = rand_bw(5, 6)
    for e in UINT8_EXPRS:
        check_num("D-class-preserve",
                  "y=double(strcmp(class(%s),'uint8'));" % e.format(A=mat(A)),
                  [[1.0]])
    for e in LOGICAL_EXPRS:
        check_num("D-class-preserve",
                  "y=double(strcmp(class(%s),'logical'));" % e.format(B=mat(B)),
                  [[1.0]])
    for fn, cls in [("im2uint8", "uint8"), ("im2uint16", "uint16"),
                    ("im2int16", "int16"), ("im2single", "single"),
                    ("im2double", "double")]:
        check_num("D-class-preserve",
                  f"y=double(strcmp(class({fn}({mat(A / 255)})),'{cls}'));",
                  [[1.0]])
    check_num("D-class-preserve",
              f"y=double(strcmp(class(imfilter(single({mat(A / 255)}),"
              f"ones(3)/9)),'single'));", [[1.0]])

# D-strel-disk: default disk radius R reaches R, neighbourhood 2R+1 wide
for r in range(0, 7):
    check_num("D-strel-disk", f"y=size(getnhood(strel('disk',{r})));",
              [[2 * r + 1, 2 * r + 1]])
    canvas = np.zeros((2 * r + 5, 2 * r + 5)); canvas[r + 2, r + 2] = 1
    check_pred("D-strel-disk",
               f"y=imdilate({mat(canvas)},strel('disk',{r}));",
               lambda g, r=r: np.asarray(g)[r + 2, 2 * r + 2] > 0
               and np.asarray(g)[2 * r + 2, r + 2] > 0,
               f"disk dilation reaches radius {r}", elements=canvas.size)
for _ in range(20):
    A = rand_img(7, 7)
    r = int(rng.integers(1, 4))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    nh = (xx ** 2 + yy ** 2) <= r ** 2
    check_num("D-strel-disk", f"y=imdilate({mat(A)},strel('disk',{r},0));",
              morph_oracle(A, nh, "dilate"))

# D-missing-names: documented IPT names must exist
MISSING = ["bwmorph", "bwmorph3", "bwpack", "bwunpack", "phantom",
           "superpixels", "imhistmatchn", "localtonemap",
           "imlocalbrighten", "imreducehaze", "imnlmfilt", "deconvblind",
           "imfuse", "impyramid", "imresize3", "imrotate3", "radon",
           "iradon", "graydist", "getneighbors", "getsequence",
           "multissim", "imfindlines", "lazysnapping", "imshowpair",
           "imregister", "imregtform", "estimateGeometricTransform2D",
           "centerCropWindow2d", "randomAffine2d"]
for name in MISSING:
    check_num("D-missing-names", f"y=exist('{name}');", [[5.0]])

# D-forms: documented argument forms of present functions
for _ in range(25):
    BW = rand_bw(6, 8, 0.35)
    areas = areas_oracle(BW, 8)
    if len(areas) >= 2 and areas.count(max(areas)) == 1 \
            and areas.count(min(areas)) == 1:
        lab, n = label_oracle(BW, 8)
        order = sorted(range(1, n + 1),
                       key=lambda k: -(lab == k).sum())
        keep = np.zeros_like(BW)
        keep[lab == order[0]] = 1
        check_num("D-forms", f"y=bwareafilt({mat(BW)},1);", keep)
        keep_s = np.zeros_like(BW)
        keep_s[lab == order[-1]] = 1
        check_num("D-forms", f"y=bwareafilt({mat(BW)},1,'smallest');", keep_s)
    A = rand_img(5, 6)
    check_num("D-forms", f"y=imdilate({mat(A)},strel('square',3),'full');",
              morph_oracle(np.pad(A, 1, constant_values=-np.inf),
                           np.ones((3, 3), bool), "dilate"))
    check_num("D-forms", f"y=imerode({mat(A)},strel('square',3),'full');",
              morph_oracle(np.pad(A, 1, constant_values=np.inf),
                           np.ones((3, 3), bool), "erode"))
check_num("D-forms", "y=size(getnhood(strel('ball',2,1)));", [[5.0, 5.0]])
check_num("D-forms",
          "y=bwhitmiss([1 0 1;0 1 0;1 0 1],"
          "strel('arbitrary',[1 0 1;0 1 0;1 0 1]),"
          "strel('arbitrary',[0 1 0;1 0 1;0 1 0]));",
          [[0, 0, 0], [0, 1, 0], [0, 0, 0]])
check_num("D-forms", "[o,h]=getneighbors(strel('diamond',1)); y=size(o);",
          [[5.0, 2.0]])
check_pred("D-forms", "y=length(decompose(strel('square',3)));",
           lambda g: float(np.asarray(g).ravel()[0]) >= 1,
           "decompose returns sequence")
check_num("D-forms", "y=getnhood(reflect(strel('line',3,45)));",
          [[1, 0, 0], [0, 1, 0], [0, 0, 1]])

# D-edge-forms: direction argument and Gx/Gy outputs
for _ in range(30):
    A = np.zeros((8, 8)); A[4:, :] = 1   # horizontal edge
    check_pred("D-edge-forms",
               f"y=edge({mat(A)},'sobel',[],'horizontal');",
               lambda g: np.asarray(g).sum() >= 8,
               "horizontal edge found", elements=64)
    check_pred("D-edge-forms",
               f"y=edge({mat(A)},'sobel',[],'vertical');",
               lambda g: np.asarray(g).sum() == 0,
               "no vertical edge in horizontal step", elements=64)
    B = np.zeros((8, 8)); B[:, 4:] = 1   # vertical edge
    check_pred("D-edge-forms",
               f"y=edge({mat(B)},'prewitt',[],'vertical');",
               lambda g: np.asarray(g).sum() >= 8,
               "vertical edge found", elements=64)
    I = rand_img(6, 6)
    gx = filter_oracle(I, SOBEL_X, pad="replicate")
    gy = filter_oracle(I, SOBEL_X.T, pad="replicate")
    check_num("D-edge-forms",
              f"[BW,t,Gx,Gy]=edge({mat(I)},'sobel'); y=[Gx Gy];",
              np.hstack([gx, gy]), tol=1e-6)

# D-imwarp: translation in T(3,1:2), FillValues
for _ in range(40):
    A = rand_img(5, 6)
    dx, dy = int(rng.integers(-2, 3)), int(rng.integers(-2, 3))
    want = np.zeros_like(A)
    ys = slice(max(0, dy), min(5, 5 + dy)); xs = slice(max(0, dx), min(6, 6 + dx))
    want[ys, xs] = A[ys.start - dy:ys.stop - dy, xs.start - dx:xs.stop - dx]
    check_num("D-imwarp",
              f"y=imwarp({mat(A)},affine2d([1 0 0;0 1 0;{dx} {dy} 1]));",
              want)
    check_num("D-imwarp",
              f"y=imwarp({mat(A)},affine2d([1 0 0;0 1 0;{dx} {dy} 1]),"
              f"'FillValues',9);", np.where(want == 0, 9, want)
              if np.all(A != 0) else want)
check_num("D-imwarp", "y=imwarp([1 2;3 4],affine2d([0 -1 0;1 0 0;0 0 1]));",
          [[2, 4], [1, 3]])

# D-psnr-peak: peak from class
for _ in range(40):
    U = rng.integers(0, 256, (5, 6)).astype(float)
    V = rng.integers(0, 256, (5, 6)).astype(float)
    mse = np.mean((U - V) ** 2)
    if mse == 0:
        continue
    check_num("D-psnr-peak", f"y=psnr(uint8({mat(U)}),uint8({mat(V)}));",
              [[10 * np.log10(255 ** 2 / mse)]])
    U16 = (U * 257)
    check_num("D-psnr-peak",
              f"y=psnr(uint16({mat(U16)}),uint16({mat(V * 257)}));",
              [[10 * np.log10(65535 ** 2 / np.mean((U16 - V * 257) ** 2))]])

# D-rotate-symmetry: symmetric input, any angle/method, symmetric output
for _ in range(40):
    A = rand_img(7, 7)
    A = (A + np.flipud(A) + np.fliplr(A) + np.rot90(A, 2)) / 4
    ang = float(rng.choice([15, 30, 45, 60]))
    meth = str(rng.choice(["nearest", "bilinear", "bicubic"]))
    check_pred("D-rotate-symmetry",
               f"y=imrotate({mat(A)},{fmt(ang)},'{meth}');",
               lambda g: np.allclose(g, np.flipud(g), atol=1e-9)
               and np.allclose(g, np.fliplr(g), atol=1e-9),
               "rotated symmetric image stays symmetric", elements=121)
    check_pred("D-rotate-symmetry",
               f"y=imrotate(ones(7,7),{fmt(ang)},'{meth}','crop');",
               lambda g: np.allclose(g, np.flipud(g), atol=1e-9)
               and np.allclose(g, np.fliplr(g), atol=1e-9)
               and abs(np.asarray(g)[3, 3] - 1) < 1e-9,
               "crop rotation of constant symmetric, centre 1", elements=49)

# adaptive threshold consistency (documented imbinarize/adaptthresh pair)
for _ in range(40):
    I = rand_img(16, 16)
    sens = float(rng.choice([0.2, 0.5, 0.8]))
    pol = str(rng.choice(["bright", "dark"]))
    check_pred("adaptive",
               f"I={mat(I)}; BW=imbinarize(I,'adaptive','Sensitivity',"
               f"{fmt(sens)},'ForegroundPolarity','{pol}');"
               f" T=adaptthresh(I,{fmt(sens)},'ForegroundPolarity','{pol}');"
               f" y=double(BW==(I>T));",
               lambda g: np.all(np.asarray(g) == 1),
               "imbinarize adaptive == I>adaptthresh", elements=256)
    check_pred("adaptive",
               f"I={mat(I)}; y=[sum(sum(imbinarize(I,'adaptive',"
               f"'Sensitivity',0.1))) sum(sum(imbinarize(I,'adaptive',"
               f"'Sensitivity',0.9)))];",
               lambda g: np.asarray(g).ravel()[0]
               <= np.asarray(g).ravel()[1],
               "higher sensitivity, not fewer foreground")

# deconvolution identity + psf/otf centring
for _ in range(25):
    A = rand_img(8, 8) + 0.1
    P = "0 0 0;0 1 0;0 0 0"
    check_num("deconv", f"y=deconvwnr({mat(A)},[{P}],0);", A, tol=1e-6)
    check_num("deconv", f"y=deconvlucy({mat(A)},[{P}]);", A, tol=1e-4)
    check_num("deconv", f"y=deconvreg({mat(A)},[{P}]);", A, tol=1e-4)
    check_num("deconv", f"y=edgetaper({mat(A)},[{P}]);", A, tol=1e-6)
    check_num("deconv", f"y=real(otf2psf(psf2otf([{P}],[8 8]),[3 3]));",
              [[0, 0, 0], [0, 1, 0], [0, 0, 0]], tol=1e-9)
check_num("deconv", "y=abs(psf2otf([0 0 0;0 1 0;0 0 0]));", np.ones((3, 3)))

if __name__ == "__main__":
    by = Counter(cls for cls, *_ in MISMATCHES)
    print("seed=%d cases=%d elements=%d mismatches=%d classes=%d"
          % (SEED, CASES, ELEMENTS, len(MISMATCHES), len(by)))
    for cls, n in sorted(by.items()):
        print("  %s: %d" % (cls, n))
        for _, repro, got, want in [m for m in MISMATCHES if m[0] == cls][:3]:
            print("    repro: %s\n      got %s want %s"
                  % (repro[:220], got, want))
