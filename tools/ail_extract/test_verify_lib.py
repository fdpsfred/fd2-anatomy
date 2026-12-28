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
            for k, data in enumerate(builder.emit_module(m)[0] for m in builder.modules()):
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
        lib = sorted(V.omf.objects(V.LIB), key=lambda o: sorted(o.publics))
        for a, b in zip(lib, sorted(self.objects, key=lambda o: sorted(o.publics)), strict=True):
            self.assertEqual([(s.name, bytes(s.data)) for s in a.segs[1:]],
                             [(s.name, bytes(s.data)) for s in b.segs[1:]])
            self.assertEqual(sorted(a.publics), sorted(b.publics))
            self.assertEqual(a.fixups, b.fixups)

    def test_the_interrupt_flag_functions_are_the_librarys(self):
        # 0x37F86 is a JMP to 0x3ED58 (PUSHFD, POP EAX, CLI, RET); both lie between the library's functions
        lib = V.Library(self.objs, self.orig)
        body = {b.name: bytes(lib.bytes_at(pos, b.size)).hex() for b, pos in lib.where.items()
                if b.start in (0x37F86, 0x3ED58)}
        self.assertEqual({n: h[:2] if n == "AIL_disable_interrupts" else h for n, h in body.items()},
                         {"AIL_disable_interrupts": "e9", "AIL_internal_disable_interrupts_inner": "9c58fac3"})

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
        lib = V.Library(self.objs, self.orig)
        (i, _), off = lib.where[table]
        lib.where[table] = (i, "_DATA"), off
        self.only(V.layout(self.orig, lib), MIXER_A, "segment")

    def test_a_moved_block_and_other_padding_are_reported(self):
        at = {b.name: b for b in self.orig.blocks}
        lib = V.Library(self.objs, self.orig)
        last = at["data_ail_isr_saved_caller_esp_ptr"]          # two bytes of padding in front of it
        seg, off = lib.where[last]
        lib.data[seg][off - 1] ^= 0xFF
        self.only(V.layout(self.orig, lib), last.name, "other padding")
        lib.data[seg][off - 1] ^= 0xFF
        lib.where[last] = seg, off - 2
        found = V.layout(self.orig, lib)
        self.assertIn("%s: 0 bytes behind data_ail_isr_saved_caller_ss, the original 2" % last.name, found)
        lib = V.Library(self.objs, self.orig)
        block = at["AIL_internal_unlock_inner"]
        seg, off = lib.where[block]
        lib.where[block] = seg, off - 1
        found = V.layout(self.orig, lib)
        self.assertIn("%s: not in the original's order" % block.name, found)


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

    def test_every_locked_range_is_the_originals_item_by_item(self):
        calls = V.lock_calls(self.orig, self.exe)
        self.assertEqual({"%#x %s" % (c.address, c.function): c.differences for c in calls if c.differences}, {})
        for c in calls:
            self.assertEqual(c.original[1] - c.original[0], c.rebuilt[1] - c.rebuilt[0], "%#x" % c.address)
            self.assertEqual(sum(p.size for p in c.pieces), c.original[1] - c.original[0] + 1)

    def test_the_locked_ranges_hold_what_the_originals_hold(self):
        calls = V.lock_calls(self.orig, self.exe)
        mixer = next(c for c in calls if c.address == 0x49620)
        self.assertEqual((mixer.function, mixer.original), ("VMM_lock_range", (0x47638, 0x495FF)))
        self.assertIn("AIL_internal_mix_loop_00", [p.name for p in mixer.pieces])
        self.assertEqual(sum(b.name.startswith("AIL_internal_dpmi_lock_") for b in self.orig.blocks
                             if any(c.address in range(b.start, b.start + b.size) for c in calls)), 5)
        # 0x538a0-0x538c0, both ends included: the last byte is behind the mixer's variables, the
        # first of a table of the C library's matherr
        variables = next(c for c in calls if c.address == 0x4960E)
        self.assertEqual([p.name for p in variables.pieces][-2:],
                         ["ail_mix_pitch_int_plus_one", "data_crt_math_function_name_ptr_table"])
        # the padding in front of a variable is held too
        timer = next(c for c in calls if c.address == 0x3F100)
        self.assertIn((None, 2), [(p.name, p.size) for p in timer.pieces])

    def test_every_call_of_the_lock_functions_is_compared_or_named(self):
        calls = V.lock_calls(self.orig, self.exe)
        outside, problems = V.other_lock_calls(self.orig, self.exe, calls)
        self.assertEqual(problems, [])
        self.assertEqual({name for _, name, _ in outside},
                         {"MEM_alloc_lock", "MEM_free_lock", "MEM_alloc_DOS", "VMM_lock", "VMM_unlock",
                          "fd2_set_bgm_track_with_fade"})

    def test_a_call_from_a_function_the_inventory_lacks_is_reported(self):
        calls = [c for c in V.lock_calls(self.orig, self.exe) if c.caller != "AIL_internal_register_mix_globals"]
        problems = V.other_lock_calls(self.orig, self.exe, calls)[1]
        self.assertEqual(len(problems), 2, problems)
        self.assertIn("0x49620", problems[1])

    def test_a_call_only_the_build_has_is_reported(self):
        end = max(o["base_addr"] + o["virt_size"] for o in self.exe.image.objs if self.exe.image.obj_of(o["base_addr"])["idx"] == 1)
        at, code = end - 8, self.exe.image.img
        old = bytes(code[at:at + 5])
        code[at:at + 5] = b"\xe8" + ((self.exe.publics["VMM_lock"][1] - at - 5) & 0xFFFFFFFF).to_bytes(4, "little")
        self.addCleanup(code.__setitem__, slice(at, at + 5), old)
        self.assertEqual(len(V.other_lock_calls(self.orig, self.exe, V.lock_calls(self.orig, self.exe))[1]), 1)

    def call(self, address):
        return next(c for c in V.lock_calls(self.orig, self.exe) if c.address == address)

    def test_a_game_variable_in_the_padding_of_a_locked_range_is_reported(self):
        timer = self.call(0x3F100)
        padding = next(p for p in timer.pieces if p.name is None)
        self.exe.publics["fd2_stray"] = (2, timer.rebuilt[0] + padding.at)
        self.addCleanup(self.exe.publics.pop, "fd2_stray")
        found = self.call(0x3F100).differences
        self.assertEqual(len(found), 2, found)
        self.assertIn("+%#x fd2_stray+0x0 (2)" % padding.at, found[0])

    def test_a_game_call_that_unlocks_instead_of_locking_is_reported(self):
        lock, unlock = (self.exe.publics[n][1] for n in ("VMM_lock", "VMM_unlock"))
        code, start = self.exe.image.img, self.exe.publics["MEM_alloc_lock"][1]
        at = next(a for a in range(start, start + 0x40)
                  if code[a] == 0xE8 and a + 5 + int.from_bytes(code[a + 1:a + 5], "little", signed=True) == lock)
        old = bytes(code[at + 1:at + 5])
        code[at + 1:at + 5] = ((unlock - at - 5) & 0xFFFFFFFF).to_bytes(4, "little")
        self.addCleanup(code.__setitem__, slice(at + 1, at + 5), old)
        self.assertEqual(len(V.other_lock_calls(self.orig, self.exe, V.lock_calls(self.orig, self.exe))[1]), 2)

    def test_a_symbol_the_original_has_elsewhere_is_reported_in_the_padding(self):
        timer = self.call(0x3F100)
        padding = next(p for p in timer.pieces if p.name is None)
        self.addCleanup(self.exe.publics.__setitem__, "MEM_use_malloc", self.exe.publics["MEM_use_malloc"])
        self.exe.publics["MEM_use_malloc"] = (2, timer.rebuilt[0] + padding.at)
        self.assertEqual(len(self.call(0x3F100).differences), 2)

    def test_other_data_behind_the_mixers_variables_is_reported(self):
        last = self.call(0x4960E).rebuilt[1]            # the first pointer of the C library's table
        self.exe.image.fix[last] += 1
        self.addCleanup(self.exe.image.fix.__setitem__, last, self.exe.image.fix[last] - 1)
        self.assertEqual(len(self.call(0x4960E).differences), 2)

    def test_two_variables_in_the_other_order_are_reported(self):
        at = {b.name: b for b in self.orig.blocks}
        a, b = at["data_ail_pit_divisor_current"], at["data_ail_isr_timer_period_us"]
        where = self.exe.where
        where[a], where[b] = where[b], where[a]
        try:
            self.assertEqual(len(self.call(0x3F100).differences), 4)
        finally:
            where[a], where[b] = where[b], where[a]

    def test_a_range_of_another_length_is_reported(self):
        lock = self.call(0x3F100)
        at = next(pos[1] for b, pos in self.exe.where.items() if b.name == lock.caller) + lock.address \
            - self.orig.address[lock.caller]
        code = self.exe.image.img
        push = next(i for i in (at - 4, at - 9) if int.from_bytes(code[i:i + 4], "little") == lock.rebuilt[1])
        code[push] += 1
        self.addCleanup(code.__setitem__, push, code[push] - 1)
        found = self.call(0x3F100).differences
        self.assertIn("%d bytes, the original %d" % (0xBB2, 0xBB1), found)


if __name__ == "__main__":
    unittest.main()
