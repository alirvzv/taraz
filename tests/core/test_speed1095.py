import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1095 (speed lane): query builtins in loops.

ext/misc/ext_speed1095.py wraps Interpreter._call_named so
length/numel/isempty/ndims/isvector/isnumeric/isreal/
class/isobject (one exact ndarray or str argument), size
(one argument, or a positive-integer scalar dim) and isa
(exact str class) are answered directly from shape and
dtype, replicating _call_named's shadowing checks so a
user function of the same name still wins. Everything
else -- other value types, other dtypes, wrong arity,
non-scalar or invalid size dim, non-str isa class, more
than one requested output -- delegates whole to the
captured predecessor. Pinned here: identical results
(value bytes, dtype, shape, output, error type and
message) with the predecessor seated vs the wrapper
seated, over the shape/dtype grid the fast path answers,
plus delegated shapes, shadowing, and errors; plus one
loose timing sanity (the bench numbers live in
fuzz/bench1095.py).
"""
import statistics
import time
import unittest

import numpy as np

import mr

PREV = mr._speed1095_originals
POST = mr._speed1095_patched
RNG = np.random.default_rng(1095)

ONE_ARG = ["length", "numel", "isempty", "ndims",
           "isvector", "isnumeric", "isreal", "class",
           "isobject"]
VALUES = [
    np.array([[2.0]]), np.ones((1, 10)), np.ones((10, 1)),
    np.ones((3, 4)), np.empty((0, 0)), np.empty((0, 3)),
    np.empty((3, 0)), np.empty((1, 0)), np.empty((0, 1)),
    np.ones((2, 3, 4)), np.ones((1, 1, 5)),
    np.ones((5, 1, 1)), np.ones((1, 5, 1)),
    np.empty((2, 0, 3)), np.ones(3), np.empty(0),
    np.array(2.0),
    np.ones((1, 3), dtype=np.float32),
    np.ones((1, 3), dtype=np.int32),
    np.ones((2, 2), dtype=np.uint8),
    np.ones((1, 1), dtype=np.int64),
    np.ones((1, 2), dtype=np.uint64),
    np.ones((1, 2), dtype=np.int8),
    np.array([[True, False]]),
    np.array([[1 + 2j]]),
    np.ones((1, 2), dtype=np.complex64),
    "hello", "a", "",
]
ISA_CLASSES = ["double", "single", "int8", "int32",
               "int64", "uint8", "uint64", "logical",
               "char", "cell", "struct", "string",
               "numeric", "float", "integer", "object",
               "handle", "function_handle", "table",
               "Point", "", "DOUBLE", " double"]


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
        return repr(a.data) == repr(b.data)
    return a == b


class Speed1095(unittest.TestCase):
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

    def direct(self, name, args):
        # one _call_named under each seat, exact compare
        results = []
        for methods in (PREV, POST):
            seat(methods)
            it = mr.Interpreter()
            it._nout_stack.append(1)
            try:
                results.append(
                    ("ok", it._call_named(name, list(args), 1)))
            except Exception as e:
                results.append(("err", type(e), str(e)))
            finally:
                it._nout_stack.pop()
        pre, post = results
        self.assertEqual(pre[0], post[0], (name, args))
        if pre[0] == "ok":
            self.assertTrue(same_value(pre[1], post[1]),
                            (name, args, pre[1], post[1]))
        else:
            self.assertEqual(pre[1:], post[1:], (name, args))

    def test_shape_dtype_grid(self):
        for v in VALUES:
            for name in ONE_ARG:
                self.direct(name, [v])
            self.direct("size", [v])
            for dim in (1, 2, 3, 4, 100):
                self.direct(
                    "size", [v, np.array([[float(dim)]])])
            for cls in ISA_CLASSES:
                self.direct("isa", [v, cls])

    def test_random_shapes(self):
        dtypes = [np.float64, np.float32, np.int32,
                  np.uint8, bool, np.complex128]
        for _ in range(60):
            nd = int(RNG.integers(1, 5))
            shape = tuple(
                int(RNG.integers(0, 6)) for _ in range(nd))
            v = np.zeros(shape, dtype=dtypes[
                int(RNG.integers(0, len(dtypes)))])
            for name in ONE_ARG + ["size"]:
                self.direct(name, [v])

    def test_loop_workloads(self):
        post = self.check(
            "a=ones(1,10); s=0;"
            "for i=1:2000; s=s+length(a); end", ["s"])
        self.assertEqual(float(post.env["s"].ravel()[0]),
                         20000.0)
        self.check(
            "a=ones(3,4); s=0; c='';"
            "for i=1:500; s=s+numel(a)+size(a,2);"
            "c=class(a); end", ["s", "c"])
        self.check(
            "s=0; for i=1:500; s=s+isempty(a)+isvector(a);"
            "end", ["s"], {"a": np.empty((0, 3))})
        # break/continue around a taken call, empty range,
        # non-integer step, NaN bound: loop semantics are
        # the interpreter's, the answer must not move
        self.check(
            "a=ones(1,10); s=0; for i=1:100;"
            "if i==50; continue; end;"
            "if i==80; break; end; s=s+length(a); end",
            ["s"])
        self.check(
            "a=ones(1,10); s=7;"
            "for i=1:0; s=s+length(a); end", ["s"])
        self.check(
            "a=ones(1,10); s=0;"
            "for i=1:0.5:10; s=s+length(a); end", ["s"])
        self.check(
            "a=ones(1,10); s=7;"
            "for i=1:NaN; s=s+length(a); end", ["s"])

    def test_delegated_shapes(self):
        # cell, struct, string array, sparse: delegate
        self.check("p=length({1,2,3});", ["p"])
        self.check("st.x=1; p=numel(st); q=class(st);",
                   ["p", "q"])
        self.check('p=length(["a","bb"]);', ["p"])
        self.check("p=size(sparse(eye(3)));", ["p"])
        self.check("p=isa({1},'cell');", ["p"])
        # float16 and object dtypes delegate (class would
        # read 'double' in the general path)
        self.direct("class",
                    [np.ones((1, 2), dtype=np.float16)])
        self.direct("length",
                    [np.array([["a"]], dtype=object)])
        # wrong arity keeps the general path's behaviour:
        # length(a,a) ignores the second argument there
        self.check("a=ones(3,4); p=length(a,a);", ["p"])
        self.check_error("a=ones(3,4); p=size(a,1,2);")
        # size dim forms that delegate: vector dim,
        # logical dim is taken, text dim errors there
        self.check("a=ones(3,4); p=size(a,[1 2]);", ["p"])
        self.check("a=ones(3,4); p=size(a,true);", ["p"])
        self.check_error("a=ones(3,4); p=size(a,'1');")
        self.check_error("a=ones(3,4); p=size(a,0);")
        self.check_error("a=ones(3,4); p=size(a,2.5);")
        self.check_error("a=ones(3,4); p=size(a,-1);")
        self.check_error("a=ones(3,4); p=size(a,NaN);")
        self.check_error("a=ones(3,4); p=size(a,Inf);")
        # two requested outputs delegate
        self.check("a=ones(3,4); [r,c]=size(a);",
                   ["r", "c"])
        self.check_error("[x,y]=length(ones(1,3));")
        # isa with a non-text class argument
        self.check_error("p=isa(ones(1,3),3);")
        self.check_error("p=isa(ones(1,3));")

    def test_shadow_and_handle(self):
        # handle to the builtin still reaches the fast path
        self.check("f=@length; p=f(a);", ["p"],
                   {"a": np.ones((1, 10))})
        # a user function named length shadows the builtin
        post = self.check(
            "function y=length(x); y=999; end;"
            "p=length(a);", ["p"], {"a": np.ones((1, 10))})
        self.assertEqual(float(np.asarray(
            post.env["p"]).ravel()[0]), 999.0)
        post = self.check(
            "function y=class(x); y='mine'; end;"
            "p=class(a);", ["p"], {"a": np.ones((1, 10))})
        self.assertEqual(post.env["p"], "mine")

    def test_errors(self):
        self.check_error("p=length();")
        self.check_error("p=numel(a,a);",
                         {"a": np.ones((1, 3))})
        self.check_error("p=isempty();")
        self.check_error("p=class();")

    def test_timing_sanity(self):
        src = ("s=0; for i=1:20000; s=s+length(a); end")
        ast = mr.parse_source(src)
        it = mr.Interpreter()
        it.env["a"] = np.ones((1, 10))
        it.run(mr.parse_source("s=length(a);"))
        times = {True: [], False: []}
        for r in range(5):
            for fast in (r % 2 == 0, r % 2 != 0):
                seat(POST if fast else PREV)
                t0 = time.process_time()
                it.run(ast)
                times[fast].append(time.process_time() - t0)
        seat(POST)
        self.assertLess(statistics.median(times[True]),
                        0.4 * statistics.median(times[False]))


if __name__ == "__main__":
    unittest.main()
