#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1084 (speed lane): dense-hit strfind.

ext/misc/ext_speed1084.py wraps Interpreter._call_named so
a strfind on a long exact-str text whose prefix probe
proves hit density is answered with a vectorised
overlapping byte search, replicating _call_named's
shadowing checks so a user strfind still wins. Everything
else -- sparse or no-match searches, small text, long
pattern, non-ASCII, cellstr/string-array/char-matrix,
empty text or pattern, wrong arity, two outputs --
delegates whole to the captured predecessor. Pinned here:
identical results (value bytes, dtype, shape, output,
error type and message) with the predecessor seated vs
the wrapper seated, on texts above the fast-path threshold
where the wrapper actually answers, plus delegated shapes
and errors; plus one loose timing sanity (the bench
numbers live in fuzz/bench1084.py).
"""
import statistics
import time
import unittest

import numpy as np

import mr

PREV = mr._speed1084_originals
POST = mr._speed1084_patched
RNG = np.random.default_rng(1084)


def seat(methods):
    mr.Interpreter._call_named = methods["_call_named"]


def run(src, env=None):
    it = mr.Interpreter()
    if env:
        for name, value in env.items():
            it.env[name] = value
    it.run(mr.parse_source(src))
    return it


def same_value(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, np.ndarray):
        return a.shape == b.shape and a.dtype == b.dtype \
            and a.tobytes() == b.tobytes()
    if hasattr(a, "data") and hasattr(b, "data"):
        return repr(a.data) == repr(b.data) \
            and _deep_same(a.data, b.data)
    return a == b


def _deep_same(a, b):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(
            _deep_same(x, y) for x, y in zip(a, b))
    return same_value(a, b)


class Speed1084(unittest.TestCase):
    def tearDown(self):
        seat(POST)

    def check(self, src, names, env=None):
        seat(PREV)
        pre = run(src, env)
        seat(POST)
        post = run(src, env)
        for name in names:
            self.assertIn(name, pre.env, src)
            self.assertIn(name, post.env, src)
            self.assertTrue(
                same_value(pre.env[name], post.env[name]),
                f"{src} :: {name}")
        self.assertEqual(pre.output, post.output, src)
        return post

    def check_error(self, src, env=None):
        seat(PREV)
        with self.assertRaises(Exception) as pre:
            run(src, env)
        seat(POST)
        with self.assertRaises(Exception) as post:
            run(src, env)
        self.assertEqual(type(pre.exception),
                         type(post.exception), src)
        self.assertEqual(str(pre.exception),
                         str(post.exception), src)

    def test_workload_and_dense_shapes(self):
        post = self.check(
            "s=''; for i=1:10000; s=[s 'x']; end;"
            "u=upper(s); p=strfind(u,'XXXX');",
            ["s", "u", "p"])
        self.assertEqual(post.env["p"].shape, (1, 9997))
        self.assertEqual(post.env["p"][0, 0], 1.0)
        self.assertEqual(post.env["p"][0, -1], 9997.0)
        # single-char pattern, periodic pattern,
        # non-periodic pattern repeated, long pattern
        self.check("p=strfind(t,'X');", ["p"],
                   {"t": "X" * 20000})
        self.check("p=strfind(t,'abab');", ["p"],
                   {"t": "ab" * 6000})
        self.check("p=strfind(t,'abcd');", ["p"],
                   {"t": "abcd" * 3000})
        self.check("p=strfind(t,q);", ["p"],
                   {"t": "X" * 20000, "q": "X" * 64})
        self.check("p=strfind(t,q);", ["p"],
                   {"t": "abcab" * 3000, "q": "abcab" * 4})
        # dense prefix, sparse tail; hits crossing the
        # probe boundary; dense tail after a dense prefix
        self.check("p=strfind(t,'XXXX');", ["p"],
                   {"t": "X" * 9000 + "y" * 9000})
        self.check("p=strfind(t,'XXXX');", ["p"],
                   {"t": "X" * 8190 + "z" + "X" * 5000})
        self.check("p=strfind(t,'aa');", ["p"],
                   {"t": "a" * 5000 + "b" * 100 + "a" * 5000})

    def test_random_small_alphabet(self):
        # seeded texts over a 2-3 letter alphabet: hit-dense
        # enough to take the fast path, irregular enough to
        # pin overlapping-hit positions exactly
        for trial in range(30):
            alpha = "ab" if trial % 2 else "abc"
            text = "".join(RNG.choice(list(alpha), 6000))
            pat = "".join(RNG.choice(
                list(alpha), int(RNG.integers(1, 9))))
            self.check("p=strfind(t,q);", ["p"],
                       {"t": text, "q": pat})

    def test_delegated_shapes(self):
        # sparse and no-match long texts
        sparse = "".join(RNG.choice(
            list("abcdefghijklmnopqrstuvwxyz"), 50000))
        self.check("p=strfind(t,'XXXX');", ["p"],
                   {"t": sparse})
        self.check("p=strfind(t,'YYYY');", ["p"],
                   {"t": "X" * 10000})
        # sparse prefix, dense tail: delegates, stays exact
        self.check("p=strfind(t,'XXXX');", ["p"],
                   {"t": "y" * 9000 + "X" * 9000})
        # small text, empty text/pattern, pattern past the
        # length cap, pattern longer than the text
        self.check("p=strfind('XXXXXX','XX');", ["p"])
        self.check("p=strfind('','X');", ["p"])
        self.check("p=strfind(t,'');", ["p"],
                   {"t": "X" * 10000})
        self.check("p=strfind(t,q);", ["p"],
                   {"t": "X" * 10000, "q": "X" * 100})
        self.check("p=strfind(t,q);", ["p"],
                   {"t": "X" * 5000, "q": "X" * 6000})
        # non-ASCII dense text and pattern
        self.check("p=strfind(t,q);", ["p"],
                   {"t": "é" * 10000, "q": "éééé"})
        self.check("p=strfind(t,'XXXX');", ["p"],
                   {"t": "é" * 5000 + "X" * 5000})
        # cellstr, string array, char matrix
        self.check("p=strfind({'banana','ananas'},'ana');",
                   ["p"])
        self.check('p=strfind(["banana","ananas"],"ana");',
                   ["p"])
        self.check("p=strfind(['ab';'cd'],'a');", ["p"])

    def test_shadow_and_handle(self):
        # handle to the builtin still reaches the fast path
        self.check("f=@strfind; p=f(t,'XXXX');", ["p"],
                   {"t": "X" * 10000})
        # a user function named strfind shadows the builtin
        post = self.check(
            "function y=strfind(a,b); y=999; end;"
            "p=strfind(t,'XXXX');", ["p"],
            {"t": "X" * 10000})
        self.assertEqual(float(np.asarray(
            post.env["p"]).ravel()[0]), 999.0)

    def test_errors(self):
        self.check_error("p=strfind();")
        self.check_error("p=strfind(t);", {"t": "X" * 10000})
        self.check_error("p=strfind(t,'X','Y');",
                         {"t": "X" * 10000})
        self.check_error("p=strfind(123,'X');")
        self.check_error("p=strfind(t,123);",
                         {"t": "X" * 10000})
        self.check_error("[a,b]=strfind(t,'XXXX');",
                         {"t": "X" * 10000})

    def test_output_echo(self):
        self.check("p=strfind(t,'XXXX')", ["p"],
                   {"t": "X" * 5000})

    def test_timing_sanity(self):
        src = ("s=''; for i=1:10000; s=[s 'x']; end;"
               "u=upper(s); p=strfind(u,'XXXX');")
        ast = mr.parse_source(src)
        it = mr.Interpreter()
        times = {True: [], False: []}
        for r in range(9):
            for fast in (r % 2 == 0, r % 2 != 0):
                seat(POST if fast else PREV)
                t0 = time.process_time()
                it.run(ast)
                times[fast].append(time.process_time() - t0)
        seat(POST)
        self.assertLess(statistics.median(times[True]),
                        0.25 * statistics.median(times[False]))


if __name__ == "__main__":
    unittest.main()
