"""verify_dead.py on the current src/: an index loaded through an enum constant, a table or the
sprite tables of the spell-cast sequence is found; the three unused ones are not.

Usage: python tools/rsrc_unresolved/test_verify_dead.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_dead  # noqa: E402


class Loads(unittest.TestCase):
    def test_constants_and_tables_count_as_loads(self):
        loads, _ = verify_dead.collect()
        for idx, where in ((0x00, "main.c"), (0x04, "main.c"), (0x30, "audio.c"), (0x5B, "spellcin.c"),
                           (0x3D, "chtrans.c"), (0x2B, "anispell.c"), (0x52, "anispell.c")):
            self.assertIn(where, " ".join(loads.get(idx, [])), hex(idx))

    def test_the_unused_ones(self):
        loads, exprs = verify_dead.collect()
        self.assertEqual([i for i in sorted(verify_dead.UNUSED) if i in loads], [])
        self.assertIn(("anicine.c", "image1_idx"), exprs)
        self.assertNotIn("FDOTHER_CHINESE_FONT", [e for _, e in exprs])


if __name__ == "__main__":
    unittest.main()
