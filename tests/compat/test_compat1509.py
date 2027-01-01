#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1509 guard: inputParser (fresh-corpus scout axis).

Witness: ``p = inputParser`` died undefined-variable and
``inputParser()`` undefined-function, although inputParser is
the standard MATLAB argument scheme.  Now a core handle object
(InputParserObject, like containers.Map) with addRequired /
addOptional / addParameter / parse in both function and method
form.  Semantics checked against GNU Octave 8.4 inputParser as
oracle (optional skipped at a parameter name or struct,
defaults not validated, duplicate and out-of-order adds error,
KeepUnmatched collects into Unmatched, repeated parameter last
wins); PartialMatching follows the MathWorks documentation
(default true, unambiguous prefix) where Octave leaves it
unimplemented.  addParameter/parse keep their older ext owners
(fuzz899/compat902 two-number form, compat557 mission parse),
which delegate the inputParser form to core.
validateattributes (ext_phase616) works as a validator.
"""
import unittest

import mr


def env(src):
    return mr.run_source(src).env


SCHEME = ("p=inputParser;"
          "addRequired(p,'x',@isnumeric);"
          "addOptional(p,'y',10,@isnumeric);"
          "addParameter(p,'Scale',1,@isnumeric);"
          "addParameter(p,'Mode','fast');")


class Test1509(unittest.TestCase):
    def test_defaults_and_identity(self):
        e = env("p=inputParser;a=p.FunctionName;"
                "b=p.KeepUnmatched;c=p.PartialMatching;"
                "d=p.CaseSensitive;f=p.StructExpand;"
                "g=class(p);h=isa(p,'inputParser');"
                "i=isa(p,'handle');j=isobject(p);"
                "k=p.Parameters;l=p.UsingDefaults;")
        self.assertEqual(e["a"], "")
        self.assertFalse(e["b"][0, 0])
        self.assertTrue(e["c"][0, 0])    # documented MATLAB default
        self.assertFalse(e["d"][0, 0])
        self.assertTrue(e["f"][0, 0])
        self.assertEqual(e["g"], "inputParser")
        self.assertTrue(e["h"][0, 0])
        self.assertTrue(e["i"][0, 0])
        self.assertTrue(e["j"][0, 0])
        self.assertEqual(e["k"].shape, (0, 0))
        self.assertEqual(e["l"].shape, (0, 0))

    def test_parse_defaults_and_using_defaults(self):
        e = env(SCHEME + "parse(p,3);a=p.Results.x;b=p.Results.y;"
                "c=p.Results.Scale;d=p.Results.Mode;"
                "u=p.UsingDefaults;n=p.Parameters;")
        self.assertEqual(e["a"][0, 0], 3)
        self.assertEqual(e["b"][0, 0], 10)
        self.assertEqual(e["c"][0, 0], 1)
        self.assertEqual(e["d"], "fast")
        self.assertEqual(e["u"].data, [["y", "Scale", "Mode"]])
        self.assertEqual(e["n"].data,
                         [["x", "y", "Scale", "Mode"]])

    def test_optional_skipped_at_parameter_name(self):
        # Octave oracle: parse(p,3,'Mode','slow') keeps y=10.
        e = env(SCHEME + "parse(p,3,'Mode','slow');"
                "a=p.Results.y;b=p.Results.Mode;")
        self.assertEqual(e["a"][0, 0], 10)
        self.assertEqual(e["b"], "slow")

    def test_partial_and_case_insensitive_names(self):
        e = env(SCHEME + "parse(p,3,4,'sca',5);a=p.Results.Scale;"
                "b=p.Results.y;")
        self.assertEqual(e["a"][0, 0], 5)
        self.assertEqual(e["b"][0, 0], 4)

    def test_struct_expand_and_skip(self):
        e = env(SCHEME
                + "parse(p,3,struct('Scale',7,'Mode','slow'));"
                "a=p.Results.y;b=p.Results.Scale;c=p.Results.Mode;")
        self.assertEqual(e["a"][0, 0], 10)
        self.assertEqual(e["b"][0, 0], 7)
        self.assertEqual(e["c"], "slow")

    def test_keep_unmatched_and_handle_alias(self):
        e = env(SCHEME + "q=p;q.KeepUnmatched=true;"
                "parse(q,1,2,'Nope',9,'Scale',2);"
                "a=q.Unmatched.Nope;b=p.KeepUnmatched;"
                "c=p.Results.Scale;")
        self.assertEqual(e["a"][0, 0], 9)
        self.assertTrue(e["b"][0, 0])    # alias sees the write
        self.assertEqual(e["c"][0, 0], 2)

    def test_method_forms_and_repeat_last_wins(self):
        e = env("p=inputParser();p.addRequired('x');"
                "p.addParameter('Scale',1);"
                "p.parse(3,'Scale',2,'Scale',3);"
                "a=p.Results.x;b=p.Results.Scale;")
        self.assertEqual(e["a"][0, 0], 3)
        self.assertEqual(e["b"][0, 0], 3)

    def test_validateattributes_validator(self):
        e = env("p=inputParser;"
                "addRequired(p,'x',@(v) validateattributes("
                "v,{'numeric'},{'scalar','positive'}));"
                "parse(p,3);a=p.Results.x;")
        self.assertEqual(e["a"][0, 0], 3)
        with self.assertRaises(Exception):
            env("p=inputParser;"
                "addRequired(p,'x',@(v) validateattributes("
                "v,{'numeric'},{'scalar'}));parse(p,[1 2]);")

    def test_default_not_validated(self):
        # Octave oracle: a default failing its validator passes
        # when the input is not supplied.
        e = env("p=inputParser;addOptional(p,'y','txt',@isnumeric);"
                "parse(p);a=p.Results.y;")
        self.assertEqual(e["a"], "txt")

    def test_case_sensitive_and_no_partial(self):
        with self.assertRaises(Exception):
            env(SCHEME + "p.CaseSensitive=true;"
                "parse(p,3,4,'scale',2);")
        with self.assertRaises(Exception):
            env(SCHEME + "p.PartialMatching=false;"
                "parse(p,3,4,'Sca',2);")
        with self.assertRaises(Exception):
            env(SCHEME + "p.StructExpand=false;"
                "parse(p,3,4,struct('Scale',2));")

    def test_errors(self):
        bad = [
            SCHEME + "parse(p,'hi');",               # validator
            SCHEME + "parse(p);",                    # too few
            SCHEME + "parse(p,3,4,'Nope',1);",       # unknown
            SCHEME + "parse(p,3,4,'Scale');",        # missing value
            "p=inputParser;addRequired(p,'x');parse(p,1,2);",
            "p=inputParser;addRequired(p,'x');"
            "addRequired(p,'x');",                   # duplicate
            "p=inputParser;addOptional(p,'y',1);"
            "addRequired(p,'x');",                   # order
            "p=inputParser;addParameter(p,'B',2);"
            "addOptional(p,'a',1);",                 # order
            "p=inputParser;addParameter(p,'Scale',1);"
            "addParameter(p,'Scan',2);parse(p,'S',3);",  # ambiguous
            "p=inputParser;p.Results=3;",            # read-only
            "p=inputParser;p.Nope=3;",               # unknown prop
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_function_name_in_error(self):
        with self.assertRaises(Exception) as cm:
            env("p=inputParser;p.FunctionName='myfun';"
                "addRequired(p,'x',@isnumeric);parse(p,'a');")
        self.assertIn("myfun", str(cm.exception))

    def test_properties_methods_surface(self):
        e = env("p=inputParser;a=properties(p);b=methods(p);"
                "c=isprop(p,'Results');d=ismethod(p,'parse');"
                "f=isprop(p,'Nope');")
        self.assertIn(["Results"], e["a"].data)
        self.assertIn(["parse"], e["b"].data)
        self.assertTrue(e["c"][0, 0])
        self.assertTrue(e["d"][0, 0])
        self.assertFalse(e["f"][0, 0])

    def test_old_addparameter_form_kept(self):
        # fuzz899/compat902 two-number registry form still works.
        e = env("h=addParameter(2,4);a=h.Stored;")
        self.assertEqual(e["a"][0, 0], 1)


if __name__ == "__main__":
    unittest.main()
