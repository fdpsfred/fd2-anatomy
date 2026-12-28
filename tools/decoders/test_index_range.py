"""An index outside the file makes dato_decoder.py and fdicon_decoder.py exit 1 and write
nothing, also when other indices of the same --samples list are fine. Reads the real game files.

Usage: python tools/decoders/test_index_range.py
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class IndexRange(unittest.TestCase):
    def decode(self, script, *args):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out"
            r = subprocess.run([sys.executable, str(HERE / script), *args, "--out-dir", str(out)],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            return r.returncode, sorted(p.name for p in out.glob("*"))

    def test_dato(self):
        self.assertEqual(self.decode("dato_decoder.py", "--idx", "999"), (1, []))
        self.assertEqual(self.decode("dato_decoder.py", "--samples", "0,999"), (1, []))
        code, files = self.decode("dato_decoder.py", "--idx", "0")
        self.assertEqual((code, len(files)), (0, 2))

    def test_fdicon(self):
        for args in (("--decode", "9999"), ("--decode", "-1"), ("--samples", "0,9999")):
            self.assertEqual(self.decode("fdicon_decoder.py", *args), (1, []), args)
        code, files = self.decode("fdicon_decoder.py", "--decode", "0")
        self.assertEqual((code, len(files)), (0, 1))


if __name__ == "__main__":
    unittest.main()
