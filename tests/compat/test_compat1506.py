#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1506 guard: imread decodes baseline JPEG.

Witness: corpus48 histogram_equalization.m died at line 15
rgb2gray(imread('../images/head1.jpg')) with "format unknown":
JPEG was not readable at all.  Now SOF0/SOF1 Huffman JPEG
(gray, 4:4:4, 4:2:0, restart markers) decodes from the spec
with no new dependency; colour returns m-by-n-by-3 double in
[0, 255] (MATLAB's shape, so rgb2gray(imread(...)) works),
gray returns m-by-n.  Progressive JPEG and truncated files
raise a clear Persian EvalError.  Expected means/corners below
are PIL/libjpeg's decode of the same embedded bytes (the
independent oracle); tolerance 2 units covers IDCT rounding
and chroma upsampling differences.
"""
import base64
import os
import tempfile
import unittest

import numpy as np

import mr

GRAY_B64 = (
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkS"
    "Ew8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAAQ"
    "ABABAREA/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgED"
    "AwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2Jy"
    "ggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1"
    "dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJ"
    "ytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/9oACAEBAAA/APOk8Hf9M/0q"
    "wng7/pn+le8p4O/6Z/pVhPB3/TP9K//Z"
)
C420_B64 = (
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgMCAgMDAwMEAwMEBQgFBQQEBQoH"
    "BwYIDAoMDAsKCwsNDhIQDQ4RDgsLEBYQERMUFRUVDA8XGBYUGBIUFRT/2wBDAQME"
    "BAUEBQkFBQkUDQsNFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQU"
    "FBQUFBQUFBQUFBQUFBT/wAARCAAYACADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEA"
    "AAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIh"
    "MUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6"
    "Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZ"
    "mqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx"
    "8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREA"
    "AgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAV"
    "YnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hp"
    "anN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPE"
    "xcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwCP"
    "bNPJ5bzw9PulwD+q02W3njXCtBt9FuUXP1xT1N2CfInIU9dspTA+gYVbCXckQ23l"
    "yjD+HfI38nzWsYzg7xqW8uW/6o6FiKsF7rt80igFukhXy5IEUdR9pjP6npVhY9Qd"
    "lMSqxPUG8gx19hSTWerMDtuJ9o/56faF/wDa4qp5GsLwbnC9jmQfzuTVpuOqmm/+"
    "vX/26PWo5lUUbymvvg/1LS22+Tc5ZRjjNwq/zIrUtdPtpxj+0fLftjUUGP8AyJRR"
    "XnSm2m309TyI0IVfiX4L9UaA0yKOMr/wkNwn+5qsY/8AZ6H0q3AyPE91k9d2vwg/"
    "iC9FFZ0tNYtr0bX6nn1aCo3cHb/t2H/yJ//Z"
)
C444_B64 = (
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgICAgMCAgIDAwMDBAYEBAQEBAgG"
    "BgUGCQgKCgkICQkKDA8MCgsOCwkJDRENDg8QEBEQCgwSExIQEw8QEBD/2wBDAQMD"
    "AwQDBAgEBAgQCwkLEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ"
    "EBAQEBAQEBAQEBAQEBD/wAARCAANABEDAREAAhEBAxEB/8QAHwAAAQUBAQEBAQEA"
    "AAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIh"
    "MUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6"
    "Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZ"
    "mqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx"
    "8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREA"
    "AgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAV"
    "YnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hp"
    "anN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPE"
    "xcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwCP"
    "bdTyeTJd2/A4UuoP45WueeKhQblqvmdtLESpq0fxk1+CGy291GuFktdvot3Gufri"
    "tqee0Iq0m2/Nzf5HTHNMTSd1pbzl/mVfIk9LX/wNj/xp/wBv4b+T/wBPHd/bmO/m"
    "/wDJpf8AyRYku7y3mWKK6kXzTt+V2UAfRSK9WFlHXVfJ/mmeDSofWYc6svkvz0NR"
    "LfUZoVaPV7hDnGDLMRnHX/WA/rWdbGyw/p6Q/WDFDLIzum//ACWP+RP/AGDq/wD0"
    "Hj/5Mf8Ax+s/7Z8n/wCU/wD5UP8Asih/Sj/kf//Z"
)
RST_B64 = (
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAMCAgMCAgMDAwMEAwMEBQgFBQQEBQoH"
    "BwYIDAoMDAsKCwsNDhIQDQ4RDgsLEBYQERMUFRUVDA8XGBYUGBIUFRT/2wBDAQME"
    "BAUEBQkFBQkUDQsNFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQUFBQU"
    "FBQUFBQUFBQUFBQUFBT/wAARCAAYACADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEA"
    "AAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIh"
    "MUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6"
    "Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZ"
    "mqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx"
    "8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREA"
    "AgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAV"
    "YnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hp"
    "anN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPE"
    "xcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/90ABAAC/9oADAMBAAIR"
    "AxEAPwCPbNPJ5bzw9PulwD+q02W3njXCtBt9FuUXP1xT1N2CfInIU9dspTA+gYVb"
    "CXckQ23lyjD+HfI38nzWsYzg7xqW8uW/6o6FiKsF7rt80igFukhXy5IEUdR9pjP6"
    "npVhY9QdlMSqxPUG8gx19hSTWerMDtuJ9o/56faF/wDa4qp5GsLwbnC9jmQfzuTV"
    "puOqmm/+vX/26PWo5lUUbymvvg/1P//QRbbfJucsoxxm4Vf5kVqWun204x/aPlv2"
    "xqKDH/kSiiuaU202+nqbxoQq/EvwX6o0BpkUcZX/AISG4T/c1WMf+z0PpVuBkeJ7"
    "rJ67tfhB/EF6KKzpaaxbXo2v1PPq0FRu4O3/AG7D/wCRP//Z"
)
PROG_B64 = (
    "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkS"
    "Ew8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJ"
    "CQwLDBgNDRgyIRwhMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIy"
    "MjIyMjIyMjIyMjIyMjL/wgARCAAYACADASIAAhEBAxEB/8QAFgABAQEAAAAAAAAA"
    "AAAAAAAAAAIB/8QAFwEAAwEAAAAAAAAAAAAAAAAAAAECA//aAAwDAQACEAMQAAAB"
    "wpuKSaVZGdgj/8QAGhABAAIDAQAAAAAAAAAAAAAAABEhAQIQIv/aAAgBAQABBQLl"
    "rWtGz1yMIQ//xAAXEQADAQAAAAAAAAAAAAAAAAAAARED/9oACAEDAQE/AaxaMlGo"
    "f//EABgRAAIDAAAAAAAAAAAAAAAAAAABEDHw/9oACAECAQE/ATVCP//EABwQAAEE"
    "AwEAAAAAAAAAAAAAAAABEDHhMjOSof/aAAgBAQAGPwIsstpVpafTNejYvZ//xAAh"
    "EAACAQMDBQAAAAAAAAAAAAAAAREhYdExUeGBkaGx8P/aAAgBAQABPyGrcShp2Gij"
    "XYW+hY/JoyD3H1nJH08kV5Ew48QjwD//2gAMAwEAAgADAAAAELYnvf/EABsRAAID"
    "AAMAAAAAAAAAAAAAAAABESExkbHR/9oACAEDAQE/EIsIFtcoS6LUdLw//8QAHREB"
    "AAEDBQAAAAAAAAAAAAAAAQAhMUFhgaHh8P/aAAgBAgEBPxAEs8dypnzeLNE//8QA"
    "IBABAAIABgMBAAAAAAAAAAAAAQARITFBYXHRUYHB4f/aAAgBAQABPxCrjjX8gzBr"
    "sCUBRIA0oPnLhx9qfZTwEmlr7E5VmzNGzzEvZU9SGaXj3KCqOO6On7+6f//Z"
)


def read(b64):
    return mr._image_read_jpeg("imread", base64.b64decode(b64))


class Test1506(unittest.TestCase):
    def test_gray_jpeg(self):
        img = read(GRAY_B64)
        self.assertEqual(img.shape, (16, 16))
        self.assertAlmostEqual(float(img.mean()), 127.5, delta=2)
        self.assertAlmostEqual(float(img[0, 0]), 0.0, delta=2)

    def test_colour_420_shape_and_values(self):
        img = read(C420_B64)
        self.assertEqual(img.shape, (24, 32, 3))
        self.assertAlmostEqual(float(img.mean()), 131.069, delta=2)
        for got, want in zip(img[0, 0], (137, 132, 126)):
            self.assertAlmostEqual(float(got), want, delta=2)

    def test_colour_444_odd_size(self):
        img = read(C444_B64)
        self.assertEqual(img.shape, (13, 17, 3))
        self.assertAlmostEqual(float(img.mean()), 128.629, delta=2)

    def test_restart_markers(self):
        img = read(RST_B64)
        self.assertEqual(img.shape, (24, 32, 3))
        self.assertAlmostEqual(float(img.mean()), 131.069, delta=2)

    def test_progressive_and_truncated_error_in_persian(self):
        with self.assertRaises(mr.EvalError):
            read(PROG_B64)
        data = base64.b64decode(C420_B64)
        with self.assertRaises(mr.EvalError):
            mr._image_read_jpeg("imread", data[:len(data) // 2])

    def test_rgb2gray_of_imread_jpeg(self):
        # the exact corpus48 line shape, through the interpreter
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "photo.jpg")
            with open(path, "wb") as fh:
                fh.write(base64.b64decode(C420_B64))
            r = mr.run_source(
                "I = rgb2gray(imread('%s')); s = size(I);"
                " m = mean(I(:)); info = imfinfo('%s');"
                " fmt = info.Format; w = info.Width;"
                " ct = info.ColorType;" % (path, path))
        self.assertEqual(r.env["fmt"], "jpg")
        self.assertEqual(float(r.env["w"][0, 0]), 32.0)
        self.assertEqual(r.env["ct"], "truecolor")
        self.assertEqual([float(v) for v in r.env["s"][0]],
                         [24.0, 32.0])
        self.assertGreater(float(r.env["m"][0, 0]), 0)


if __name__ == "__main__":
    unittest.main()
