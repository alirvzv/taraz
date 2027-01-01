#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 694 Image Acquisition Toolbox core (Lane 2).

"Image Acquisition" appears zero times in PHASES-fa.md.
Builtins 5465 at lane start; absence of all 24 names
verified against mr.BUILTINS before building; this file
adds exactly 24.  Contracts from official MathWorks pages:
imaqhwinfo reports available hardware/adaptors,
videoinput(adaptor[,deviceID[,format]]) creates the object
(DeviceID default 1, VideoResolution [width height]),
getdata/peekdata/getsnapshot acquire frames, triggerconfig
configures immediate/manual/hardware triggering,
triggerinfo lists configurations, getselectedsource,
islogging/isrunning, flushdata, imaqmontage, chunkDataInfo
(since R2024a), commands (GigE/GenICam), imaqfind,
imaqreset, imaqregister, stoppreview/closepreview,
imaqhelp, imaqmem (FrameMemoryLimit/Used), imaqsupport,
imageAcquisitionExplorer (replacing removed imaqtool).
Core: state registry, adaptor/device/format/ROI/trigger/
colorspace validation, deterministic simulated frames
instead of hardware (pixel row r col c band b frame k,
0-based: mod(3(r+1)+5(c+1)+7b+11k,256)), frame buffer for
getdata/peekdata/flushdata, ROI crop.  Seeded fuzz (three
seeds) against an independent pure-Python analytic
reference.  Twenty undocumented names rejected (including
videoinputinfo and removed imaqtool).  Deviations D1-D8 in
fuzz694-fa.md; D1/D3/D6/D8 pinned expectedFailure here,
D2/D4/D5/D7 pins removed in step 697 because those
contracts now pass (ext_compat697.py).
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("imaqhwinfo imaqfind videoinput getsnapshot "
         "stoppreview closepreview triggerconfig triggerinfo "
         "imaqreset imaqmem getdata peekdata flushdata "
         "islogging isrunning getselectedsource imaqmontage "
         "imaqregister imageAcquisitionExplorer imaqhelp "
         "imaqcallback chunkDataInfo commands "
         "imaqsupport").split()
# Gholam step1522: dropped from REJECTED (later built for documented use): closePreview
REJECTED = ("videoinputinfo imaqtool IMAQHWINFO imaqHwinfo "
            "videoInput getSnapshot stopPreview "
            "triggerConfig triggerInfo imaqReset imaqMem "
            "getData peekData flushData isLogging isRunning "
            "getSelectedSource imaqMontage "
            "imaqRegister").split()


def env(src):
    return mr.run_source(src).env


def get(e, key="s"):
    return np.asarray(e[key], dtype=float)


# ---- independent analytic reference ----
def ref_frame(roi, bands, k):
    x, y, w, h = roi
    img = np.zeros((h, w, bands))
    for r in range(h):
        for c in range(w):
            for b in range(bands):
                img[r, c, b] = (3 * (y + r + 1)
                                + 5 * (x + c + 1)
                                + 7 * b + 11 * k) % 256
    return img[:, :, 0] if bands == 1 else img


def ref_stack(roi, bands, ks):
    imgs = [ref_frame(roi, bands, k) for k in ks]
    axis = 2 if bands == 1 else 3
    return np.stack(imgs, axis=axis)


class TestFuzz694(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NAMES), 24)
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 19)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NAMES:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_documented_examples(self):
        # adaptor discovery; default DeviceID 1; resolution
        e = env("info=imaqhwinfo(); "
                "v=videoinput('winvideo'); "
                "s=[numel(info.InstalledAdaptors) v.DeviceID "
                "v.VideoResolution];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [6, 1, 640, 480])
        # snapshot shape HxWx3; mono is HxW; ROI crops
        e = env("v=videoinput('winvideo',1,'RGB24_8x6'); "
                "a=getsnapshot(v); "
                "w=videoinput('gige',1,'Mono8_8x6'); "
                "w.ROIPosition=[2 1 4 3]; b=getsnapshot(w); "
                "s=[size(a,1) size(a,2) size(a,3) "
                "size(b,1) size(b,2)];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [6, 8, 3, 3, 4])
        # frame 0 pixel truth: (0,0,band0)=3+5=8
        e = env("v=videoinput('winvideo',1,'RGB24_8x6'); "
                "a=getsnapshot(v); s=[a(1,1,1) a(1,1,2) "
                "a(2,1,1)];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [8, 15, 11])
        # getdata/peekdata/flushdata buffer accounting
        e = env("v=videoinput('winvideo',1,'Mono8_8x6'); "
                "f=getdata(v,3); p=peekdata(v,2); "
                "q=flushdata(v); s=[size(f,3) size(p,3) q];")
        np.testing.assert_allclose(get(e).ravel(), [3, 2, 2])
        # trigger config + info; source; memory struct
        e = env("v=videoinput('gige'); "
                "c=triggerconfig(v,'manual'); "
                "src=getselectedsource(v); m=imaqmem(); "
                "s=[strcmp(c.TriggerType,'manual') "
                "numel(triggerinfo(v)) src.Selected "
                "m.FrameMemoryLimit>0 isrunning(v) "
                "islogging(v)];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [1, 3, 1, 1, 0, 0])
        # validation errors
        for src in ("v=videoinput('bogus');",
                    "v=videoinput('winvideo',0);",
                    "v=videoinput('winvideo',1,'bad format!');",
                    "v=videoinput('winvideo',1,'RGB24_8x6'); "
                    "v.ROIPosition=[7 0 4 3]; getsnapshot(v);",
                    "v=videoinput('winvideo'); "
                    "triggerconfig(v,'bogus');",
                    "v=videoinput('winvideo'); "
                    "triggerconfig(v,'hardware');",
                    "v=videoinput('winvideo'); commands(v);",
                    "v=videoinput('winvideo'); getdata(v,0);"):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0
        for seed in (694, 1694, 2694):
            rng = random.Random(seed)
            for case in range(120):
                adaptor = rng.choice(
                    ["winvideo", "linuxvideo", "gige",
                     "gentl", "dcam", "macvideo"])
                mono = rng.random() < 0.5
                w = rng.randint(4, 16)
                h = rng.randint(3, 12)
                fmt = (f"Mono8_{w}x{h}" if mono
                       else f"RGB24_{w}x{h}")
                bands = 1 if mono else 3
                roi_w = rng.randint(1, w)
                roi_h = rng.randint(1, h)
                roi = [rng.randint(0, w - roi_w),
                       rng.randint(0, h - roi_h),
                       roi_w, roi_h]
                n = rng.randint(1, 5)
                m = rng.randint(1, 4)
                e = env(
                    f"v=videoinput('{adaptor}',1,'{fmt}'); "
                    f"v.ROIPosition=[{roi[0]} {roi[1]} "
                    f"{roi[2]} {roi[3]}]; "
                    "a=getsnapshot(v); "
                    f"f=getdata(v,{n}); "
                    f"p=peekdata(v,{m}); "
                    "q=flushdata(v); "
                    "b=getsnapshot(v); s=q;")
                cases += 1
                # snapshot frame 0, getdata frames 1..n,
                # peekdata frames n+1..n+m (buffered),
                # flush returns m, snapshot frame n+m+1
                checks = [
                    (get(e, "a"), ref_frame(roi, bands, 0)),
                    (get(e, "f"),
                     ref_stack(roi, bands,
                               range(1, n + 1))),
                    (get(e, "p"),
                     ref_stack(roi, bands,
                               range(n + 1, n + m + 1))),
                    (get(e, "b"),
                     ref_frame(roi, bands, n + m + 1)),
                ]
                for got, want in checks:
                    elements += want.size
                    if got.shape != want.shape or \
                            not np.allclose(got, want):
                        mismatches += 1
                elements += 1
                if get(e).ravel()[0] != m:
                    mismatches += 1
        print(f"fuzz694 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 300)
        self.assertGreaterEqual(elements, 3000)

    # ---- D1-D8 pins (documented ideal, currently failing) ----
    @unittest.expectedFailure
    def test_d1_handle_live_props(self):
        e = env("v=videoinput('winvideo',1,'Mono8_8x6'); "
                "getsnapshot(v); s=v.FramesAcquired;")
        np.testing.assert_allclose(get(e).ravel(), [1])


    @unittest.expectedFailure
    def test_d3_real_hardware_list(self):
        # imaqhwinfo lists system hardware, not simulated
        e = env("info=imaqhwinfo(); "
                "s=numel(info.InstalledAdaptors);")
        np.testing.assert_allclose(get(e).ravel(), [0])



    @unittest.expectedFailure
    def test_d6_videodevice_dotted(self):
        e = env("s=imaq.VideoDevice('winvideo'); s=1;")
        np.testing.assert_allclose(get(e).ravel(), [1])


    @unittest.expectedFailure
    def test_d8_dotted_method(self):
        e = env("v=videoinput('winvideo',1,'Mono8_8x6'); "
                "img=v.getsnapshot(); s=size(img,1);")
        np.testing.assert_allclose(get(e).ravel(), [6])


if __name__ == "__main__":
    unittest.main()
