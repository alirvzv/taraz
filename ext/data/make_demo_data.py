#!/usr/bin/env python3
"""Generate Taraz's synthetic demo images (issue #8).

These are ORIGINAL, procedurally generated substitutes for the
MathWorks demo files of the same name.  No MathWorks pixel data
is used, copied, or approximated from the originals: every image
below is drawn from geometric shapes, gradients and seeded noise
with NumPy only, so the files are reproducible byte-for-byte and
ship under the repository's MIT licence.  Only the file names and
the documented dimensions / broad intensity character match the
MATLAB demo data, because real coursework scripts call
``imread('cameraman.tif')`` / ``imread('coins.png')`` /
``imread('pout.tif')`` and then threshold, equalise, filter or
segment whatever comes back:

- cameraman.tif  256x256 gray, full intensity range, edges and
  texture for filtering / noise / FFT exercises;
- coins.png      246x300 gray, bright disks on a dark ground so
  a fixed threshold of 80 and Otsu (graythresh) both separate
  foreground from background;
- pout.tif       291x240 gray, deliberately low contrast
  (range compressed to roughly 74..186) for histeq / imadjust
  exercises;
- rice.png       256x256 gray, elongated grains on a dark
  ground for segmentation exercises.

Each file also carries the provenance in-band: a TIFF
ImageDescription tag / PNG tEXt chunk stating it is a Taraz
synthetic substitute, not MathWorks data.

Run:  python3 make_demo_data.py [output-dir]
Default output dir is this file's own directory.
"""
import hashlib
import math
import os
import struct
import sys
import zlib

import numpy as np

PROVENANCE = (
    "Taraz synthetic substitute image, procedurally generated "
    "with NumPy (ext/data/make_demo_data.py). Not MathWorks "
    "data; only the file name and dimensions match the MATLAB "
    "demo file so coursework scripts run. MIT licence."
)


# ------------------------------------------------------------- helpers
def _grid(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    return yy, xx


def _smooth_noise(rng, h, w, scale):
    """Low-frequency noise: white noise with a Gaussian FFT
    low-pass of width `scale` cycles/image, unit std."""
    white = rng.standard_normal((h, w))
    fy = np.fft.fftfreq(h)[:, None] * h
    fx = np.fft.fftfreq(w)[None, :] * w
    kernel = np.exp(-(fx ** 2 + fy ** 2) / (2.0 * scale ** 2))
    out = np.real(np.fft.ifft2(np.fft.fft2(white) * kernel))
    return out / (out.std() + 1e-12)


def _blur(img, sigma):
    """Separable Gaussian blur with edge padding (NumPy only)."""
    radius = max(1, int(3 * sigma))
    x = np.arange(-radius, radius + 1, dtype=float)
    k = np.exp(-x ** 2 / (2.0 * sigma ** 2))
    k /= k.sum()
    padded = np.pad(img, ((0, 0), (radius, radius)), mode="edge")
    tmp = sum(k[i] * padded[:, i:i + img.shape[1]]
              for i in range(len(k)))
    padded = np.pad(tmp, ((radius, radius), (0, 0)), mode="edge")
    return sum(k[i] * padded[i:i + img.shape[0], :]
               for i in range(len(k)))


def _disk(yy, xx, cy, cx, r):
    return (yy - cy) ** 2 + (xx - cx) ** 2 <= r ** 2


def _ellipse(yy, xx, cy, cx, ry, rx):
    return ((yy - cy) / ry) ** 2 + ((xx - cx) / rx) ** 2 <= 1.0


def _segment(yy, xx, y0, x0, y1, x1, width):
    """Mask of a thick line segment (for the tripod legs)."""
    vy, vx = y1 - y0, x1 - x0
    t = ((yy - y0) * vy + (xx - x0) * vx) / (vy ** 2 + vx ** 2)
    t = np.clip(t, 0.0, 1.0)
    dy = yy - (y0 + t * vy)
    dx = xx - (x0 + t * vx)
    return dy ** 2 + dx ** 2 <= width ** 2


def _finish(img, rng, grain):
    img = img + rng.standard_normal(img.shape) * grain
    return np.clip(np.rint(img), 0, 255).astype(np.uint8)


# ------------------------------------------------------------- images
def cameraman():
    """256x256: sky, blocky skyline, ground, and an abstract
    geometric camera-on-tripod silhouette.  Original drawing;
    no element is traced from the MathWorks photograph."""
    rng = np.random.default_rng(20261229)
    h = w = 256
    yy, xx = _grid(h, w)
    # sky gradient with soft cloud noise
    img = 212.0 - 62.0 * (yy / h)
    img = img + 16.0 * _smooth_noise(rng, h, w, 5)
    # distant buildings: rectangles with a window grid
    buildings = [(96, 0, 196, 52, 128), (74, 196, 196, 256, 118),
                 (118, 40, 196, 96, 142), (106, 168, 196, 214, 136)]
    for top, left, bottom, right, tone in buildings:
        block = slice(top, bottom), slice(left, right)
        img[block] = tone + 7.0 * _smooth_noise(
            rng, bottom - top, right - left, 4)
        win_y, win_x = np.mgrid[top:bottom, left:right]
        windows = ((win_y % 14) < 7) & ((win_x % 12) < 6)
        region = img[block]
        region[windows] -= 34.0
        img[block] = region
    # ground
    ground = yy >= 196
    img[ground] = (98.0 - 40.0 * ((yy[ground] - 196) / 60.0)
                   + 9.0 * _smooth_noise(rng, h, w, 9)[ground])
    # abstract figure: head, coat trapezoid, camera box, tripod
    coat = (yy >= 108) & (yy <= 196) & \
        (np.abs(xx - 104) <= 16 + 0.22 * (yy - 108))
    img[coat] = 44.0 + 6.0 * _smooth_noise(rng, h, w, 7)[coat]
    head = _disk(yy, xx, 92, 104, 15)
    img[head] = 58.0
    img[_disk(yy, xx, 80, 104, 16) & (yy <= 88)] = 30.0  # hat brim
    camera = (yy >= 96) & (yy <= 122) & (xx >= 126) & (xx <= 162)
    img[camera] = 26.0
    img[_disk(yy, xx, 109, 162, 9)] = 16.0              # lens
    img[_disk(yy, xx, 109, 162, 4)] = 96.0              # lens glint
    for y1, x1 in [(206, 118), (206, 146), (206, 174)]:
        img[_segment(yy, xx, 122, 146, y1, x1, 2.2)] = 22.0
    img = _blur(img, 0.7)
    out = _finish(img, rng, 3.5)
    # guarantee the full-range character filtering demos assume
    out[0, 0] = 0
    out[0, -1] = 255
    return out


def coins():
    """246x300: ten bright disks (varied radii, radial shading,
    inner groove ring) on a dark textured ground.  Background
    stays below 70 and every disk pixel above 95, so both the
    classic fixed threshold (80) and Otsu separate cleanly."""
    rng = np.random.default_rng(20261230)
    h, w = 246, 300
    yy, xx = _grid(h, w)
    img = 42.0 + 10.0 * (xx / w) - 6.0 * (yy / h)
    img = img + 7.0 * _smooth_noise(rng, h, w, 6)
    # (cy, cx, radius); separated, fully inside the frame
    disks = [(42, 44, 30), (38, 122, 24), (46, 196, 32),
             (40, 264, 22), (118, 62, 34), (112, 150, 26),
             (122, 228, 30), (196, 48, 24), (192, 132, 32),
             (198, 222, 27)]
    for cy, cx, r in disks:
        dist = np.sqrt((yy - cy) ** 2 + (xx - cx) ** 2)
        mask = dist <= r
        shade = 222.0 - 62.0 * (dist / r) ** 2
        groove = np.abs(dist - 0.78 * r) <= 1.6
        shade = np.where(groove, shade - 38.0, shade)
        glint = np.exp(-(((yy - (cy - 0.35 * r)) ** 2
                          + (xx - (cx - 0.35 * r)) ** 2)
                         / (2.0 * (0.28 * r) ** 2)))
        shade = shade + 26.0 * glint
        img[mask] = shade[mask]
        rim = (dist > r) & (dist <= r + 2.0)
        img[rim] = np.minimum(img[rim], 30.0)  # contact shadow
    img = _blur(img, 0.6)
    return _finish(img, rng, 2.5)


def pout():
    """291x240: soft abstract tonal blobs compressed into a
    narrow low-contrast range (74..186), the character the
    histeq / imadjust exercises rely on.  No face is drawn."""
    rng = np.random.default_rng(20261231)
    h, w = 291, 240
    yy, xx = _grid(h, w)
    img = 132.0 - 26.0 * (yy / h) + 10.0 * (xx / w)
    img = img + 15.0 * _smooth_noise(rng, h, w, 4)
    blobs = [(96, 120, 74, 58, 34), (210, 118, 84, 92, -26),
             (70, 52, 46, 40, -18), (66, 192, 42, 38, 20),
             (150, 120, 30, 44, 16), (252, 60, 40, 52, 14)]
    for cy, cx, ry, rx, delta in blobs:
        mask = _ellipse(yy, xx, cy, cx, ry, rx)
        soft = _blur(mask.astype(float), 9)
        img = img + delta * soft
    img = _blur(img, 1.1)
    img = img + rng.standard_normal(img.shape) * 1.6
    # compress to the documented low-contrast band, exactly
    lo, hi = 74.0, 186.0
    img = lo + (img - img.min()) * (hi - lo) / (img.max() - img.min())
    return np.clip(np.rint(img), 0, 255).astype(np.uint8)


# ------------------------------------------------------------- writers
def write_png(path, img):
    h, w = img.shape

    def chunk(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload)
                              & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + img[row].tobytes() for row in range(h))
    data = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0,
                                         0, 0, 0))
            + chunk(b"tEXt", b"Description\x00"
                    + PROVENANCE.encode("ascii"))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(data)


def write_tiff(path, img):
    """Baseline little-endian TIFF, one strip, 8-bit gray,
    photometric 1 (black is zero), ImageDescription provenance."""
    h, w = img.shape
    desc = PROVENANCE.encode("ascii") + b"\x00"
    # header(8) + IFD(2 + n*12 + 4); description then pixels
    entries = []  # (tag, type, count, value-or-offset placeholder)
    n = 10
    ifd_size = 2 + n * 12 + 4
    desc_off = 8 + ifd_size
    pix_off = desc_off + len(desc)
    if pix_off % 2:
        pix_off += 1
        desc += b"\x00"
    short, long_, ascii_ = 3, 4, 2
    entries = [
        (256, long_, 1, w),            # ImageWidth
        (257, long_, 1, h),            # ImageLength
        (258, short, 1, 8),            # BitsPerSample
        (259, short, 1, 1),            # Compression: none
        (262, short, 1, 1),            # Photometric: black=0
        (270, ascii_, len(desc), desc_off),   # ImageDescription
        (273, long_, 1, pix_off),      # StripOffsets
        (277, short, 1, 1),            # SamplesPerPixel
        (278, long_, 1, h),            # RowsPerStrip
        (279, long_, 1, w * h),        # StripByteCounts
    ]
    out = [struct.pack("<2sHI", b"II", 42, 8),
           struct.pack("<H", n)]
    for tag, typ, count, value in entries:
        if typ == short and count == 1:
            packed = struct.pack("<H", value) + b"\x00\x00"
        else:
            packed = struct.pack("<I", value)
        out.append(struct.pack("<HHI", tag, typ, count) + packed)
    out.append(struct.pack("<I", 0))   # no next IFD
    out.append(desc)
    out.append(img.tobytes())
    with open(path, "wb") as fh:
        fh.write(b"".join(out))



def rice():
    """256x256: elongated grains (rotated ellipses) scattered on a
    darker ground with light noise -- the role of MATLAB's rice
    demo image for segmentation exercises, drawn from shapes."""
    rng = np.random.default_rng(20261230)
    h = w = 256
    img = 72.0 + 8.0 * _smooth_noise(rng, h, w, 6)
    yy, xx = _grid(h, w)
    for _ in range(150):
        cy, cx = rng.uniform(0, h), rng.uniform(0, w)
        length = rng.uniform(9.0, 22.0)
        width = rng.uniform(3.0, 5.5)
        theta = rng.uniform(0.0, math.pi)
        tone = rng.uniform(165.0, 225.0)
        reach = int(length) + 2
        y0, y1 = max(0, int(cy) - reach), min(h, int(cy) + reach + 1)
        x0, x1 = max(0, int(cx) - reach), min(w, int(cx) + reach + 1)
        if y1 <= y0 or x1 <= x0:
            continue
        dy = yy[y0:y1, x0:x1] - cy
        dx = xx[y0:y1, x0:x1] - cx
        along = dx * math.cos(theta) + dy * math.sin(theta)
        across = -dx * math.sin(theta) + dy * math.cos(theta)
        inside = (along / (length / 2.0)) ** 2 \
            + (across / (width / 2.0)) ** 2 <= 1.0
        patch = img[y0:y1, x0:x1]
        patch[inside] = tone + 6.0 * rng.standard_normal(
            int(inside.sum()))
        img[y0:y1, x0:x1] = patch
    img += 3.0 * rng.standard_normal((h, w))
    return np.clip(img, 0, 255).astype(np.uint8)

IMAGES = [("cameraman.tif", cameraman, write_tiff),
          ("coins.png", coins, write_png),
          ("pout.tif", pout, write_tiff),
          ("rice.png", rice, write_png)]


def main(argv):
    outdir = argv[1] if len(argv) > 1 else os.path.dirname(
        os.path.abspath(__file__))
    os.makedirs(outdir, exist_ok=True)
    for name, make, write in IMAGES:
        img = make()
        path = os.path.join(outdir, name)
        write(path, img)
        blob = open(path, "rb").read()
        print(f"{name}: shape={img.shape} min={img.min()} "
              f"max={img.max()} mean={img.mean():.2f} "
              f"std={img.std():.2f} bytes={len(blob)} "
              f"sha256={hashlib.sha256(blob).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
