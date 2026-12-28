"""The objects bin_to_omf.py emits, read back and compared with FD2.LE. verify_lib.py compares the
contents; here it is where the library is cut and what the segments are.

Needs the pipeline's intermediate files (what step 5 of _index.md reads).
Run: python tools/ail_extract/test_modules.py [-v] [Class[.test]]
"""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "compiler_id"))
import bin_to_omf  # noqa: E402
import omf  # noqa: E402

PARAGRAPH, DWORD = 3, 5         # SEGDEF alignment


def read_back(data: bytes):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "x.obj"
        p.write_bytes(data)
        return omf.parse(p)


def alignments(data: bytes) -> list:
    """The alignment field of every SEGDEF record."""
    out, i = [], 0
    while i < len(data):
        if data[i] == 0x99:
            out.append(data[i + 3] >> 5)
        i += 3 + int.from_bytes(data[i + 1:i + 3], "little")
    return out


class Modules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.builder = bin_to_omf.BinToOmfBuilder()
        cls.modules = cls.builder.modules()
        cls.raw = [cls.builder.emit_module(m)[0] for m in cls.modules]
        cls.objects = [read_back(r) for r in cls.raw]

    def test_the_library_is_cut_where_the_original_shows_a_module_border(self):
        # The first and the last function or table of each: the C library's functions lie behind all of
        # them but the fourth, and nine zero bytes behind that.
        address = {d["name"]: int(d["addr"], 16) for d in self.builder.inv["data_items"]}
        address.update((f["name"], int(f["entry"], 16)) for f in self.builder.inv["functions"])
        found = []
        for m in self.modules:
            start, end = m.parts["_TEXT"]
            inside = sorted((a, n) for n, a in address.items() if start <= a < end)
            found.append((inside[0][1], inside[-1][1]))
        self.assertEqual(found, [
            ("AIL_internal_init_globals_once", "AIL_internal_dpmi_unlock_main_3c6d3"),
            ("AIL_internal_lock_inner", "AIL_internal_register_state_globals"),
            ("AIL_internal_dpmi_lock_state_arrays", "AIL_internal_dpmi_unlock_state_arrays_3fa8c"),
            ("AIL_internal_dpmi_lock_dig_mixer", "AIL_internal_dpmi_unlock_voc_dispatcher_41d91"),
            ("AIL_internal_dpmi_lock_mdi_state_arrays", "AIL_internal_dpmi_unlock_wave_synth_45c9d"),
            ("data_ail_dig_mixer_format_finaliser_dispatch_table_a", "AIL_internal_register_mix_globals")])

    def test_every_function_and_data_item_is_in_exactly_one_object(self):
        names = [n for o in self.objects for _, _, n in o.publics]
        self.assertEqual(len(names), len(set(names)))
        wanted = {x["name"] for x in self.builder.inv["functions"] + self.builder.inv["data_items"]}
        self.assertEqual(wanted - set(names), set())

    def test_a_segment_has_its_class_and_alignment(self):
        for raw, o in zip(self.raw, self.objects):
            for align, s in zip(alignments(raw), o.segs[1:], strict=True):
                self.assertEqual((s.cls, align), {"_TEXT": ("CODE", PARAGRAPH), "_BSS": ("BSS", DWORD)}
                                 .get(s.name, ("DATA", DWORD)), s.name)

    def test_uninitialized_data_takes_no_room_in_the_file(self):
        bss = [s for o in self.objects for s in o.segs[1:] if s.name == "_BSS"]
        self.assertEqual(len(bss), 4)
        for s in bss:
            self.assertFalse(any(s.filled))
        for o in self.objects:
            for s in o.segs[1:]:
                self.assertTrue(s.name == "_BSS" or all(s.filled), s.name)

    def test_the_character_table_is_the_c_librarys(self):
        # 0x51840 holds the 257 bytes of _IsTable, module istable of CLIB3S.LIB; five instructions of ail_drv use it
        self.assertEqual({s.name for o in self.objects for s in o.segs[1:]}, {"_TEXT", "CONST", "_DATA", "_BSS"})
        users = [m.name for m, o in zip(self.modules, self.objects) for f in o.fixups if f.target == "_IsTable"]
        self.assertEqual(users, ["ail_drv"] * 5)

    def test_the_uninitialized_data_of_the_first_module_ends_where_the_c_librarys_begins(self):
        # 0x5419C is __nheap_clean of the module heapmod, which _nmalloc and _nfree write
        self.assertEqual(self.modules[0].parts["_BSS"], [0x54158, 0x5419C])

    def test_only_what_leaves_a_module_is_a_self_relative_fixup(self):
        for o in self.objects:
            own = {n for _, _, n in o.publics}
            self.assertEqual({f.target for f in o.fixups if f.self_relative} & own, set())

    def test_per_item_mode_uses_the_same_kind_of_segment(self):
        for d in self.builder.inv["data_items"]:
            if d["addr"] not in self.builder.subsumed_children:
                o = read_back(self.builder.emit_data_item_obj(d)[0])
                self.assertEqual([(s.name, s.cls) for s in o.segs[1:]],
                                 [("_TEXT", "CODE") if self.builder.in_code_segment(d) else ("_DATA", "DATA")],
                                 d["name"])


if __name__ == "__main__":
    unittest.main()
