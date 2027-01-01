#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for issue #8: lawful synthetic demo data.

Real coursework scripts died first on imread('cameraman.tif') /
imread('coins.png') / imread('pout.tif') (14 of 29 first
failures in the 2026-12-29c remeasure).  MathWorks files are
not redistributed; ext/data/ ships original procedurally
generated substitutes (make_demo_data.py, seeded NumPy) with
the documented dimensions and broad intensity character, and
imread searches cwd, then the user's addpath folders, then
the bundled data folder.  Oracles here are the documented
dimensions (256x256 / 246x300 / 291x240), the separation
character the exercises assume (coins threshold 80 and Otsu,
pout low contrast, cameraman full range), hand-built TIFF
byte strings independent of the generator, and byte equality
between the shipped files and a fresh regeneration.
"""
import importlib.util
import os
import struct
import tempfile

import numpy as np

import mr
from mr import EvalError, run_source

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "ext", "data")
PASS = 0


def ok(src):
    global PASS
    res = run_source(src)
    PASS += 1
    return res


def bad(src):
    global PASS
    try:
        run_source(src)
    except EvalError:
        PASS += 1
        return
    raise AssertionError(f"expected EvalError: {src}")


def env(src):
    return ok(src).env


# --- bundled substitutes resolve from an empty cwd --------------
with tempfile.TemporaryDirectory() as empty:
    old = os.getcwd()
    os.chdir(empty)
    try:
        e = env("C = imread('cameraman.tif');"
                "K = imread('coins.png');"
                "P = imread('pout.tif');")
        cam, coins, pout = e["C"], e["K"], e["P"]
        assert cam.shape == (256, 256), cam.shape
        assert coins.shape == (246, 300), coins.shape
        assert pout.shape == (291, 240), pout.shape
        PASS += 3
        # intensity character the exercises assume
        assert cam.min() == 0 and cam.max() == 255
        assert 100 < cam.mean() < 165 and cam.std() > 40
        assert pout.min() >= 60 and pout.max() <= 200
        assert pout.max() - pout.min() <= 130  # low contrast
        fg, bg = coins[coins > 80], coins[coins <= 80]
        assert bg.max() < 80 < fg.min()        # clean threshold
        assert 150 < fg.mean() < 220
        PASS += 6
        e = env("I = imread('coins.png');"
                "level = graythresh(I);"
                "BW = imbinarize(I, level);"
                "[L, n] = bwlabel(imopen(BW, strel('disk', 3)));"
                "J = histeq(imread('pout.tif'));")
        assert 0.2 < float(np.asarray(e["level"]).ravel()[0]) < 0.7
        assert float(np.asarray(e["n"]).ravel()[0]) == 10
        # Taraz histeq preserves the data range (phase-345
        # contract); contrast shows as a wider std, not range
        assert e["J"].min() >= 74 and e["J"].max() <= 186
        assert e["J"].std() > pout.std()
        PASS += 4
        # 0..255 double scale: graythresh/imbinarize must not
        # clip to level 0 (the imread contract, issue #8)
        e = env("BW = imbinarize([0 40; 200 255], 0.5);"
                "g = graythresh([0 0 255 255]);")
        assert np.asarray(e["BW"], dtype=bool).tolist() == \
            [[False, False], [True, True]]
        assert 0.0 < float(np.asarray(e["g"]).ravel()[0]) < 1.0
        PASS += 2
        e = env("rng(7); N = imnoise(imread('cameraman.tif'),"
                " 'gaussian', 0, 0.01);"
                "rng(7); S = imnoise(imread('cameraman.tif'),"
                " 'salt & pepper', 0.05);")
        assert 100 < e["N"].mean() < 165 and e["N"].max() <= 255
        assert set(np.unique(e["S"])) >= {0.0, 255.0}
        PASS += 2
        # Gholam: rice.png حالا جایگزین مصنوعی خود تراز است (۲۵۶×۲۵۶)؛
        # پین نبودنش کهنه بود. peppers هنوز نیست و خطای صادقانه می‌دهد.
        e = env("I = imread('rice.png');")
        assert e["I"].shape == (256, 256)
        PASS += 1
        bad("I = imread('peppers.png');")
        # a name with a directory part is never redirected
        bad("I = imread('sub/cameraman.tif');")

        # --- the user's own file always wins -------------------
        with open("coins.png", "wb") as fh:   # user file in cwd
            fh.write(open(os.path.join(DATA, "pout.tif"),
                          "rb").read())
        e = env("K = imread('coins.png');")
        assert e["K"].shape == (291, 240)     # user's, not demo
        PASS += 1
        os.remove("coins.png")
        # corrupt user file errors; demo does not mask it
        with open("cameraman.tif", "wb") as fh:
            fh.write(b"II*\x00garbage")
        bad("C = imread('cameraman.tif');")
        os.remove("cameraman.tif")
        # addpath beats the bundled data, cwd beats addpath
        sub = os.path.join(empty, "mine")
        os.mkdir(sub)
        with open(os.path.join(sub, "coins.png"), "wb") as fh:
            fh.write(open(os.path.join(DATA, "pout.tif"),
                          "rb").read())
        e = env(f"addpath('{sub}'); K = imread('coins.png');")
        assert e["K"].shape == (291, 240)
        PASS += 1
    finally:
        os.chdir(old)

# --- provenance is in-band and regeneration is byte-exact -------
for name in ("cameraman.tif", "coins.png", "pout.tif"):
    blob = open(os.path.join(DATA, name), "rb").read()
    assert b"Taraz synthetic substitute" in blob, name
    assert b"Not MathWorks" in blob, name
    PASS += 2
spec = importlib.util.spec_from_file_location(
    "make_demo_data", os.path.join(DATA, "make_demo_data.py"))
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)
with tempfile.TemporaryDirectory() as regen:
    assert gen.main(["make_demo_data.py", regen]) == 0
    for name in ("cameraman.tif", "coins.png", "pout.tif"):
        assert open(os.path.join(regen, name), "rb").read() == \
            open(os.path.join(DATA, name), "rb").read(), name
        PASS += 1

# --- TIFF reader against hand-built bytes (not the generator) ---
def tiff(endian, tags, payload):
    """Minimal TIFF: header, one IFD, then payload bytes."""
    n = len(tags)
    ifd = struct.pack(endian + "H", n)
    for tag, typ, count, value in sorted(tags):
        size = {2: 1, 3: 2, 4: 4}[typ] * count
        if size <= 4:
            raw = struct.pack(endian + {3: "H", 4: "I"}[typ],
                              value).ljust(4, b"\x00")
        else:
            raw = struct.pack(endian + "I", value)
        ifd += struct.pack(endian + "HHI", tag, typ, count) + raw
    ifd += struct.pack(endian + "I", 0)
    head = (b"II" if endian == "<" else b"MM") + struct.pack(
        endian + "HI", 42, 8)
    return head + ifd + payload


def strip_at(n_tags):
    return 8 + 2 + n_tags * 12 + 4


# big-endian 16-bit gray, 2x3, white-is-zero photometric
pix = struct.pack(">6H", 0, 257 * 100, 257 * 255,
                  257 * 50, 257 * 200, 65535)
tags = [(256, 4, 1, 3), (257, 4, 1, 2), (258, 3, 1, 16),
        (259, 3, 1, 1), (262, 3, 1, 0), (273, 4, 1, strip_at(9)),
        (277, 3, 1, 1), (278, 4, 1, 2), (279, 4, 1, len(pix))]
img = mr._image_read_tiff("imread", tiff(">", tags, pix))
np.testing.assert_allclose(
    img, [[255, 155, 0], [205, 55, 0]], atol=1e-9)
PASS += 1
# little-endian PackBits gray 8-bit, 1x5: run of 200 x3, then 7, 9
pix = bytes([254, 200, 1, 7, 9])       # -2 => repeat 3; 1 => copy 2
tags = [(256, 4, 1, 5), (257, 4, 1, 1), (258, 3, 1, 8),
        (259, 3, 1, 32773), (262, 3, 1, 1),
        (273, 4, 1, strip_at(9)), (277, 3, 1, 1),
        (278, 4, 1, 1), (279, 4, 1, len(pix))]
img = mr._image_read_tiff("imread", tiff("<", tags, pix))
np.testing.assert_allclose(img, [[200, 200, 200, 7, 9]])
PASS += 1
# RGB chunky 8-bit -> BT.601 luma
pix = bytes([255, 0, 0, 0, 255, 0])
tags = [(256, 4, 1, 2), (257, 4, 1, 1), (258, 3, 1, 8),
        (259, 3, 1, 1), (262, 3, 1, 2), (273, 4, 1, strip_at(9)),
        (277, 3, 1, 3), (278, 4, 1, 1), (279, 4, 1, len(pix))]
img = mr._image_read_tiff("imread", tiff("<", tags, pix))
np.testing.assert_allclose(
    img, [[0.299 * 255, 0.587 * 255]], atol=1e-9)
PASS += 1
# unsupported compression is a clear error, never a crash
tags[3] = (259, 3, 1, 5)               # LZW
try:
    mr._image_read_tiff("imread", tiff("<", tags, pix))
    raise AssertionError("LZW TIFF must error")
except EvalError:
    PASS += 1

# --- packaging declarations carry the data ----------------------
setup_py = open(os.path.join(ROOT, "setup.py")).read()
assert "package_data" in setup_py and "data/*.tif" in setup_py \
    and "data/*.png" in setup_py
manifest = open(os.path.join(ROOT, "MANIFEST.in")).read()
assert "*.tif" in manifest and "*.png" in manifest
PASS += 2

print(f"test_compat_demodata8: {PASS} checks PASS")
