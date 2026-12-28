"""The two objects bin_to_omf.py emits in consolidated mode, read back and compared with FD2.LE.

Needs the pipeline's intermediate files (what step 5 of _index.md reads).
Run: python tools/ail_extract/test_consolidated.py [-v] [Class[.test]]
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "compiler_id"))
sys.path.insert(0, str(HERE.parent / "shared_cache"))
sys.path.insert(0, str(HERE.parent / "program_analysis" / "data_audit"))
import bin_to_omf  # noqa: E402
import omf  # noqa: E402
import shared_cache  # noqa: E402
from parse_le_fixup import parse_le_header, parse_object_table  # noqa: E402

OBJECT_EXECUTABLE = 0x0004      # LE object table flag


def read_back(data: bytes):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "x.obj"
        p.write_bytes(data)
        return omf.parse(p)


class Objects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        builder = bin_to_omf.BinToOmfBuilder()
        cls.code_obj = builder.emit_ail_code_consolidated()[0]
        cls.code = read_back(cls.code_obj)
        cls.data = read_back(builder.emit_ail_data_consolidated()[0])
        cls.builder = builder
        cls.inv = json.loads(bin_to_omf.INVENTORY.read_text(encoding="utf-8"))
        blob = (shared_cache.game_dir() / "FD2.LE").read_bytes()
        cls.executable = [(o["base_addr"], o["base_addr"] + o["virt_size"])
                          for o in parse_object_table(blob, parse_le_header(blob))
                          if o["flags"] & OBJECT_EXECUTABLE]

    def in_code(self, item):
        a = int(item["addr"], 16)
        return any(lo <= a < hi for lo, hi in self.executable)

    def blocks(self):
        """{original address: segment offset} of every function, every other body range of a
        function (found through the jump from its entry's range into it) and every data item
        of the code object."""
        at = {n: off for s, off, n in self.code.publics}
        out = {int(d["addr"], 16): at[d["name"]] for d in self.inv["data_items"]
               if self.in_code(d)}
        text = self.code.segs[self.code.seg_index("_TEXT")].data
        sites = json.loads(bin_to_omf.REL32_SITES.read_text(encoding="utf-8"))
        for fn in self.inv["functions"]:
            entry = int(fn["entry"], 16)
            out[entry] = at[fn["name"]]
            ranges = [(int(lo, 16), int(hi, 16)) for lo, hi in fn["body_ranges"]]
            for lo, hi in ranges:
                if lo <= entry <= hi:
                    home = (lo, hi)
            for lo, hi in ranges:
                if (lo, hi) == home:
                    continue
                s = next(s for s in sites if s["parent_fn"] == fn["name"]
                         and home[0] <= int(s["inst_addr"], 16) <= home[1]
                         and lo <= int(s["target_addr"], 16) <= hi)
                inst = at[fn["name"]] + int(s["inst_addr"], 16) - entry
                field = inst + s["disp32_offset_in_inst"]
                disp = int.from_bytes(text[field:field + 4], "little", signed=True)
                out[lo] = field + 4 + disp - (int(s["target_addr"], 16) - lo)
        return out

    def test_the_original_order_is_kept(self):
        blocks = self.blocks()
        by_address = [blocks[a] for a in sorted(blocks)]
        self.assertEqual(by_address, sorted(by_address))

    def test_every_block_keeps_its_alignment(self):
        i = 0                               # the segment starts on a paragraph: SEGDEF A = 3
        while self.code_obj[i] != 0x99:
            i += 3 + int.from_bytes(self.code_obj[i + 1:i + 3], "little")
        self.assertEqual(self.code_obj[i + 3] >> 5, 3)
        moved = {hex(a): hex(off) for a, off in self.blocks().items() if (off - a) % 16}
        self.assertEqual(moved, {})

    def test_data_goes_to_the_segment_it_has_in_the_original(self):
        in_text = {n for s, _, n in self.code.publics if self.code.segs[s].name == "_TEXT"}
        in_data = {n for s, _, n in self.data.publics if self.data.segs[s].name == "_DATA"}
        code_items = {d["name"] for d in self.inv["data_items"] if self.in_code(d)}
        data_items = {d["name"] for d in self.inv["data_items"] if not self.in_code(d)}
        self.assertIn("data_ail_dig_mixer_format_finaliser_dispatch_table_a", code_items)
        self.assertEqual(code_items - in_text, set())
        self.assertEqual(code_items & in_data, set())
        self.assertEqual(data_items - in_data, set())
        self.assertEqual(data_items & in_text, set())

    def test_per_item_mode_uses_the_same_segments(self):
        for d in self.inv["data_items"]:
            if d["addr"] not in self.builder.subsumed_children:
                o = read_back(self.builder.emit_data_item_obj(d)[0])
                self.assertEqual([(s.name, s.cls) for s in o.segs[1:]],
                                 [("_TEXT", "CODE") if self.in_code(d) else ("_DATA", "DATA")], d["name"])


if __name__ == "__main__":
    unittest.main()
