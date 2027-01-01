#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1486 guard: FUNCTIONS-en.md must list every builtin.

Before this step the English reference was generated for
2.0.0-alpha.1 and listed 2,691 functions while the registry held
7,479, so an agent or user reading it missed 64% of the surface.
The oracle is the live registry itself (mr.BUILTINS): the set of
``### `name``` headings in FUNCTIONS-en.md must equal it exactly,
so the file cannot silently go stale again -- adding a builtin
without regenerating via enreference() fails here.
"""
import pathlib
import re
import unittest

import mr

ROOT = pathlib.Path(__file__).resolve().parents[2]


class Test1486(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (ROOT / "FUNCTIONS-en.md").read_text(
            encoding="utf-8")

    def test_every_builtin_has_a_heading(self):
        headings = re.findall(r"^### `([^`]+)`$", self.text,
                              flags=re.M)
        self.assertEqual(len(headings), len(set(headings)),
                         "duplicate headings in FUNCTIONS-en.md")
        self.assertEqual(set(headings), set(mr.BUILTINS))

    def test_header_count_matches_registry(self):
        m = re.search(r"it lists (\d+) functions", self.text)
        self.assertIsNotNone(m)
        self.assertEqual(int(m.group(1)), len(mr.BUILTINS))

    def test_no_stale_alpha_claim(self):
        self.assertNotIn("2.0.0-alpha.1", self.text[:2000])


if __name__ == "__main__":
    unittest.main()
