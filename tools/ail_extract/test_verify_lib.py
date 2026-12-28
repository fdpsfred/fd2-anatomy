"""verify_lib.py against the library the generator emits: no difference as it is, and one
reported difference for each thing that is changed in it.

Needs the pipeline's intermediate files (what step 5 of _index.md reads).
Run: python tools/ail_extract/test_verify_lib.py [-v] [Class[.test]]
"""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bin_to_omf  # noqa: E402
import verify_lib as V  # noqa: E402

MIXER_A = "data_ail_dig_mixer_format_finaliser_dispatch_table_a"


class Library(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orig = V.Original()
        builder = bin_to_omf.BinToOmfBuilder()
        cls.objects = []
        with tempfile.TemporaryDirectory() as d:
            for k, data in enumerate((builder.emit_ail_code_consolidated()[0],
                                      builder.emit_ail_data_consolidated()[0])):
                p = Path(d) / ("%d.obj" % k)
                p.write_bytes(data)
                cls.objects.append(V.omf.parse(p))

    def setUp(self):
        self.objs = copy.deepcopy(self.objects)

    def at(self, name):
        """(object, segment index, offset) of a public symbol."""
        return next((o, s, off) for o in self.objs for s, off, n in o.publics if n == name)

    def differences(self):
        return V.compare(self.orig, V.Library(self.objs, self.orig))

    def test_the_emitted_library_has_no_difference(self):
        self.assertEqual(self.differences(), [])

    def test_the_library_in_the_repository_is_the_emitted_one(self):
        lib = sorted(V.omf.objects(V.LIB), key=lambda o: o.segs[1].name, reverse=True)  # _TEXT, _DATA
        self.assertEqual(len(lib), 2)
        for a, b in zip(lib, self.objects):
            self.assertEqual([(s.name, bytes(s.data)) for s in a.segs[1:]],
                             [(s.name, bytes(s.data)) for s in b.segs[1:]])
            self.assertEqual(sorted(a.publics), sorted(b.publics))
            self.assertEqual(a.fixups, b.fixups)

    def test_a_changed_byte_is_reported(self):
        o, s, off = self.at("AIL_startup")
        before = self.differences()
        o.segs[s].data[off] ^= 0xFF
        new = [m for m in self.differences() if m not in before]
        self.assertEqual(len(new), 1)
        self.assertIn("AIL_startup+0x0", new[0])

    def only(self, new, name, *texts):
        self.assertEqual(len(new), 1, new)
        for t in (name,) + texts:
            self.assertIn(t, new[0])

    def test_a_branch_to_another_place_is_reported(self):
        o, s, off = self.at("AIL_startup")
        b = next(b for b in self.orig.blocks if b.name == "AIL_startup")
        fixed = {f.off - off for f in o.fixups}
        at = next(i for i, (kind, _) in sorted(self.orig.refs[b].items())
                  if kind == "rel" and i not in fixed)
        o.segs[s].data[off + at] ^= 0x01
        self.only(self.differences(), "AIL_startup+%#x" % at, "rel reference")

    def test_a_fixup_to_another_symbol_is_reported(self):
        o, s, off = self.at(MIXER_A)
        f = next(f for f in o.fixups if off <= f.off < off + 0x200)
        f.target = "AIL_startup"
        self.only(self.differences(), "%s+%#x" % (MIXER_A, f.off - off), "abs reference")

    def test_a_missing_fixup_is_reported(self):
        o, s, off = self.at(MIXER_A)
        f = next(f for f in o.fixups if off <= f.off < off + 0x200)
        o.fixups.remove(f)
        self.only(self.differences(), "%s+%#x" % (MIXER_A, f.off - off), "the original has abs")

    def test_an_extra_fixup_is_reported(self):
        o, s, off = self.at(MIXER_A)
        fixed = {f.off - off for f in o.fixups}
        free = next(i for i in range(0, 0x200, 4) if i not in fixed)
        o.fixups.append(V.omf.Fixup(s, off + free, 4, False, "ext", "AIL_startup", 0))
        self.only(self.differences(), "%s+%#x" % (MIXER_A, free), "a fixup the original does not have")

    def test_a_label_at_another_place_is_reported(self):
        blocks = {b.name for b in self.orig.blocks}
        labels = [n for o in self.objs for _, _, n in o.publics if n not in blocks]
        for o in self.objs:
            o.publics = [(s, off + (n not in blocks), n) for s, off, n in o.publics]
        new = self.differences()
        self.assertEqual(sorted(m.split(":")[0] for m in new), sorted(labels))

    def test_the_layout_of_the_emitted_library_is_the_originals(self):
        self.assertEqual(V.layout(self.orig, V.Library(self.objs, self.orig)), [])

    def test_a_block_out_of_place_is_reported(self):
        table = next(b for b in self.orig.blocks if b.name == MIXER_A)
        for pos, text in ((("_DATA", 8), "segment _DATA"), (("_TEXT", 8), "order"),
                          (None, "alignment")):
            lib = V.Library(self.objs, self.orig)
            seg, off = lib.where[table]
            lib.where[table] = pos or (seg, off - 4)
            self.only(V.layout(self.orig, lib), MIXER_A, text)


class LinkedExe(unittest.TestCase):
    """The production build (python tools/fd2_build/build_fd2.py)."""

    @classmethod
    def setUpClass(cls):
        out = HERE.parents[1] / "workspace" / "fd2_build" / "exe" / "out"
        cls.orig = V.Original()
        cls.exe = V.Linked(out / "FD2.EXE", out / "fd2.map", cls.orig)

    def test_the_library_in_the_build_has_no_difference(self):
        self.assertEqual(V.compare(self.orig, self.exe), [])
        self.assertEqual(V.layout(self.orig, self.exe), [])

    def test_the_locked_ranges_hold_what_the_originals_hold(self):
        calls = V.lock_calls(self.orig, self.exe)
        mixer = next(c for c in calls if c.address == 0x49620)
        self.assertEqual((mixer.function, mixer.original), ("VMM_lock_range", (0x47638, 0x495FF)))
        self.assertIn("AIL_internal_mix_loop_00", mixer.held)
        self.assertEqual(sum(b.name.startswith("AIL_internal_dpmi_lock_") for b in self.orig.blocks
                             if any(c.address in range(b.start, b.start + b.size) for c in calls)), 5)
        # 0x538a0-0x538c0, both ends included: the last byte is behind the mixer's variables, and
        # what lies there is a CRT table in the original, the library's next variable in the build.
        # The get_eflags functions come from src/crt/crt.c, which is linked outside the library.
        self.assertEqual({c.address: [d.split(":")[0] for d in c.differences]
                          for c in calls if c.differences}, {
            0x37854: ["crt_equivalent_get_eflags_thunk"], 0x3C6E7: ["crt_equivalent_get_eflags_thunk"],
            0x3F112: ["crt_equivalent_get_eflags"], 0x4960E: ["data_ail_log_timer_handle"]})

    def test_a_function_of_the_game_in_a_locked_range_is_reported(self):
        mixer = next(c for c in V.lock_calls(self.orig, self.exe) if c.address == 0x49620)
        self.exe.publics["fd2_stray"] = (1, mixer.rebuilt[0] + 0x10)
        self.addCleanup(self.exe.publics.pop, "fd2_stray")
        mixer = next(c for c in V.lock_calls(self.orig, self.exe) if c.address == 0x49620)
        self.assertEqual([d.split(":")[0] for d in mixer.differences], ["fd2_stray"])


if __name__ == "__main__":
    unittest.main()
