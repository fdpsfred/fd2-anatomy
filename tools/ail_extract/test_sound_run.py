#!/usr/bin/env python3
"""test_sound_run.py -- the parts of sound_run.py that need no DOSBox-X.

    python tools/ail_extract/test_sound_run.py
"""
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound_run as R  # noqa: E402

CALL = 0x49620              # AIL_internal_register_mix_globals: CALL VMM_lock_range


class HaltedCopy(unittest.TestCase):
    def test_only_the_call_is_replaced_by_a_jump_to_itself(self):
        exe = R.dosrun.ORIGINAL_EXE
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "FD2.EXE"
            R.halted_copy(exe, CALL, out)
            a, b = R.V.asm_align.Image(exe).img, R.V.asm_align.Image(out).img
        self.assertEqual([(i, a[i], b[i]) for i in range(len(a)) if a[i] != b[i]],
                         [(CALL, 0xE8, 0xEB), (CALL + 1, 0x5F, 0xFE)])


class Configuration(unittest.TestCase):
    def test_no_snapshot_is_due_while_dos_starts(self):
        # a save that fails then opens a message box, and DOSBox-X waits for it until it is killed
        with tempfile.TemporaryDirectory() as d:
            text = R.write_conf(Path(d)).read_text(encoding="latin-1")
        interval = int(next(line for line in text.splitlines() if line.startswith("autosave=")).split("=")[1].split()[0])
        self.assertGreaterEqual(interval, 10)
        self.assertIn("sbtype=sb16", text)
        self.assertLess(text.index(R.BLASTER), text.index("\nKEYINJ.COM\n"))


class Arguments(unittest.TestCase):
    def test_the_two_pushes_before_a_call_read_from_memory(self):
        # push 0x1f95ff / push 0x1d7638 / call, as loaded 0x1b0000 above the link address
        ram = bytes(16) + b"\x68" + struct.pack("<I", 0x1F95FF) + b"\x68" + struct.pack("<I", 0x1D7638) + b"\xe8"
        self.assertEqual(R.pushed(ram, 26), (0x1D7638, 0x1F95FF))

    def test_the_first_argument_can_be_the_higher_address(self):
        ram = bytes(16) + b"\x68" + struct.pack("<I", 0x1000) + b"\x68" + struct.pack("<I", 0x2000) + b"\xe8"
        self.assertEqual(R.pushed(ram, 26), (0x2000, 0x1000))

    def test_the_size_of_the_range_tells_tables_in_another_object_apart(self):
        # the same two symbols; in the second memory the table lies behind the function
        sizes = []
        for table, function in ((0x1000, 0x2000), (0x9000, 0x2000)):
            code = b"\x68" + struct.pack("<I", function) + b"\x68" + struct.pack("<I", table) + b"\xe8"
            ram = code + bytes(16) + struct.pack("<II", table, function)
            side = SimpleNamespace(tag="test", physical=lambda ram, a: a, meaning=lambda ram, p: "",
                                   locator=SimpleNamespace(base=lambda ram, n: 16, objects={2: SimpleNamespace(size=64)}))
            sizes.append(R.observe_lock(side, [ram], 10)["bytes locked"])
        self.assertEqual(sizes, [0x1001, 0x7001])


class InterruptChain(unittest.TestCase):
    def test_the_return_addresses_down_to_the_one_asked_for(self):
        # code: two CALL rel32 at 0 and 8, one CALL through a register at 16; the interrupt's stack
        # ends at 0x140 and holds, from its end down: a return into A, a saved register, a return
        # into B, and below that what an earlier interrupt left there
        ram = bytearray(0x140)
        ram[0], ram[8], ram[16:18] = 0xE8, 0xE8, b"\xff\xd0"
        for at, value in ((0x13C, 5), (0x138, 0x77), (0x134, 13), (0x130, 18)):
            struct.pack_into("<I", ram, at, value)
        names = {5: "AIL_a+0x5", 13: "AIL_b+0xd", 18: "AIL_c+0x12"}
        side = SimpleNamespace(tag="test", dword=lambda ram, a: struct.unpack_from("<I", ram, a)[0],
                               meaning=lambda ram, p: names.get(p, "%#x" % p),
                               by_name={R.ISR_STACK: SimpleNamespace(start=0x138, size=8)})
        self.assertEqual(R.interrupt_chain(side, bytes(ram), {"AIL_b"}), ["AIL_a", "AIL_b"])
        self.assertEqual(R.interrupt_chain(side, bytes(ram), {"AIL_c"}), ["AIL_a", "AIL_b", "AIL_c"])


if __name__ == "__main__":
    unittest.main()
