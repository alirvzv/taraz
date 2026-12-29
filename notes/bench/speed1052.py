#!/usr/bin/env python3
"""Step 1052 bench: small-fft dispatch, redundant-length forms.

Same script, same inputs, interleaved in one process: the pre
arm is the captured predecessor builtin (mr._speed1052_originals,
i.e. steps 1012/1017/1022/1027 over the core) called with the
original arguments; the post arm is the seated wrapper
(mr.BUILTINS) with the identical arguments. CPU time
(process_time), median of 15 rounds x 3000 calls, arm order
rotated per round. Also prints the one-argument decomposition
(pocketfft c2c direct, snap alone, NumPy fft) that shows the
remaining gap to NumPy is _snap_tiny, not dispatch. Run from
the repo root.
"""
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

import numpy as np

import mr

PREV = mr._speed1052_originals
POST = mr.BUILTINS
CALLS = 3000
ROUNDS = 15


def interleaved(fns):
    for f in fns.values():
        f()
    data = {k: [] for k in fns}
    keys = list(fns)
    for r in range(ROUNDS):
        order = keys[r % len(keys):] + keys[:r % len(keys)]
        for k in order:
            f = fns[k]
            t0 = time.process_time()
            for _ in range(CALLS):
                f()
            data[k].append((time.process_time() - t0)
                           / CALLS * 1000)
    return {k: statistics.median(v) for k, v in data.items()}


def main():
    from scipy.fft._pocketfft import pypocketfft as pp
    snap = mr._snap_tiny
    for n in (64, 256, 1024):
        x = np.sin(np.arange(1, n + 1, dtype=float)).reshape(1, n)
        nn = np.array([[float(n)]])
        one = np.array([[1.0]])
        two = np.array([[2.0]])
        empty = np.empty((0, 0))
        siz = np.array([[1.0, float(n)]])
        z0 = pp.c2c(x, (1,), True, 0)
        forms = {
            "fft(x)": [x],
            "fft(x,n)": [x, nn],
            "fft(x,[],2)": [x, empty, two],
            "fft(x,n,2)": [x, nn, two],
            "ifft(x,n)": [x, nn],
            "fft2(x,1,n)": [x, one, nn],
            "fftn(x,[1 n])": [x, siz],
        }
        # Bit-equality of pre/post on every form, checked
        # before timing so a wrong fast path fails the bench.
        for form, args in forms.items():
            name = form.split("(")[0]
            got = POST[name](None, args)
            ref = PREV[name](None, args)
            assert got.shape == ref.shape, form
            assert np.array_equal(
                np.asarray(got).view(np.float64),
                np.asarray(ref).view(np.float64)), form
        fns = {}
        for form, args in forms.items():
            name = form.split("(")[0]
            fns["pre " + form] = (
                lambda name=name, args=args:
                PREV[name](None, args))
            fns["post " + form] = (
                lambda name=name, args=args:
                POST[name](None, args))
        fns["numpy fft"] = lambda: np.fft.fft(x, axis=1)
        fns["c2c direct"] = lambda: pp.c2c(x, (1,), True, 0)
        fns["snap alone"] = lambda: snap(z0.copy())
        res = interleaved(fns)
        print(f"n={n} (ms/call, median of {ROUNDS} x {CALLS})")
        for form in forms:
            pre, post = res["pre " + form], res["post " + form]
            print(f"  {form:16s} pre {pre:.5f}  post {post:.5f}"
                  f"  ({post / pre:.2f}x)")
        print(f"  {'numpy fft':16s} {res['numpy fft']:.5f}")
        print(f"  {'c2c direct':16s} {res['c2c direct']:.5f}")
        print(f"  {'snap alone':16s} {res['snap alone']:.5f}"
              "  (incl. output copy)")


if __name__ == "__main__":
    main()
