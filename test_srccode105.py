#!/usr/bin/env python3
"""Guard for Plan-2 step 105: source coding.

huffmandict/huffmanenco/huffmandeco, arithenco/arithdeco,
lloyds and dpcmenco/dpcmdeco/dpcmopt were all undefined, so
the documented MathWorks source-coding workflows died at the
first call even though quantiz/compand (step 90) existed.

Witnesses are documented or hand-known facts, not the
implementation: huffmandict([1 2 3],[.1 .1 .8]) is the
documented {[1 1];[1 0];[0]}; huffmandict(1:5,
[.3 .3 .2 .1 .1]) is the documented binary max-variance
dictionary with avglen 2.2 and the ternary min-variance
dictionary {[2];[1];[0 0];[0 2];[0 1]}; the documented
alphanumeric dictionary encodes {'a2',44,'a3',55,'a1'} to
[1 0 1 1 1 0 1 1 0 1 1 1 1 0].  Arithmetic coding of the
documented 500-symbol sequence with counts [10 10 80]
round-trips in far fewer than 500 bits.  Lloyd on
[0 1 2 3] with two levels is partition 1.5, codebook
[0.5 2.5], distortion 0.25 by hand.  The documented DPCM
sawtooth example has distortion 0.0327, and dpcmopt on the
same training signal must do no worse.
"""
import unittest

import numpy as np

from mr import CellArray, EvalError, run_source


def env(src):
    return run_source(src).env


def arr(e, name):
    return np.asarray(e[name], dtype=float)


def codes(e, name="dict"):
    d = e[name]
    assert isinstance(d, CellArray), type(d)
    return [np.asarray(row[1], dtype=float).ravel().tolist()
            for row in d.data]


class TestHuffmanDict(unittest.TestCase):
    def test_documented_three_symbol(self):
        e = env("[dict, avglen] = "
                "huffmandict([1 2 3], [.1 .1 .8]);")
        self.assertEqual(codes(e),
                         [[1, 1], [1, 0], [0]])
        self.assertAlmostEqual(arr(e, "avglen").item(), 1.2)

    def test_documented_binary_max_variance(self):
        e = env("[dict, avglen] = huffmandict(1:5, "
                "[.3 .3 .2 .1 .1]);")
        self.assertEqual(codes(e), [[0, 1], [0, 0], [1, 0],
                                    [1, 1, 1], [1, 1, 0]])
        self.assertAlmostEqual(arr(e, "avglen").item(), 2.2)

    def test_documented_ternary_min_variance(self):
        e = env("[dict, avglen] = huffmandict(1:5, "
                "[.3 .3 .2 .1 .1], 3, 'min');")
        self.assertEqual(codes(e), [[2], [1], [0, 0],
                                    [0, 2], [0, 1]])
        self.assertAlmostEqual(arr(e, "avglen").item(), 1.4)

    def test_equal_probabilities_prefix_free(self):
        e = env("dict = huffmandict(1:4, [.25 .25 .25 .25]);")
        got = codes(e)
        self.assertTrue(all(len(c) == 2 for c in got))
        self.assertEqual(len({tuple(c) for c in got}), 4)

    def test_cell_symbols(self):
        e = env("dict = huffmandict({'a1','a2','a3'}, "
                "[.5 .25 .25]);"
                "code = huffmanenco({'a2','a1','a3'}, dict);"
                "sig = huffmandeco(code, dict);")
        self.assertEqual(arr(e, "code").ravel().tolist(),
                         [1, 1, 0, 1, 0])
        sig = e["sig"]
        self.assertIsInstance(sig, CellArray)
        self.assertEqual(list(sig.data[0]),
                         ["a2", "a1", "a3"])

    def test_bad_probabilities(self):
        with self.assertRaises(EvalError):
            env("dict = huffmandict([1 2], [.5 .4]);")
        with self.assertRaises(EvalError):
            env("dict = huffmandict([1 2], [.5 .5], 3);")


class TestHuffmanEncoDeco(unittest.TestCase):
    def test_documented_round_trip(self):
        e = env("sig = repmat([3 3 1 3 3 3 3 3 2 3], 1, 50);"
                "dict = huffmandict([1 2 3], [.1 .1 .8]);"
                "code = huffmanenco(sig, dict);"
                "dhsig = huffmandeco(code, dict);"
                "ok = isequal(sig, dhsig); n = length(code);")
        self.assertTrue(bool(arr(e, "ok").item()))
        # 8 threes (1 bit), one 1 and one 2 (2 bits) per 10.
        self.assertEqual(arr(e, "n").item(), 600)

    def test_documented_alphanumeric_dictionary(self):
        e = env("dict = {'a1',0; 'a2',[1,0]; 'a3',[1,1,0];"
                " 44,[1,1,1,0]; 55,[1,1,1,1]};"
                "enco = huffmanenco("
                "{'a2',44,'a3',55,'a1'}, dict);")
        self.assertEqual(
            arr(e, "enco").ravel().tolist(),
            [1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 0])

    def test_column_orientation_kept(self):
        e = env("dict = huffmandict([1 2 3], [.1 .1 .8]);"
                "code = huffmanenco([3;1;2], dict);"
                "sig = huffmandeco(code, dict);"
                "szc = size(code); szs = size(sig);")
        np.testing.assert_array_equal(arr(e, "szc"), [[5, 1]])
        np.testing.assert_array_equal(arr(e, "szs"), [[3, 1]])
        np.testing.assert_array_equal(arr(e, "sig"),
                                      [[3], [1], [2]])

    def test_unknown_symbol_and_truncated_code(self):
        with self.assertRaises(EvalError):
            env("dict = huffmandict([1 2], [.5 .5]);"
                "code = huffmanenco(3, dict);")
        with self.assertRaises(EvalError):
            env("dict = huffmandict([1 2 3], [.1 .1 .8]);"
                "sig = huffmandeco([1], dict);")


class TestArithmetic(unittest.TestCase):
    def test_documented_round_trip_compresses(self):
        e = env("seq = repmat([3 3 1 3 3 3 3 3 2 3], 1, 50);"
                "counts = [10 10 80];"
                "code = arithenco(seq, counts);"
                "dseq = arithdeco(code, counts, length(seq));"
                "ok = isequal(seq, dseq); n = length(code);"
                "binary = all(code == 0 | code == 1);")
        self.assertTrue(bool(arr(e, "ok").item()))
        self.assertTrue(bool(arr(e, "binary").item()))
        # Entropy is about 0.92 bit/symbol: well under 500.
        self.assertLess(arr(e, "n").item(), 500)
        self.assertGreater(arr(e, "n").item(), 400)

    def test_skewed_source(self):
        e = env("seq = ones(1, 1000); seq(500) = 2;"
                "code = arithenco(seq, [99 1]);"
                "dseq = arithdeco(code, [99 1], 1000);"
                "ok = isequal(seq, dseq); n = length(code);")
        self.assertTrue(bool(arr(e, "ok").item()))
        self.assertLess(arr(e, "n").item(), 100)

    def test_single_symbol_and_errors(self):
        e = env("code = arithenco([1 1 1], [5]);"
                "dseq = arithdeco(code, [5], 3);")
        np.testing.assert_array_equal(arr(e, "dseq"),
                                      [[1, 1, 1]])
        with self.assertRaises(EvalError):
            env("code = arithenco([1 3], [5 5]);")
        with self.assertRaises(EvalError):
            env("code = arithenco([1 2], [5 0]);")


class TestLloyds(unittest.TestCase):
    def test_hand_known_two_levels(self):
        e = env("[partition, codebook, distor] = "
                "lloyds([0 1 2 3], 2);")
        np.testing.assert_allclose(arr(e, "partition"),
                                   [[1.5]])
        np.testing.assert_allclose(arr(e, "codebook"),
                                   [[0.5, 2.5]])
        self.assertAlmostEqual(arr(e, "distor").item(), 0.25)

    def test_initial_codebook_guess(self):
        e = env("[partition, codebook] = "
                "lloyds([0 0 10 10], [-1 1]);")
        np.testing.assert_allclose(arr(e, "partition"),
                                   [[5]])
        np.testing.assert_allclose(arr(e, "codebook"),
                                   [[0, 10]])

    def test_documented_sine_eight_levels(self):
        e = env("t = 0:1000; training_set = sin(t*pi/500);"
                "[partition, codebook, distor] = "
                "lloyds(training_set, 8);"
                "signal = cos(t*pi/250);"
                "[index, quants, qdistor] = "
                "quantiz(signal, partition, codebook);")
        book = arr(e, "codebook").ravel()
        part = arr(e, "partition").ravel()
        self.assertEqual(len(book), 8)
        self.assertEqual(len(part), 7)
        # Near-symmetric training data (the duplicated
        # endpoint breaks exact symmetry): near-symmetric
        # codebook, partition entries are midpoints.
        np.testing.assert_allclose(book, -book[::-1],
                                   atol=0.01)
        np.testing.assert_allclose(
            part, (book[:-1] + book[1:]) / 2, atol=1e-9)
        self.assertLess(arr(e, "distor").item(), 0.01)
        self.assertLess(arr(e, "qdistor").item(), 0.01)


class TestDpcm(unittest.TestCase):
    def test_documented_sawtooth_distortion(self):
        e = env("partition = [-1:.1:.9];"
                "codebook = [-1:.1:1];"
                "predictor = [0 1];"
                "t = [0:pi/50:2*pi]; x = sawtooth(3*t);"
                "encodedx = dpcmenco(x, codebook, "
                "partition, predictor);"
                "decodedx = dpcmdeco(encodedx, codebook, "
                "predictor);"
                "distor = sum((x-decodedx).^2)/length(x);")
        self.assertAlmostEqual(arr(e, "distor").item(),
                               0.0327, delta=5e-4)

    def test_hand_known_delta_modulation(self):
        # Predictor y(k)=x(k-1), residual quantizer with
        # partition [0], codebook [-1 1]: residuals against
        # the reconstruction are 0.2, -0.1, 0.1, so x =
        # [0.2 0.9 0.1] reconstructs as [1 0 1] with
        # indices [1 0 1].
        e = env("[indx, quanterr] = dpcmenco("
                "[0.2 0.9 0.1], [-1 1], [0], [0 1]);"
                "[sig, qerr2] = dpcmdeco(indx, [-1 1], [0 1]);")
        np.testing.assert_array_equal(arr(e, "indx"),
                                      [[1, 0, 1]])
        np.testing.assert_array_equal(arr(e, "quanterr"),
                                      [[1, -1, 1]])
        np.testing.assert_array_equal(arr(e, "sig"),
                                      [[1, 0, 1]])
        np.testing.assert_array_equal(arr(e, "qerr2"),
                                      arr(e, "quanterr"))

    def test_dpcmopt_no_worse_than_documented(self):
        e = env("t = [0:pi/50:2*pi]; x = sawtooth(3*t);"
                "codebook = [-1:.1:1];"
                "[predictorOpt, codebookOpt, partitionOpt] = "
                "dpcmopt(x, 1, codebook);"
                "encodedxOpt = dpcmenco(x, codebookOpt, "
                "partitionOpt, predictorOpt);"
                "decodedxOpt = dpcmdeco(encodedxOpt, "
                "codebookOpt, predictorOpt);"
                "distorOpt = sum((x-decodedxOpt).^2)"
                "/length(x);")
        self.assertEqual(arr(e, "predictorOpt").shape, (1, 2))
        self.assertEqual(arr(e, "predictorOpt")[0, 0], 0)
        self.assertEqual(arr(e, "codebookOpt").shape, (1, 21))
        self.assertEqual(arr(e, "partitionOpt").shape, (1, 20))
        self.assertLessEqual(arr(e, "distorOpt").item(),
                             0.0327)

    def test_dpcmopt_predictor_only_and_fixed(self):
        e = env("x = sin(0:0.1:10);"
                "predictor = dpcmopt(x, 2);"
                "[p2, book2, part2] = "
                "dpcmopt(x, [0 1], 8);")
        self.assertEqual(arr(e, "predictor").shape, (1, 3))
        self.assertEqual(arr(e, "predictor")[0, 0], 0)
        np.testing.assert_array_equal(arr(e, "p2"), [[0, 1]])
        self.assertEqual(arr(e, "book2").shape, (1, 8))
        self.assertEqual(arr(e, "part2").shape, (1, 7))

    def test_bad_predictor(self):
        with self.assertRaises(EvalError):
            env("indx = dpcmenco([1 2], [-1 1], [0], [1 1]);")
        with self.assertRaises(EvalError):
            env("sig = dpcmdeco([5], [-1 1], [0 1]);")


if __name__ == "__main__":
    unittest.main()
