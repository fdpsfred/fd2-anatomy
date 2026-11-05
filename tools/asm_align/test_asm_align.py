"""Tests for the hand-assembly instruction gate: asm_align.py and its wiring into the builds.

    python tools/asm_align/test_asm_align.py

Needs DOSBox-X, Watcom and the live Ghidra with FD2.LE open. Every run builds from the current
src/, into an emptied workspace/asm_align/test/:
  prod      tools/fd2_build/build_fd2.py build() with the gate (the judge's files)
  prod_bad  the same with a function list missing the not_asm rows (the build must fail)
  replay    tools/fd2_play/build_replay.py build() with the gate (the judge's files)
  replay_asm  build_replay.py on the hand-assembly src copy, gated with the asm build's records
and with tools/src_ghidra_refine/proto_asmalign_build.py (whose outputs are under
workspace/src_ghidra_refine/asmalign/, rebuilt every run) the hand-assembly build (asm), the same
with the ANI RLE pair in one source file (asm --merge-rle) and the portable-C build (c).

The function list of those builds is the judge's list plus one asm row per function the
prototype build wraps; their exception records are testdata/flow_exceptions_asm.tsv and _merge.tsv.
Cases: the exception-file cases (no records, the judge's records, one offset off by 1, a stale
record, the merge build without its merge record, every C function a sequence difference) and
injected errors in patched copies of the asm build (tail merge, rel8 displacement, truncation,
wrong symbol, moved fixup, an extra tail instruction, reg,reg encoding swap and its broken
variant, prefix order, a changed byte inside the real merged tail, a recorded JMP to code that
differs), each with the exact failing functions and where.
"""
from __future__ import annotations

import re
import shutil
import struct
import subprocess
import sys
import threading
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "fd2_build"))
sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
sys.path.insert(0, str(REPO / "tools" / "src_ghidra_refine"))
sys.path.insert(0, str(REPO / "tools" / "wgd"))
import asm_align as A  # noqa: E402
import build_fd2  # noqa: E402
import build_replay  # noqa: E402
import parse_le_fixup as P  # noqa: E402
import snapshot  # noqa: E402

TEST = A.WS / "test"
PROTO = REPO / "tools" / "src_ghidra_refine" / "proto_asmalign_build.py"
PWS = REPO / "workspace" / "src_ghidra_refine" / "asmalign"
BUILD = {"asm": PWS / "build_asm" / "out", "merge": PWS / "build_asm_merge" / "out",
         "c": PWS / "build_c" / "out"}
REC_ASM = HERE / "testdata" / "flow_exceptions_asm.tsv"
REC_MERGE = HERE / "testdata" / "flow_exceptions_merge.tsv"
RD = "fd2_ani_decoder_chunk_row_decode_rle"
PL = "fd2_ani_decoder_chunk_palette_load_rle"
LIVE = {}


def proto_funcs() -> list:
    import proto_asmalign_build as pb
    return [fn for items in pb.build_edits().values() for fn, _, _ in items]


def write_functions(path: Path, extra_rows=(), drop=()) -> Path:
    """The judge's list minus `drop`, plus rows (function, kind, reason)."""
    lines = [l for l in A.FUNCTIONS.read_text(encoding="utf-8").splitlines()
             if not any(l.startswith(d + "\t") for d in drop)]
    lines += ["\t".join(r) for r in extra_rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def setUpModule():
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    LIVE["funcs"] = proto_funcs()
    LIVE["fnlist"] = write_functions(TEST / "functions_proto.tsv",
                                     [(f, "asm", "test: wrapped by proto_asmalign_build.py")
                                      for f in LIVE["funcs"]])
    bad = write_functions(TEST / "functions_no_not_asm.tsv",
                          drop=[f for f, (k, _) in A.read_functions(A.FUNCTIONS).items()
                                if k == "not_asm"])
    rc, logs = {}, {}

    def proto(name, *args):
        r = subprocess.run([sys.executable, str(PROTO), *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        rc[name], logs[name] = r.returncode, r.stdout[-3000:] + r.stderr[-3000:]

    def prod(name, gate):
        rc[name] = build_fd2.build(TEST / name, gate=gate)

    jobs = [threading.Thread(target=proto, args=("asm", "asm")),
            threading.Thread(target=proto, args=("merge", "asm", "--merge-rle")),
            threading.Thread(target=proto, args=("c", "c")),
            threading.Thread(target=prod, args=("prod", True)),
            threading.Thread(target=prod, args=("prod_bad", (bad, A.RECORDS)))]
    for j in jobs:
        j.start()
    for j in jobs:
        j.join()
    for name in ("asm", "merge", "c"):
        if rc[name] != 0:
            raise RuntimeError("proto build %s failed:\n%s" % (name, logs[name]))
    # replay builds: build_replay works on module globals, one at a time
    saved = (build_replay.SRC, build_replay.EXE_DIR, build_replay.OUT, build_replay.OBJ)
    try:
        for name, src, gate in (("replay", saved[0], True),
                                ("replay_asm", PWS / "src_asm", (LIVE["fnlist"], REC_ASM))):
            build_replay.SRC, build_replay.EXE_DIR = src, TEST / name
            build_replay.OUT = build_replay.EXE_DIR / "out"
            build_replay.OBJ = build_replay.OUT / "obj"
            build_replay.EXE_DIR.mkdir(parents=True, exist_ok=True)
            rc[name] = build_replay.build(gate=gate)
    finally:
        build_replay.SRC, build_replay.EXE_DIR, build_replay.OUT, build_replay.OBJ = saved
    LIVE["rc"] = rc


def gate(build_dir: Path, records=REC_ASM, functions=None, tag="x", **kw) -> A.Result:
    return A.run_gate(build_dir / "FD2.EXE", build_dir / "fd2.map",
                      functions or LIVE["fnlist"], records, tag="test/" + tag, quiet=True, **kw)


def failing(r: A.Result) -> set:
    return {f for f, d in r.funcs.items() if d["hard"] or d["unrec"]}


# ---------------------------------------------------------------- record files -------------
class RecordFiles(unittest.TestCase):
    HEAD = "func\tkind\tside\toffset\tlength\tdetail\treason\n"
    ROW = "f\tunreached\trebuild\t+42\t1\tc3\t%s\n"

    def rec(self, text: str):
        p = TEST / "rec.tsv"
        p.write_text(text, encoding="utf-8", newline="\n")
        return A.read_records(p)

    def fns(self, text: str):
        p = TEST / "fns.tsv"
        p.write_text(text, encoding="utf-8", newline="\n")
        return A.read_functions(p)

    def test_judge_files_read(self):
        self.assertEqual(A.read_records(A.RECORDS), {})
        fl = A.read_functions(A.FUNCTIONS)
        self.assertTrue(fl and all(k in A.FN_KINDS for k, _ in fl.values()))
        self.assertEqual(len(A.read_records(REC_ASM)), 2)
        self.assertEqual(len(A.read_records(REC_MERGE)), 2)

    def test_record_rejections(self):
        cases = {"empty reason": self.HEAD + self.ROW % " ",
                 "header must be": "func\tkind\n" + self.ROW % "r",
                 "not in": self.HEAD + "f\tmerged\trebuild\t+42\t1\tc3\tr\n",
                 "signed lower-case hex": self.HEAD + "f\tunreached\trebuild\t42\t1\tc3\tr\n",
                 "length": self.HEAD + "f\tunreached\trebuild\t+42\t0\tc3\tr\n",
                 "duplicate record": self.HEAD + self.ROW % "a" + self.ROW % "b",
                 "columns": self.HEAD + "f\tunreached\trebuild\n",
                 "empty detail": self.HEAD + "f\tunreached\trebuild\t+42\t1\t \tr\n",
                 "no header line": "# only a comment\n"}
        for why, text in cases.items():
            with self.subTest(why), self.assertRaisesRegex(A.GateError, why):
                self.rec(text)
        self.assertEqual(len(self.rec("# c\n\n" + self.HEAD + self.ROW % "r")), 1)

    def test_function_list_rejections(self):
        h = "func\tkind\treason\n"
        for why, text in {"empty reason": h + "f\tasm\t\n", "not in": h + "f\tc\tr\n",
                          "listed twice": h + "f\tasm\tr\nf\tnot_asm\tr\n",
                          "header must be": "func\tkind\n"}.items():
            with self.subTest(why), self.assertRaisesRegex(A.GateError, why):
                self.fns(text)


# ---------------------------------------------------------------- byte rule ---------------
class ByteRule(unittest.TestCase):
    def test_direction_swap(self):
        yes = [("89c3", "8bd8"), ("01c3", "03d8"), ("31c0", "33c0"), ("6689c3", "668bd8"),
               ("88c3", "8ad8"), ("39d1", "3bca")]
        no = [("89c3", "8bc3"),            # direction flipped, operands not swapped
              ("8903", "8b03"),            # memory operand (mod 0)
              ("6689c3", "8bd8"),          # different prefixes
              ("89c3", "89c3ff"),          # different length
              ("05c3", "07d8"),            # not the direction family (opcode & 7 > 3)
              ("8bc3", "8bd8")]            # same direction bit
        for a, b in yes:
            self.assertTrue(A.direction_swap(bytes.fromhex(a), bytes.fromhex(b)), (a, b))
        for a, b in no:
            self.assertFalse(A.direction_swap(bytes.fromhex(a), bytes.fromhex(b)), (a, b))


# ---------------------------------------------------------------- image and map -----------
class ImageAndMap(unittest.TestCase):
    def test_image_against_wgd_object_reader(self):
        """Image's page walk against tools/wgd/snapshot.le_objects (its own header reader): equal
        bytes everywhere outside the applied fixup fields."""
        for exe in (A.ORIG_LE, TEST / "prod" / "out" / "FD2.EXE"):
            img = A.Image(exe)
            covered = {s + k for s in img.fix for k in range(4)}
            for o in snapshot.le_objects(Path(exe)):
                diff = [o.base + i for i, v in enumerate(o.initial)
                        if img.img[o.base + i] != v and o.base + i not in covered]
                self.assertEqual(diff, [], "%s object %d" % (exe, o.number))
                self.assertTrue(all(b == 0 for b in img.img[o.base + len(o.initial):
                                                            o.base + o.size]))

    def test_map_absolute_symbols_skipped(self):
        mp = TEST / "prod" / "out" / "fd2.map"
        absolute = [l.split()[1] for l in mp.read_text(encoding="latin-1").splitlines()
                    if re.match(r"^0000:[0-9a-fA-F]{8}", l)]
        self.assertTrue(absolute)
        R = A.rebuild_side(TEST / "prod" / "out" / "FD2.EXE", mp)
        self.assertFalse(set(absolute) & R.syms.all_names())


# ---------------------------------------------------------------- roll call ---------------
class RollCall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = A.rebuild_side(TEST / "prod" / "out" / "FD2.EXE", TEST / "prod" / "out" / "fd2.map")

    def problems(self, **kw) -> dict:
        return {f: w.split(":")[0] for f, w in
                A.rollcall(self.R, A.read_functions(write_functions(TEST / "rc.tsv", **kw)))}

    def test_judge_list_clean(self):
        self.assertEqual(self.problems(), {})

    def test_merged_prologues_are_probes(self):
        """A C function whose prologue the compiler merged (PUSH imm; JMP <other>+5) is probed:
        the JMP lands on the CALL __CHK."""
        chk = self.R.fns[A.CHK]
        merged = []
        for fn, a in self.R.fns.items():
            x = A.decode(self.R, a)
            y = A.decode(self.R, a + x.len)
            if A.is_game_function(fn) and x.bytes[0] in (0x6A, 0x68) and A.is_ujmp(y):
                merged.append(fn)
                z = A.decode(self.R, y.target)
                self.assertEqual((z.ins.mnemonic, z.target), ("call", chk), fn)
                self.assertTrue(A.stack_probed(self.R, a, chk), fn)
        self.assertTrue(merged)

    def test_unlisted_missing_compiled_stale(self):
        nots = [f for f, (k, _) in A.read_functions(A.FUNCTIONS).items() if k == "not_asm"]
        self.assertEqual(self.problems(drop=nots), {f: "UNLISTED" for f in nots})
        self.assertEqual(self.problems(extra_rows=[("main", "asm", "t")]), {"main": "COMPILED-C"})
        self.assertEqual(self.problems(extra_rows=[("main", "not_asm", "t")]), {"main": "STALE"})
        self.assertEqual(self.problems(extra_rows=[("fd2_no_such", "asm", "t")]),
                         {"fd2_no_such": "MISSING"})

    def test_no_walk_needs_no_ghidra(self):
        r = gate(TEST / "prod" / "out", A.RECORDS, A.FUNCTIONS, "noghidra",
                 ghidra="http://127.0.0.1:9")
        self.assertTrue(r.passed)
        self.assertEqual(r.funcs, {})
        with self.assertRaisesRegex(A.GateError, "Ghidra"):
            gate(BUILD["asm"], tag="noghidra2", ghidra="http://127.0.0.1:9")


# ---------------------------------------------------------------- exception-file cases -----
def shift(k: tuple, by: int) -> tuple:
    return k[:3] + (A.soff(int(k[3], 16) + by),) + k[4:]


class ExceptionFileCases(unittest.TestCase):
    def write(self, name: str, rows) -> Path:
        p = TEST / ("records_%s.tsv" % name)
        p.write_text("\t".join(A.REC_HEAD) + "\n" + "".join("\t".join(list(k) + [w]) + "\n"
                                                             for k, w in rows),
                     encoding="utf-8", newline="\n")
        return p

    def check(self, name, build, records, efail, eunrec, estale):
        r = gate(BUILD[build], records, tag=name)
        unrec = {k for d in r.funcs.values() for k in d["unrec"]}
        self.assertEqual(r.rollcall, [], name)
        self.assertEqual(failing(r), efail, name)
        self.assertEqual(unrec, eunrec, name)
        self.assertEqual(set(r.stale), estale, name)
        self.assertEqual(sum(len(d["hard"]) for d in r.funcs.values()), 0, name)
        self.assertEqual(r.passed, not efail and not estale, name)
        self.assertEqual(set(r.funcs), set(LIVE["funcs"]), name)

    def test_asm_build(self):
        ra = A.read_records(REC_ASM)
        ka = sorted(ra)
        empty = self.write("empty", [])
        self.check("asm_norec", "asm", empty, {k[0] for k in ka}, set(ka), set())
        self.check("asm_rec", "asm", REC_ASM, set(), set(), set())
        for i, k in enumerate(ka):
            p = self.write("asm_off%d" % i, [(shift(kk, 1) if kk == k else kk, ra[kk])
                                             for kk in ka])
            self.check("asm_off+1_%d" % i, "asm", p, {k[0]}, {k}, {shift(k, 1)})
        bogus = ("fd2_tile_blit_24x24_passthrough", "unreached", "rebuild", "+3c", "1", "c3")
        p = self.write("asm_stale", [(kk, ra[kk]) for kk in ka] + [(bogus, "no such byte")])
        self.check("asm_stale", "asm", p, set(), set(), {bogus})

    def test_merge_build(self):
        ra, rm = A.read_records(REC_ASM), A.read_records(REC_MERGE)
        km = sorted(rm)
        mk = [k for k in km if k[1] == "tailmerge"]
        self.assertEqual(len(mk), 1)
        self.check("merge_norec", "merge", self.write("empty", []), {k[0] for k in km}, set(km),
                   set())
        self.check("merge_rec", "merge", REC_MERGE, set(), set(), set())
        self.check("merge_asmrec", "merge", REC_ASM, {k[0] for k in mk}, set(mk),
                   set(ra) - set(rm))
        p = self.write("merge_off", [(shift(kk, 1) if kk == mk[0] else kk, rm[kk]) for kk in km])
        self.check("merge_off+1", "merge", p, {mk[0][0]}, {mk[0]}, {shift(mk[0], 1)})

    def test_c_build(self):
        """The portable-C build: every listed function compiles with a stack probe (roll call)
        and differs in its sequence."""
        r = gate(BUILD["c"], REC_ASM, tag="c_build")
        self.assertFalse(r.passed)
        self.assertEqual({f: w.split(":")[0] for f, w in r.rollcall},
                         {f: "COMPILED-C" for f in LIVE["funcs"]})
        self.assertEqual({f for f, d in r.funcs.items() if d["hard"]}, set(LIVE["funcs"]))


# ---------------------------------------------------------------- injected errors ---------
def file_offset(blob: bytes, va: int) -> int:
    """File offset of image address va (inverse of the LE page map)."""
    hdr = P.parse_le_header(blob)
    pm = hdr["new_hdr_off"] + hdr["object_pagemap_off"]
    ps = hdr["page_size"]
    for o in P.parse_object_table(blob, hdr):
        if o["base_addr"] <= va < o["base_addr"] + o["virt_size"]:
            k = (va - o["base_addr"]) // ps
            if k >= o["pg_count"]:
                raise ValueError("va %x in zero-fill tail" % va)
            e = blob[pm + (o["pg_first"] - 1 + k) * 4:pm + (o["pg_first"] - 1 + k) * 4 + 4]
            pno = (e[0] << 16) | (e[1] << 8) | e[2]
            return hdr["data_pages_off"] + (pno - 1) * ps + (va - o["base_addr"] - k * ps)
    raise ValueError("va %x outside objects" % va)


def fixup_record_fields(blob: bytes) -> dict:
    """Own walk of the fixup record table: source -> [(file offset of the target offset field,
    its size, target object, file offset of the source offset)]."""
    hdr = P.parse_le_header(blob)
    objs = P.parse_object_table(blob, hdr)
    le = hdr["new_hdr_off"]
    fpt, frt = le + hdr["fixup_page_table_off"], le + hdr["fixup_record_table_off"]
    out = {}
    for pg in range(1, hdr["num_pages"] + 1):
        s, e = struct.unpack_from("<II", blob, fpt + (pg - 1) * 4)
        o = P.find_owning_object(objs, pg) if s != e else None
        p = frt + s
        while p < frt + e:
            st, fl = blob[p], blob[p + 1]
            q = p + 2
            srcpos = q
            srcoff = struct.unpack_from("<h", blob, q)[0]
            q += 2
            if fl & 0x40:
                obj = struct.unpack_from("<H", blob, q)[0]
                q += 2
            else:
                obj = blob[q]
                q += 1
            z = 4 if fl & 0x10 else 2
            src = o["base_addr"] + (pg - o["pg_first"]) * hdr["page_size"] + srcoff
            out.setdefault(src, []).append((q, z, obj, srcpos))
            q += z
            if fl & 0x04:
                q += 4 if fl & 0x20 else 2
            assert (st & 0x0F) == 7 and (fl & 3) == 0
            p = q
    return out


class Insns:
    """Linear decode of rebuild functions of one build (instruction .off = from the entry)."""

    def __init__(self, out: Path):
        self.R = A.rebuild_side(out / "FD2.EXE", out / "fd2.map")

    def __call__(self, fn: str) -> list:
        lo, hi = self.R.win[fn]
        xs, a = [], lo
        while a < hi:
            x = A.decode(self.R, a)
            x.off = a - lo
            xs.append(x)
            a += x.len
        return xs


class InjectedErrors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blob = (BUILD["asm"] / "FD2.EXE").read_bytes()
        cls.ins = Insns(BUILD["asm"])
        R = cls.ins.R
        recs = fixup_record_fields(cls.blob)
        own = {s: R.img.objs[r[0][2] - 1]["base_addr"]
               + int.from_bytes(cls.blob[r[0][0]:r[0][0] + r[0][1]], "little")
               for s, r in recs.items()}
        assert own == R.img.fix, "own fixup walk disagrees with parse_le_fixup"
        cls.recs = recs

    def run_case(self, name, patches=(), fixpatch=None, mapshift=None, records=REC_ASM,
                 base=None, records_text=None):
        base = base or BUILD["asm"]
        blob0 = (base / "FD2.EXE").read_bytes()
        cd = TEST / "inject" / name
        cd.mkdir(parents=True, exist_ok=True)
        blob = bytearray(blob0)
        for va, by in patches:
            for i, v in enumerate(by):                 # byte-wise: a patch may cross pages
                blob[file_offset(blob0, va + i)] = v
        if fixpatch:
            pos, by = fixpatch
            blob[pos:pos + len(by)] = by
        (cd / "FD2.EXE").write_bytes(blob)
        mt = (base / "fd2.map").read_text(encoding="latin-1")
        if mapshift:
            old, new = mapshift
            o1 = self.ins.R.img.objs[0]["base_addr"]
            pat = re.compile(r"^0001:%08x" % (old - o1), re.M | re.I)
            self.assertEqual(len(pat.findall(mt)), 1)
            mt = pat.sub("0001:%08x" % (new - o1), mt)
        (cd / "fd2.map").write_text(mt, encoding="latin-1", newline="")
        if records_text is not None:
            records = cd / "records.tsv"
            records.write_text(records_text, encoding="utf-8", newline="\n")
        return gate(cd, records, tag="inject/" + name)

    def expect(self, r: A.Result, fx: dict, rollcall=()):
        """Failing functions exactly fx's keys, each with every check of fx[fn]; stale records
        only of those functions; roll-call problems exactly `rollcall`."""
        self.assertEqual(failing(r), set(fx))
        self.assertEqual(sorted(f for f, _ in r.rollcall), sorted(rollcall))
        self.assertTrue(all(k[0] in fx for k in r.stale), r.stale)
        self.assertEqual(r.passed, not fx and not rollcall)
        for f, checks in fx.items():
            d = r.funcs[f]
            for ck in checks:
                if ck[0] == "hard":
                    hit = [h for h in d["hard"] if ck[1] in (h[1], h[2])]
                elif ck[0] == "unrec":
                    hit = [k for k in d["unrec"] if k[3] == ck[1]]
                else:
                    hit = [k for k in d["rec"] if k[1] == ck[1] and k[3] == ck[2]]
                self.assertTrue(hit, (f, ck, d["hard"][:2], d["unrec"]))

    def first(self, fn, pred):
        return next(x for x in self.ins(fn) if pred(x))

    def test_control(self):
        self.expect(self.run_case("control"), {})

    def test_tailmerge(self):
        xr, xp = self.ins(RD), self.ins(PL)
        k = next(x for x in xr if x.bytes == b"\xac")          # first LODSB
        kp = next(x for x in xp if x.bytes == b"\xac")
        rel = kp.addr - (k.addr + 5)
        r = self.run_case("tailmerge", [(k.addr, b"\xe9" + struct.pack("<i", rel))])
        self.expect(r, {RD: [("unrec", "+%x" % k.off)]})

    def test_rel8(self):
        tp = "fd2_tile_blit_24x24_passthrough"
        x = self.first(tp, lambda x: x.rel is not None and x.len == 2 and 0x70 <= x.bytes[0] <= 0x7F)
        r = self.run_case("rel8", [(x.addr + 1, bytes([(x.bytes[1] + 1) & 0xFF]))])
        self.expect(r, {tp: [("hard", "+%x" % x.off)]})

    def test_truncate(self):
        """A silently dropped aux burst: 6 instructions disappear, the rest moves up, the freed
        end of the window becomes INT3 so the next symbol stays."""
        tp = "fd2_tile_blit_24x24_passthrough"
        xs = self.ins(tp)
        t, n = xs[20], sum(y.len for y in xs[20:26])
        lo, hi = self.ins.R.win[tp]
        body = bytes(self.ins.R.img.img[lo:hi])
        moved = body[:t.off] + body[t.off + n:] + b"\xcc" * n
        self.expect(self.run_case("truncate", [(lo, moved)]), {tp: [("hard", "+%x" % t.off)]})

    def test_wrong_symbol_and_moved_fixup(self):
        rf = "fd2_ani_decoder_chunk_row_fill_byte"
        R = self.ins.R
        fx = [y for y in self.ins(rf) if y.fix]
        x = fx[0]
        k4 = next(iter(x.fix.values()))[1]
        tgt = R.img.fix[x.addr + k4]
        nxt = next(a for a in R.syms.sorted if a > tgt and R.img.obj_of(a) is R.img.obj_of(tgt))
        self.assertEqual(len(self.recs[x.addr + k4]), 1)
        pos, z, obj, _ = self.recs[x.addr + k4][0]
        newoff = nxt - R.img.objs[obj - 1]["base_addr"]
        r = self.run_case("wrongsym", fixpatch=(pos, newoff.to_bytes(z, "little")))
        self.expect(r, {rf: [("hard", "+%x" % x.off)]})
        self.assertIn("fixup fields", r.funcs[rf]["hard"][0][3])
        # the second fixup record moved one byte later: the fixup lands inside the field
        x2 = fx[1]
        k2 = next(iter(x2.fix.values()))[1]
        srcpos = self.recs[x2.addr + k2][0][3]
        so = struct.unpack_from("<h", self.blob, srcpos)[0]
        r = self.run_case("fixup_moved", fixpatch=(srcpos, struct.pack("<h", so + 1)))
        self.expect(r, {rf: [("hard", "+%x" % x2.off)]})
        self.assertIn("FIXUP-MISALIGNED", r.funcs[rf]["hard"][0][3])

    def test_extra_tail(self):
        """The map moves the next symbol by the length of its first instruction, so the window of
        fd2_save_compute_checksum takes it in. The moved function's entry now starts after its
        PUSH imm, so the roll call sees a game function without a stack probe."""
        sc = "fd2_save_compute_checksum"
        R = self.ins.R
        lo, hi = R.win[sc]
        nx = A.decode(R, hi)
        nxt = next(f for f, a in R.fns.items() if a == hi)
        r = self.run_case("extra_tail", mapshift=(hi, hi + nx.len))
        self.expect(r, {sc: [("unrec", "+%x" % (hi - lo))]},
                    rollcall=[nxt] if A.is_game_function(nxt) else [])

    def test_regreg_swap(self):
        """Every reg,reg instruction of the direction family re-encoded the other way: still the
        same; flipping only the direction bit (operands not swapped) is a different operation."""
        pts, wrong = [], None
        for f in LIVE["funcs"]:
            for x in self.ins(f):
                b = x.bytes
                i = A.strip_prefix(b)
                if len(b) == i + 2 and b[i] in A.DIR_FAMILY and (b[i] & 7) <= 3 and b[i + 1] >> 6 == 3:
                    m = b[i + 1]
                    pts.append((x.addr, b[:i] + bytes([b[i] ^ 2, 0xC0 | ((m & 7) << 3) | ((m >> 3) & 7)])))
                    if wrong is None and f == "fd2_tile_blit_24x24_remap" and (m & 7) != ((m >> 3) & 7):
                        wrong = (f, x, b[:i] + bytes([b[i] ^ 2, m]))
        self.assertGreater(len(pts), 100)
        self.expect(self.run_case("regreg_swap", pts), {})
        f, x, by = wrong
        self.expect(self.run_case("regreg_wrong", [(x.addr, by)]), {f: [("hard", "+%x" % x.off)]})

    def test_prefix_order(self):
        """F3 66 -> 66 F3 on a REP word-string instruction: capstone prints the same text, the
        bytes differ."""
        f, x = next((f, x) for f in LIVE["funcs"] for x in self.ins(f)
                    if x.bytes[:2] in (b"\xf3\x66", b"\x66\xf3"))
        self.assertEqual(A.render(A.MD.disasm(bytes([x.bytes[1], x.bytes[0]]) + x.bytes[2:], 0)
                                  .__next__(), x), x.text)
        r = self.run_case("prefix_order", [(x.addr, bytes([x.bytes[1], x.bytes[0]]) + x.bytes[2:])])
        self.expect(r, {f: [("hard", "+%x" % x.off)]})

    def test_tail_byte_in_real_merge(self):
        """The --merge-rle build: one byte of the shared tail changed (the imm of palette_load_rle's
        AND AH,C0). Both functions run it and fail; the merge record still matches."""
        mi = Insns(BUILD["merge"])
        xa = next(x for x in mi(PL) if x.bytes == b"\x80\xe4\xc0")
        lo, hi = mi.R.win[RD]
        mj = [x for x in mi(RD) if A.is_ujmp(x) and not lo <= x.target < hi]
        self.assertEqual(len(mj), 1)
        r = self.run_case("tail_byte", [(xa.addr + 2, b"\xc1")], records=REC_MERGE,
                          base=BUILD["merge"])
        self.expect(r, {PL: [("hard", "+%x" % xa.off)],
                        RD: [("rec", "tailmerge", "+%x" % mj[0].off),
                             ("hard", A.soff(xa.addr - lo))]})

    def test_recorded_jmp_to_other_code(self):
        """row_decode_rle's loop head R0 (CMP BX,DX + JZ = 5 bytes, the target of its last JMP)
        replaced by a JMP to palette_load_rle's entry, whose code is not R0's; recorded as a tail
        merge, so only the sequence can fail it."""
        R = self.ins.R
        r0 = [x for x in self.ins(RD) if A.is_ujmp(x)][-1].target
        rel = R.fns[PL] - (r0 + 5)
        text = REC_ASM.read_text(encoding="utf-8").rstrip("\n") + "\n" + "\t".join(
            [RD, "tailmerge", "rebuild", A.soff(r0 - R.fns[RD]), "5", R.syms.name(R.fns[PL]),
             "injected test case: JMP in place of R0"]) + "\n"
        r = self.run_case("jmp_other", [(r0, b"\xe9" + struct.pack("<i", rel))], records_text=text)
        self.expect(r, {RD: [("rec", "tailmerge", A.soff(r0 - R.fns[RD])),
                             ("hard", A.soff(R.fns[PL] - R.fns[RD]))]})


# ---------------------------------------------------------------- build wiring -------------
def report(tag: str) -> str:
    return (A.WS / tag / "gate.txt").read_text(encoding="utf-8")


class BuildWiring(unittest.TestCase):
    def test_production_build_gated(self):
        self.assertEqual(LIVE["rc"]["prod"], 0)
        self.assertTrue(report("asm_align_test_prod").rstrip().splitlines()[-2].endswith("PASS"))

    def test_gate_failure_fails_the_build(self):
        self.assertEqual(LIVE["rc"]["prod_bad"], 1)
        txt = report("asm_align_test_prod_bad")
        nots = [f for f, (k, _) in A.read_functions(A.FUNCTIONS).items() if k == "not_asm"]
        self.assertEqual(sorted(re.findall(r"^ROLLCALL (\S+)\s+UNLISTED", txt, re.M)), sorted(nots))
        self.assertTrue(txt.rstrip().splitlines()[-2].endswith("FAIL"))

    def test_replay_build_gated(self):
        self.assertEqual(LIVE["rc"]["replay"], 0)
        self.assertTrue(report("asm_align_test_replay").rstrip().splitlines()[-2].endswith("PASS"))

    def test_replay_build_of_asm_versions(self):
        """build_replay.py (-DFD2_REPLAY, harness linked) on the hand-assembly copy: every asm
        version walks equal to the original with the asm build's two records."""
        self.assertEqual(LIVE["rc"]["replay_asm"], 0)
        txt = report("asm_align_test_replay_asm")
        self.assertEqual(len(re.findall(r"^\S+\s+PASS pairs=", txt, re.M)), len(LIVE["funcs"]))

    def test_variants_without_gate(self):
        """The prototype builds ran with gate=False: their asm versions are not in the judge's
        list, so a gated build of them would have failed the roll call."""
        r = gate(BUILD["asm"], A.RECORDS, A.FUNCTIONS, tag="variant")
        self.assertEqual({f for f, _ in r.rollcall}, set(LIVE["funcs"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
