#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1074 (speed lane): string accumulation loop.

ext/misc/ext_speed1074.py seats a wrapper on
Interpreter._exec_for that takes only a range loop whose
whole body is ``s = [pre... s post...]`` with an exact-str
target and loop-invariant exact-str chunks (literals or plain
variables), and builds pre*n + initial + post*n in closed
form. Everything else -- multi-statement bodies, non-str or
undefined target/chunk, chunk expressions, doubling,
multi-row char matrices, call bounds, debug/echo armed --
delegates whole to the captured predecessor. Pinned here:
identical results (value, type, loop variable, output, error
type and message) with the predecessor seated vs the wrapper
seated, across append/prepend/mixed shapes, chunk variables,
bounds shapes, aliasing, delegated shapes, global/persistent
write-through and errors; plus one loose timing sanity (the
bench numbers live in fuzz/bench1074.py).
"""
import statistics
import time
import unittest

import numpy as np

import mr

PREV = mr._speed1074_originals
POST = mr._speed1074_patched


def seat(methods):
    mr.Interpreter._exec_for = methods["_exec_for"]


def run(src, env=None, echo=False):
    it = mr.Interpreter()
    if env:
        it.env.update(env)
    if echo:
        it._echo_results = True
    it.run(mr.parse_source(src))
    return it


def same_value(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, np.ndarray):
        return a.shape == b.shape and a.dtype == b.dtype \
            and np.array_equal(a, b, equal_nan=True)
    return a == b


class Speed1074(unittest.TestCase):
    def tearDown(self):
        seat(POST)

    def check(self, src, names, env=None, echo=False):
        seat(PREV)
        pre = run(src, env, echo)
        seat(POST)
        post = run(src, env, echo)
        for name in names:
            self.assertIn(name, pre.env, src)
            self.assertIn(name, post.env, src)
            self.assertTrue(
                same_value(pre.env[name], post.env[name]),
                f"{src} :: {name}: {pre.env[name]!r} vs "
                f"{post.env[name]!r}")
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

    def test_append_prepend_mixed(self):
        self.check("s=''; for i=1:100; s=[s 'x']; end;",
                   ["s", "i"])
        self.check("s='ab'; for i=1:5; s=['x' s]; end;",
                   ["s", "i"])
        self.check("s='-'; for i=1:4; s=['<' s '>']; end;",
                   ["s", "i"])
        self.check("s=''; for i=1:3; s=[s 'ab' 'cd']; end;",
                   ["s", "i"])
        self.check("s='q'; for i=1:3; s=['a' 'b' s 'c']; end;",
                   ["s", "i"])
        self.check("s='q'; for i=1:3; s=[s '']; end;",
                   ["s", "i"])
        post = self.check(
            "s=''; for i=1:10000; s=[s 'x']; end;"
            "u=upper(s); p=strfind(u,'XXXX');",
            ["s", "u", "p", "i"])
        self.assertEqual(len(post.env["s"]), 10000)
        self.assertEqual(post.env["p"].shape, (1, 9997))

    def test_chunk_variables_and_aliasing(self):
        # chunk variable is loop-invariant; a pre-loop alias of
        # the target keeps the old string in both paths
        self.check(
            "t='xy'; s='a'; u=s;"
            "for i=1:4; s=[s t]; end;",
            ["s", "t", "u", "i"])
        self.check(
            "t='<'; s='a'; for i=1:3; s=[t s t]; end;",
            ["s", "t", "i"])
        # concatenation after the loop reads the flattened
        # result; a second accumulation loop continues from it
        self.check(
            "s=''; for i=1:3; s=[s 'x']; end;"
            "s=[s '!']; for j=1:2; s=[s 'y']; end;",
            ["s", "i", "j"])

    def test_bounds_shapes(self):
        self.check("i=99; s='a'; for i=1:0; s=[s 'x']; end;",
                   ["s", "i"])  # zero rounds: both untouched
        self.check("s='a'; for i=3:-1:1; s=[s 'x']; end;",
                   ["s", "i"])
        self.check("s='a'; for i=1:2:9; s=[s 'x']; end;",
                   ["s", "i"])
        self.check("s='a'; for i=1:2.5; s=[s 'x']; end;",
                   ["s", "i"])
        self.check("s='a'; for i=0.1:0.1:0.3; s=[s 'x']; end;",
                   ["s", "i"])
        self.check("n=7; s=''; for i=1:n; s=[s 'x']; end;",
                   ["s", "i", "n"])
        self.check("s=''; for i=1+1:2*5; s=[s 'x']; end;",
                   ["s", "i"])
        self.check("s='a'; for i=1:nan; s=[s 'x']; end;",
                   ["s", "i"])
        self.check("s='a'; for i=1:inf; s=[s 'x']; end;",
                   ["s", "i"])
        self.check("s='a'; for i=5:5; s=[s 'x']; end;",
                   ["s", "i"])

    def test_delegated_shapes(self):
        # read every round: general path, same result
        self.check(
            "s=''; n=0; for i=1:5; s=[s 'x'];"
            "n=length(s); end;",
            ["s", "n", "i"])
        # chunk depends on the loop variable
        self.check(
            "s=''; for i=1:5; s=[s num2str(i)]; end;",
            ["s", "i"])
        # doubling
        self.check("s='ab'; for i=1:4; s=[s s]; end;",
                   ["s", "i"])
        # call in the bounds
        self.check(
            "s=''; for i=1:length('abc'); s=[s 'x']; end;",
            ["s", "i"])
        # non-range loop
        self.check(
            "s=''; for c='abc'; s=[s c]; end;",
            ["s", "c"])
        # unsuppressed assignment under echo-results
        self.check("s='a'; for i=1:3; s=[s 'x']\nend;",
                   ["s", "i"], echo=True)

    def test_global_persistent(self):
        self.check(
            "global gs; gs='';"
            "for i=1:4; gs=[gs 'g']; end; out=gs;",
            ["gs", "out", "i"])
        src = ("function y=f(); persistent ps;"
               "if isempty(ps); ps=''; end;"
               "for i=1:3; ps=[ps 'p']; end; y=ps; end;"
               "a=f(); b=f();")
        self.check(src, ["a", "b"])

    def test_errors(self):
        self.check_error("for i=1:3; s=[s 'x']; end;")
        self.check_error("s=1; for i=1:3; s=[s 'x']; end;")
        self.check_error(
            "t=1; s='a'; for i=1:3; s=[s t]; end;")
        self.check_error(
            "s='a'; for i=1:3; s=[s i]; end;")
        self.check_error(
            "for s=1:3; s=[s 'x']; end;")
        self.check_error(
            "s='a'; for i=1:zzz; s=[s 'x']; end;")
        # multi-row char matrix target: general error, kept
        self.check_error(
            "s=['ab';'cd']; for i=1:2; s=[s 'x']; end;")

    def test_timing_sanity(self):
        # Loose only: bench numbers live in fuzz/bench1074.py.
        src = ("s=''; for i=1:10000; s=[s 'x']; end;"
               "u=upper(s); p=strfind(u,'XXXX');")
        ast = mr.parse_source(src)
        times = {"pre": [], "post": []}
        for name, methods in (("pre", PREV), ("post", POST),
                              ("pre", PREV), ("post", POST)):
            seat(methods)
            it = mr.Interpreter()
            t0 = time.process_time()
            it.run(ast)
            times[name].append(time.process_time() - t0)
            self.assertEqual(len(it.env["s"]), 10000)
        seat(POST)
        pre = statistics.median(times["pre"])
        post = statistics.median(times["post"])
        self.assertLess(post, 0.25 * pre,
                        f"pre {pre:.4f} post {post:.4f}")


if __name__ == "__main__":
    unittest.main()
