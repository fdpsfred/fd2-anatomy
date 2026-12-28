"""extract_obj_bytes.py, extract_obj_funcs.py and crt_fid_match/omf_patch_segdef.py on the modules of
Watcom's own libraries (rebuild_info/link/omf_386.md).

    python tools/program_analysis/crt_callee_match/test_extract_obj.py

The reference for standard OMF modules is tools/compiler_id/omf.py, which refuses what it does not know."""
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "crt_fid_match"), str(HERE.parents[1] / "compiler_id")]

import extract_obj_bytes as eb  # noqa: E402
import extract_obj_funcs as ef  # noqa: E402
import omf  # noqa: E402
import omf_patch_segdef as patch  # noqa: E402
from omf_lib_extract import modules  # noqa: E402

WATCOM = Path(os.environ.get("WATCOM") or Path.home() / "Documents/WATCOM_9.5_series/WATCOM_9.5a")
DOS = WATCOM / "LIB386" / "DOS"


def records(b):
    i = 0
    while i < len(b):
        n = int.from_bytes(b[i + 1:i + 3], "little")
        yield b[i], b[i + 3:i + 2 + n], b[i:i + 3 + n]
        i += 3 + n


def module(lib, name):
    """The one module of a library whose THEADR names the source file `name`."""
    found = [m for m in modules(lib) if m[4:4 + m[3]].decode("latin-1").lower().replace("/", "\\")
             .split("\\")[-1].split(".")[0] == name]
    if len(found) != 1:
        raise AssertionError("%s: %d modules" % (name, len(found)))
    return found[0]


class Extract(unittest.TestCase):
    def test_fixups_of_standard_modules(self):
        """A 0x9D record has 4-byte target displacements; every fixup of the code is read."""
        seen = 0
        for b in modules(DOS / "EMU387.LIB") + modules(DOS.parent / "MATH387S.LIB"):
            if eb.is_easy(b):
                continue
            o = omf._parse(b, "module", 0)[0]
            funcs = eb.parse_obj(b)["by_func"]
            for name, f in funcs.items():
                want = {(x.off - f["offset"], x.width) for x in o.fixups
                        if x.seg == f["seg_idx"] and f["offset"] <= x.off < f["offset"] + f["size"]}
                self.assertEqual(set(map(tuple, f["fixups"])), want, name)
                seen += len(want)
        self.assertGreater(seen, 100)

    def test_fixup_fields(self):
        """A hand-made module: a target with a 4-byte displacement in front of another fixup, THREAD
        subrecords without an index (0x54: frame, method 5) and with one (0x01: target, method 0), and the widths of location types 1 (2 bytes), 9 (4) and 11 (6)."""
        def rec(t, body):
            r = bytes([t]) + (len(body) + 1).to_bytes(2, "little") + body
            return r + bytes([-sum(r) & 0xFF])

        def fix(loc, off, data):
            return bytes([0xC0 | loc << 2 | off >> 8, off & 0xFF]) + data

        def u4(v):
            return v.to_bytes(4, "little")

        b = (rec(0x80, b"\x01m") + rec(0x96, b"\x00\x05_TEXT\x04CODE")
             + rec(0x99, b"\x29" + u4(32) + b"\x02\x03\x01")
             + rec(0x91, b"\x00\x01\x01f" + u4(0) + b"\x00") + rec(0xA1, b"\x01" + u4(0) + bytes(32))
             + rec(0x9D, fix(9, 1, b"\x00\x01\x01" + u4(0x85868788)) + b"\x54\x01\x01"
                   + fix(1, 8, b"\x04\x01\x01") + fix(11, 16, b"\x04\x01\x01"))
             + rec(0x8A, b"\x00"))
        self.assertEqual([tuple(x) for x in eb.parse_obj(b)["by_func"]["f"]["fixups"]], [(1, 4), (8, 2), (16, 6)])

    def test_names_at_one_offset_share_the_size(self):
        shared = 0
        for lib in ("CLIB3S.LIB", "EMU387.LIB"):
            for b in modules(DOS / lib):
                sizes = {f["name"]: (f["offset"], f["size"], f["seg_name"]) for f in ef.compute_func_sizes(ef.parse_obj(b))}
                by_func = eb.parse_obj(b)["by_func"]
                for name, (off, size, seg) in sizes.items():
                    self.assertEqual((by_func[name]["offset"], by_func[name]["size"]), (off, size), name)
                    later = [o for o, _, s in sizes.values() if s == seg and o > off]
                    if later:
                        self.assertEqual(off + size, min(later), name)
                    shared += sum((o, s) == (off, seg) for o, _, s in sizes.values()) > 1
        self.assertGreater(shared, 0)


    def test_patched_modules_give_the_same_functions(self):
        """omf_patch_segdef.py changes the record types of an Easy OMF-386 module, not what its
        location types mean: type 5 stays 4 bytes wide."""
        patched = 0
        for lib in ("CLIB3S.LIB", "EMU387.LIB", "GRAPH.LIB"):
            for b in modules(DOS / lib):
                new, counts = patch.patch_obj(b)
                if counts:
                    self.assertEqual(eb.parse_obj(new), eb.parse_obj(b))
                    patched += 1
        self.assertGreater(patched, 50)


class Patch(unittest.TestCase):
    def test_lidata_repeat_count_is_widened(self):
        """Easy OMF-386 keeps a 2-byte repeat count in 0xA2, 0xA3 has 4 bytes: the patched record
        expands to the same bytes and ends where it says."""
        b = module(DOS / "GRAPH.LIB", "font8x8")
        new, _ = patch.patch_obj(b)
        old = [d for t, d, _ in records(b) if t == 0xA2]
        got = [d for t, d, _ in records(new) if t == 0xA3]
        self.assertGreater(len(old), 0)
        self.assertEqual(len(old), len(got))
        for a, c in zip(old, got):
            ja = jc = omf._index(a, 0)[1] + 4
            x = y = b""
            while ja < len(a):
                p, ja = omf._iterated(a, ja, 2)
                x += p
            while jc < len(c):
                p, jc = omf._iterated(c, jc, 4)
                y += p
            self.assertEqual((ja, jc), (len(a), len(c)))
            self.assertEqual(x, y)
        for t, _, raw in records(new):
            self.assertEqual(sum(raw) & 0xFF, 0, hex(t))

    def test_other_records_keep_their_length(self):
        for b in modules(DOS / "CLIB3S.LIB")[:200]:
            new, _ = patch.patch_obj(b)
            if not any(t == 0xA2 for t, _, _ in records(b)):
                self.assertEqual(len(new), len(b))


if __name__ == "__main__":
    unittest.main()
