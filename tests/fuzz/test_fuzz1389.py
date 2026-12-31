#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1389 guard: D09 regexprep dynamic ${cmd} deep (Lane 4).

Witness: fuzz/fuzz1389.py -- primary rerun of fuzz1320 verbatim:
1,959 cases, 4,127 elements, 416 mismatches, green 1,180, D09 36
unchanged (D08 and D11 read 0 in this rerun because parallel
lanes closed them; not this lane's work).  Extension 192 cases:
E06 adjacent documented surface 48/48 green ($0, $1/$2, once,
ignorecase, explicit emptymatch, cell/string-array input,
no-match identity); X06 dynamic ${cmd} 48/48 failing; X07
documented replacement operators $&, $`, $', $<name>, \\$, \\n
36/36 failing; X08 documented options matchcase,
preservecase-alone, all, numeric N, freespacing, nowarnings
36/36 failing; O07 oracle-uncertain 16/24 mismatching, not
pinned (${name} and $$ pass in Taraz but are undocumented;
numeric-returning/workspace/empty/brace-in-string dynamic
commands are not established from the doc).  Documented MATLAB
semantics (MathWorks regexprep reference): ${cmd} executes cmd,
named token is $<name> (fuzz1320 S04 ${name} green was oracle
error masking the $<name> defect), preservecase ignores case
while matching.  GNU Octave 8.4.0 agreed 7/13 and diverges on
dynamic replacement, $<name>, $&, preservecase and numeric N,
so it cannot oracle D09.  X06 deepens D09 and must not be added
to the pinned count; X07/X08 are newly catalogued adjacent
defects for the compatibility lane.  Step 1393 closed D09
and X07/X08; the pins below are removed.  Two hand-written
wants in test_x07_amp_pre_post were oracle errors for the
two-match case ($` is the input text before the current
match, a1b for the second digit, and $' after it is empty);
corrected against the MathWorks operator table.
"""
import unittest

import mr


def run(src):
    return mr.run_source(src).env["y"]


class TestAdjacentGreen1389(unittest.TestCase):
    def test_dollar0_and_tokens(self):
        self.assertEqual(
            run(r"y=regexprep('a1 b22','\d+','[$0]');"),
            "a[1] b[22]")
        self.assertEqual(
            run(r"y=regexprep('a1 b22','([a-z]+)(\d+)','$2$1');"),
            "1a 22b")

    def test_once_ignorecase_emptymatch(self):
        self.assertEqual(
            run(r"y=regexprep('a1b2','\d','#','once');"), "a#b2")
        self.assertEqual(
            run("y=regexprep('HELLO hello','hello','bye',"
                "'ignorecase');"), "bye bye")
        self.assertEqual(
            run("y=regexprep('abc','^','__','emptymatch');"),
            "__abc")

    def test_cell_string_array_and_nomatch(self):
        got = run(r"y=regexprep({'a1','b2'},'([a-z]+)(\d+)','$1');")
        self.assertEqual(got.data, [["a", "b"]])
        got = run(r'y=regexprep(["a1" "b2"],"\d+","#");')
        self.assertEqual(got.data, [["a#", "b#"]])
        self.assertEqual(run(r"y=regexprep('abc','\d+','#');"),
                         "abc")


class TestDynamicDefects1389(unittest.TestCase):
    def test_x06_arith_and_upper(self):
        self.assertEqual(
            run(r"y=regexprep('a1b2','\d+',"
                r"'${num2str(str2double($0)*2)}');"), "a2b4")
        self.assertEqual(
            run(r"y=regexprep('abc def','[a-z]+','${upper($0)}');"),
            "ABC DEF")

    def test_x06_documented_sentence_example(self):
        self.assertEqual(
            run(r"y=regexprep('here are two sentences. neither "
                r"is capitalized.','(^|\.)\s*.','${upper($0)}');"),
            "Here are two sentences. Neither is capitalized.")

    def test_x06_token_and_named_inside_cmd(self):
        self.assertEqual(
            run(r"y=regexprep('a1 b22','([a-z]+)(\d+)',"
                r"'${upper($1)}-$2');"), "A-1 B-22")
        self.assertEqual(
            run(r"y=regexprep('a1','(?<L>[a-z])(?<D>\d)',"
                r"'${upper($<L>)}');"), "A")

    def test_x06_identity_and_containers(self):
        self.assertEqual(
            run(r"y=regexprep('a1b2','\d+','${$0}');"), "a1b2")
        got = run(r"y=regexprep({'a1','b2'},'\d+',"
                  r"'${num2str(str2double($0)*2)}');")
        self.assertEqual(got.data, [["a2", "b4"]])


class TestOperatorDefects1389(unittest.TestCase):
    def test_x07_amp_pre_post(self):
        self.assertEqual(
            run(r"y=regexprep('a1b2','\d+','[$&]');"), "a[1]b[2]")
        self.assertEqual(
            run(r"y=regexprep('a1b2','\d','<$`>');"), "a<a>b<a1b>")
        self.assertEqual(
            run(r"y=regexprep('a1b2','\d','<$''>');"),
            "a<b2>b<>")

    def test_x07_named_angle_and_escapes(self):
        self.assertEqual(
            run(r"y=regexprep('a1','(?<L>[a-z])(?<D>\d)',"
                r"'$<D>-$<L>');"), "1-a")
        self.assertEqual(
            run(r"y=regexprep('a1','\d','\$');"), "a$")
        self.assertEqual(
            run(r"y=regexprep('a1','\d','\n');"), "a\n")


class TestOptionDefects1389(unittest.TestCase):
    def test_x08_matchcase_and_preservecase(self):
        self.assertEqual(
            run("y=regexprep('HELLO hello','hello','bye',"
                "'matchcase');"), "HELLO bye")
        self.assertEqual(
            run("y=regexprep('HELLO hello Hello','hello','bye',"
                "'preservecase');"), "BYE bye Bye")

    def test_x08_all_nth_freespacing_nowarnings(self):
        self.assertEqual(
            run(r"y=regexprep('a1b2','\d','#','all');"), "a#b#")
        self.assertEqual(
            run(r"y=regexprep('a1b2c3','\d','#',2);"), "a1b#c3")
        self.assertEqual(
            run("y=regexprep('a1','a 1','#','freespacing');"), "#")
        self.assertEqual(
            run(r"y=regexprep('a1','\d','#','nowarnings');"), "a#")


if __name__ == "__main__":
    unittest.main()
