"""Tests for the whole-game differential tools (keyinj.py, keyinj.S, snapshot.py, dosrun.py, wgd.py)
and for tools/fd2_diff/run_original.py, which now runs on the same injector.

    python tools/wgd/test_wgd.py

Needs DOSBox-X, Watcom (through tools/fd2_build/build_fd2.py) and LLVM clang / ld.lld. Every run
builds the rebuild with its map and runs a short case afresh into emptied directories under
workspace/wgd/test/; nothing is assumed to exist there.

The live case loads the CH01 battle-start save (tests/saves/battle/ch01.sav) in the original
FD2.EXE and in the rebuild, then rests through two Esc presses (three checkpoints). What the
tools decode is checked against data they do not use: the save file itself decrypted by
tools/fd2_play/gen_scenario.py at the offsets of resource_info/save_format.md, FDFIELD.DAT read
here by its own archive parse, the committed Ghidra snapshot (ghidra_snapshot/data.txt),
extract_state.py's CONST-anchor reading of the original, an independent LE parser
(tools/fd2_play/expect.py), and the injector's own buffer log against the schedule's delays.
Comparison and snapshot retention are then exercised on copies of the real outputs with
injected differences.
"""
from __future__ import annotations

import concurrent.futures
import contextlib
import copy
import io
import json
import shutil
import struct
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
sys.path.insert(0, str(REPO / "tools" / "fd2_diff"))
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import snapshot as S  # noqa: E402
import srcsize  # noqa: E402
import wgd  # noqa: E402
import extract_state  # noqa: E402
import run_original  # noqa: E402
from expect import LEImage  # noqa: E402
from gen_scenario import crypt  # noqa: E402

TEST = REPO / "workspace" / "wgd" / "test"
SAV = REPO / "tests" / "saves" / "battle" / "ch01.sav"
BUILD_OUT = REPO / "workspace" / "fd2_build" / "exe" / "out"
SCHED = "gap=9 rest=100\n+60 esc*6 up enter   # load\n+300 esc +300 esc\n"
CASE = "live"
# resource_info/save_format.md: battle-save offsets of the blocks the load copies verbatim
SAVE_TILEEVT, SAVE_ROSTER, SAVE_RUNCHAR, SAVE_CONSUMED, SAVE_COUNT = 0x0, 0x8A3, 0x12A3, 0x30A3, 0x30C4

LIVE = {}


def setUpModule():
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    wgd.WORK = TEST
    run_original.RUN_BASE = TEST / "run_original"
    r = subprocess.run([sys.executable, str(REPO / "tools" / "fd2_build" / "build_fd2.py"), "--map"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]
    sched = TEST / "live.sched"
    sched.write_text(SCHED, encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            jobs = [pool.submit(wgd.run_side, CASE, "orig", SAV, sched, dosrun.ORIGINAL_EXE, None,
                                wgd.DEFAULT_CYCLES, True),
                    pool.submit(wgd.run_side, CASE, "rebuild", SAV, sched, BUILD_OUT / "FD2.EXE",
                                BUILD_OUT / "fd2.map", wgd.DEFAULT_CYCLES, True),
                    pool.submit(run_original.run, SAV, "ro", SCHED)]
            LIVE["orig"], LIVE["rebuild"], LIVE["run_original"] = [j.result() for j in jobs]
    # pristine copies for the comparison tests, before any compare prunes snapshots
    for side in ("orig", "rebuild"):
        shutil.copytree(TEST / CASE / side, TEST / "pristine" / side)


def side_dir(side):
    return TEST / CASE / side


def checkpoints(side, base=None):
    d = (base or TEST / CASE) / side
    return json.loads((d / "checkpoints.json").read_text(encoding="utf-8"))


def state(side, k):
    return wgd.from_json(checkpoints(side)["checkpoints"][str(k)]["state"])


def fdfield_entry(index):
    d = (shared_cache.game_dir() / "FDFIELD.DAT").read_bytes()
    first = struct.unpack_from("<I", d, 6)[0]
    offs = struct.unpack_from("<%dI" % ((first - 6) // 4), d, 6)
    return d[offs[index]:offs[index + 1]]


def decode_png(path):
    """(width, height, pixels) of an 8-bit grayscale, filter-0 PNG; every chunk CRC checked."""
    import binascii
    import zlib
    d = Path(path).read_bytes()
    assert d[:8] == b"\x89PNG\r\n\x1a\n"
    i, chunks = 8, {}
    while i < len(d):
        n = struct.unpack_from(">I", d, i)[0]
        kind, body = d[i + 4:i + 8], d[i + 8:i + 8 + n]
        assert struct.unpack_from(">I", d, i + 8 + n)[0] == binascii.crc32(kind + body), kind
        chunks.setdefault(kind, b"")
        chunks[kind] += body
        i += 12 + n
    w, h, depth, colour = struct.unpack(">IIBB", chunks[b"IHDR"][:10])
    assert (depth, colour) == (8, 0) and b"IEND" in chunks
    raw = zlib.decompress(chunks[b"IDAT"])
    assert all(raw[y * (w + 1)] == 0 for y in range(h))
    return w, h, b"".join(raw[y * (w + 1) + 1:(y + 1) * (w + 1)] for y in range(h))


class Schedule(unittest.TestCase):
    def test_grammar(self):
        s = keyinj.parse("gap=9 rest=100  # comment esc\n+60 esc*3 up\n+500 sc_3b g*2 # x\n")
        self.assertEqual(s.keys, ((60, 0x011B), (9, 0x011B), (9, 0x011B), (9, 0x48E0),
                                  (500, 0x3B00), (9, 0x2267), (9, 0x2267)))
        self.assertEqual((s.gap, s.rest), (9, 100))
        self.assertEqual(s.checkpoints(), [4, 7])
        self.assertEqual(s.payload(), struct.pack("<H", 7) + b"".join(
            struct.pack("<HH", d, w) for d, w in s.keys))

    def test_errors(self):
        for text in ["rest=100 enter", "gap=9 enter", "gap=9 rest=1", "gap=9 rest=1 enter gap=3",
                     "gap=9 rest=1 bogus", "gap=9 rest=1 +5 +6 enter", "gap=9 rest=1 enter +5",
                     "gap=9 rest=1 enter*0", "gap=70000 rest=1 enter", "gap=9 rest=1 sc_1ff",
                     "gap=9 rest=1 +x enter", "gap=9 rest=1 enter*z"]:
            with self.subTest(text=text), self.assertRaises(keyinj.ScheduleError):
                keyinj.parse(text)

    def test_acceptance_schedule(self):
        # CH01 end turn only: 8 load keys, then five turns of 23 Up, 23 Left (24 x 24 map),
        # 4 end-turn keys and 60 G, then one closing G
        s = keyinj.parse((REPO / "tests" / "wgd" / "end_turn" / "ch01.sched").read_text(encoding="utf-8"))
        self.assertEqual(len(s.keys), 8 + 5 * 110 + 1)
        self.assertEqual(s.checkpoints(), [8, 118, 228, 338, 448, 558, 559])

    def test_com_image(self):
        import capstone
        sched = keyinj.parse(SCHED)
        dst = TEST / "unit" / "KEYINJ.COM"
        dst.parent.mkdir(parents=True, exist_ok=True)
        log_off = keyinj.build_com(sched, dst)
        image = dst.read_bytes()
        code = image[:-len(sched.payload())]
        self.assertEqual(image[len(code):], sched.payload())
        self.assertEqual(log_off, 0x100 + len(image))
        md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_16)
        jmp = next(md.disasm(code, 0x100))
        self.assertEqual(jmp.mnemonic, "jmp")
        install = int(jmp.op_str, 16)
        first = next(md.disasm(code[install - 0x100:], install))
        # install begins `mov si, offset sched`: the payload sits exactly at `sched`
        self.assertEqual((first.mnemonic, first.op_str), ("mov", "si, 0x%x" % (0x100 + len(code))))
        self.assertIn(".set    LOGMAX, %d" % keyinj.LOGMAX, keyinj.SOURCE.read_text())
        self.assertIn(struct.pack("<H", keyinj.LOGMAX), code)
        with self.assertRaises(keyinj.ScheduleError):
            keyinj.build_com(keyinj.parse("gap=1 rest=1 g*11000"), dst)


SETTLE_DATA = HERE / "testdata" / "settle"


# The settle test data were recorded before the battle-view scalars (snapshot.VIEW) were decoded;
# their states are keyed by the fields they carry, the rest of the state in wgd.state_key's order.
RECORDED = [f for f in S.SCALARS + S.DERIVED + S.BLOCKS if f not in S.VIEW]


def recorded_key(ent: dict) -> tuple:
    assert not set(S.VIEW) & set(ent), "settle data now carry the view scalars: use state_key"
    return tuple(ent[f] for f in RECORDED)


def settle_case(name):
    """(data, schedule, members) of a snapshot sequence kept from a real run
    (settle_check.py extract): members as wgd.judge takes them."""
    data = json.loads((SETTLE_DATA / (name + ".json")).read_text(encoding="utf-8"))
    sched = keyinj.parse((REPO / data["schedule"]).read_text(encoding="utf-8"))
    assert wgd.digest(sched.payload()) == data["schedule_digest"], name
    return data, sched, [(e, recorded_key(e)) for e in data["snapshots"]]


class Settle(unittest.TestCase):
    def test_trailing_run(self):
        self.assertEqual(wgd.settle([]), (None, 0))
        self.assertEqual(wgd.settle([1, 2, 2]), (2, 2))
        self.assertEqual(wgd.settle([2, 1, 2]), (2, 1))
        self.assertEqual(wgd.settle([3, 3, 3]), (3, 3))

    def test_rest_window(self):
        # the live schedule: 8 load keys (+60 first), rests of 300 before keys 8 and 9
        sched = keyinj.parse(SCHED)
        self.assertEqual(wgd.rest_window(0, sched, 0, 500), (0, 60, 30))
        self.assertEqual(wgd.rest_window(8, sched, 1000, 500), (1000, 1299, 1149))
        self.assertEqual(wgd.rest_window(10, sched, 2000, 500), (2000, None, 2250))
        one = keyinj.parse("gap=0 rest=0 esc esc")      # a delay of 0 behaves like 1
        self.assertEqual(wgd.rest_window(0, one, 0, 500)[1], 1)
        self.assertEqual(wgd.rest_window(1, one, 7, 500)[1], 7)

    def old_rule(self, members):
        return wgd.settle([st for _, st in members])[1] >= 2

    def test_snapshot_on_the_typing_tick(self):
        """A real checkpoint whose last snapshot was taken on the tick its key went into the
        buffer, the game having already changed state: the old rule left it unsettled; left
        out, the snapshots before it settle."""
        data, sched, members = settle_case("late")
        j = wgd.judge(members, data["k"], sched, data["tail"])
        typed = j["window"][1]
        self.assertGreaterEqual(members[-1][0]["tick"], typed)
        self.assertNotEqual(members[-1][1], members[-2][1])
        self.assertFalse(self.old_rule(members))
        self.assertEqual(j["status"], "settled")
        self.assertEqual(j["late"], sum(e["tick"] >= typed for e, _ in members))
        self.assertGreater(j["late"], 0)
        self.assertEqual(j["state"], members[-1 - j["late"]][1])

    def test_sparse_window(self):
        """Two alike snapshots of a battle still loading, early in the window, and none after
        (a real sequence thinned to such a sampling gap): the old rule called it settled, in a
        state other than the one the checkpoint settles in at 4 runs at once (`reference`); the
        new rule does not judge it."""
        data, sched, members = settle_case("sparse")
        j = wgd.judge(members, data["k"], sched, data["tail"])
        self.assertTrue(self.old_rule(members))
        reference = recorded_key(data["reference"])
        self.assertNotEqual(members[-1][1], reference)
        self.assertEqual((members[-1][0][S.TURN], members[-1][0][S.COUNT]), (0, 0))
        self.assertGreaterEqual(j["settled_snaps"], 2)
        self.assertLess(members[-1][0]["tick"], j["half"])
        self.assertEqual(j["status"], "unsettled")

    def test_close_snapshots_of_a_changing_state(self):
        """A state that changes every few dozen ticks, sampled densely: the window's last two
        snapshots happen to agree. Both lie in the second half, so the run does not span the
        window's middle and the checkpoint is not judged (at 4 runs at once it is not judged
        either: no two snapshots agree)."""
        data, sched, members = settle_case("close")
        j = wgd.judge(members, data["k"], sched, data["tail"])
        self.assertTrue(self.old_rule(members))
        n = j["settled_snaps"]
        self.assertGreaterEqual(n, 2)
        self.assertGreaterEqual(j["kept"][-n][0]["tick"], j["half"])
        changes = sum(a[1] != b[1] for a, b in zip(members, members[1:]))
        self.assertGreater(changes, 5)
        self.assertEqual(j["status"], "unsettled")

    def test_refuses_capture_order(self):
        data, sched, members = settle_case("late")
        with self.assertRaises(ValueError):
            wgd.judge(members[::-1], data["k"], sched, data["tail"])
        with self.assertRaises(ValueError):
            wgd.judge(members + members[-1:], data["k"], sched, data["tail"])

    def test_always_changing(self):
        """A real checkpoint whose state changes all through the window stays not judged."""
        data, sched, members = settle_case("changing")
        j = wgd.judge(members, data["k"], sched, data["tail"])
        self.assertGreater(len(members), 2)
        self.assertEqual(j["settled_snaps"], 1)
        self.assertEqual(j["status"], "unsettled")

    def test_snapshot_between_read_count_and_read_tick(self):
        """keyinj.S counts a read one instruction before it stores the read tick: a snapshot
        taken in between carries the previous read tick. The window starts at the latest read
        tick of the group, so the judgement is the same as without it."""
        data, sched, members = settle_case("late")
        e0, st0 = members[0]
        stale = [(dict(e0, last_read_tick=e0["last_read_tick"] - 37), st0)] + members[1:]
        a, b = (wgd.judge(m, data["k"], sched, data["tail"]) for m in (stale, members))
        for f in ("status", "settled_snaps", "state", "window", "half", "late"):
            self.assertEqual(a[f], b[f], f)


class RunConf(unittest.TestCase):
    def autoexec(self, keep):
        run_dir = TEST / "conf"
        run_dir.mkdir(parents=True, exist_ok=True)
        text = dosrun.write_conf(run_dir, "fixed 20000", True, 1, keep).read_text(encoding="latin-1")
        return text.split("[autoexec]\n")[1].split()

    def test_keep_holds_the_guest(self):
        # with -silent, DOSBox-X closes when the autoexec ends, so keeping it open needs a wait
        # that leftover scheduled keys cannot end
        after = self.autoexec(True)[self.autoexec(True).index("FD2.EXE") + 1:]
        self.assertEqual(after, [":keep", "pause", "goto", "keep"])
        self.assertEqual(self.autoexec(False)[-1], "exit")


class LEAndSymbols(unittest.TestCase):
    def test_objects_against_independent_parser(self):
        for exe in (dosrun.ORIGINAL_EXE, shared_cache.game_dir() / "FD2.LE", BUILD_OUT / "FD2.EXE"):
            mine, other = S.le_objects(exe), LEImage(exe)
            self.assertEqual([(o.base, o.size) for o in mine], [(b, s) for b, s, _ in other.objs])
            for o in mine:
                self.assertEqual(o.initial[:4096], other.read(o.base, min(4096, len(o.initial))))

    def test_original_layout_against_ghidra_snapshot(self):
        rows = {}
        for line in (REPO / "ghidra_snapshot" / "data.txt").read_text(encoding="utf-8").splitlines():
            c = [x.strip() for x in line.split(" | ")]
            if len(c) > 3 and not line.startswith("#") and "::" not in c[0]:   # not the overlay
                rows[c[3]] = (int(c[0], 16), int(c[1], 16))
        objects = S.le_objects(dosrun.ORIGINAL_EXE)
        lay = S.layout_original(objects, S.NAMES)
        by = {o.number: o.base for o in objects}
        checked = 0
        for n, sym in lay.items():
            if n in rows:      # two pointers have no named data item in Ghidra (data rollcall)
                self.assertEqual((by[sym.obj] + sym.offset, sym.width), rows[n], n)
                checked += 1
        self.assertGreaterEqual(checked, len(S.NAMES) - 2)

    def test_every_addressed_scalar_declaration_is_read(self):
        # Every header line that declares a scalar or pointer global and ends in an address
        # comment is read, whatever other comments stand between the `;` and the address.
        decl = S.declarations()
        line = S.re.compile(r"^extern\s+(?:const\s+)?(\w+)\s*(\*?)\s*(\w+)\s*;.*"
                            r"/\*\s*(0x[0-9A-Fa-f]+)\s*\*/\s*$")
        seen = annotated = 0
        for h in sorted(S.INCLUDE.glob("*.h")):
            for text in h.read_text(encoding="utf-8").splitlines():
                m = line.match(text)
                if not m or not (m.group(2) or m.group(1) in S.WIDTH):
                    continue
                width = 4 if m.group(2) else S.WIDTH[m.group(1)]
                self.assertEqual(decl.get(m.group(3)), (width, int(m.group(4), 16)), text)
                seen += 1
                annotated += text.count("/*") > 1
        self.assertGreater(seen, 100)
        self.assertGreater(annotated, 0)    # the headers do carry such lines

    def declared_signed(self) -> dict:
        """name -> signed of every compared name, from its header line (read here apart from
        snapshot.py): int8 / int16 / int32 are signed, uintN and pointers are not."""
        out = {}
        for h in sorted(S.INCLUDE.glob("*.h")):
            for text in h.read_text(encoding="utf-8").splitlines():
                m = S.re.match(r"^extern\s+(?:const\s+)?(\w+)\s*(\*?)\s*(\w+)\s*;", text)
                if m and m.group(3) in S.NAMES:
                    out[m.group(3)] = not m.group(2) and m.group(1).startswith("int")
        self.assertEqual(set(out), set(S.NAMES))
        return out

    def test_signedness(self):
        signed = self.declared_signed()
        self.assertTrue(any(signed[n] for n in S.VIEW))     # cursor screen, AI scores
        for lay in (S.layout_original(S.le_objects(dosrun.ORIGINAL_EXE), S.NAMES),
                    S.layout_rebuild(S.le_objects(BUILD_OUT / "FD2.EXE"),
                                     (BUILD_OUT / "fd2.map").read_text(encoding="latin-1"),
                                     S.NAMES)):
            self.assertEqual({n: s.signed for n, s in lay.items()}, signed)
        # a signed field reads as two's complement, an unsigned one does not
        objects = S.le_objects(dosrun.ORIGINAL_EXE)
        reader = S.StateReader(objects, S.layout_original(objects, S.NAMES), b"")
        # every object placed at its link vaddr
        base = {o.number: o.base for o in objects}
        reader.locator.base = lambda ram, number: base[number]
        ram = bytearray(max(o.base + o.size for o in objects))
        for n in ("data_fd2_battle_cursor_screen_x", "data_fd2_battle_cursor_world_x"):
            sym = reader.layout[n]
            S.struct.pack_into("<I", ram, base[sym.obj] + sym.offset, 0xFFFFFFFE)
        self.assertEqual(reader.value(bytes(ram), "data_fd2_battle_cursor_screen_x"), -2)
        self.assertEqual(reader.value(bytes(ram), "data_fd2_battle_cursor_world_x"), 0xFFFFFFFE)

    def test_rebuild_layout(self):
        objects = S.le_objects(BUILD_OUT / "FD2.EXE")
        text = (BUILD_OUT / "fd2.map").read_text(encoding="latin-1")
        lay = S.layout_rebuild(objects, text, S.NAMES)
        self.assertEqual(set(lay), set(S.NAMES))
        # the map's offset of an initialised string lands on that string in the EXE's object
        name = "data_fd2_string_save_load_oom_msg_runtime_char"
        sym = next(m for m in S.MAP_SYM.finditer(text) if m.group(3) == name)
        obj = {o.number: o for o in objects}[int(sym.group(1), 16)]
        off = int(sym.group(2), 16)
        self.assertEqual(obj.initial[off:off + 19], b" Out of Memory !!!\n")
        # a map that belongs to another EXE is refused
        bad = text.replace("DGROUP                          0002:00000000        %08x"
                           % obj.size, "DGROUP                          0002:00000000        %08x"
                           % (obj.size + 16))
        self.assertNotEqual(bad, text)
        with self.assertRaises(ValueError):
            S.layout_rebuild(objects, bad, S.NAMES)

    def test_malloc_lengths_from_src(self):
        self.assertEqual(srcsize.malloc_len(S.POINTERS["ROSTER"], S.SRC), 0xA00)
        self.assertEqual(srcsize.malloc_len(S.POINTERS["CONSUMED"], S.SRC), 0x20)
        with self.assertRaises(ValueError):     # set by fd2_load_dat_resource, no malloc
            srcsize.malloc_len(S.POINTERS["TILEMAP"], S.SRC)


class LiveRun(unittest.TestCase):
    def test_runs_ended(self):
        for side in ("orig", "rebuild"):
            meta = LIVE[side]
            self.assertEqual(meta["ended"], "done", side)
            self.assertEqual(meta["keys"], 10)
            self.assertEqual(meta["snapshots"][-1]["keys_read"], 10)

    def test_states_against_save_file(self):
        plain = crypt(SAV.read_bytes())
        count = plain[SAVE_COUNT]
        for side in ("orig", "rebuild"):
            cps = checkpoints(side)["checkpoints"]
            self.assertEqual(sorted(cps), ["10", "8", "9"])
            for k, c in cps.items():
                self.assertEqual(c["status"], "settled", (side, k))
            st = state(side, 8)
            self.assertEqual((st[S.CHAPTER], st[S.TURN], st[S.ACTIVE], st[S.END], st[S.SEED]),
                             (0, 1, 1, 0, 0x5885), side)
            self.assertEqual(st[S.COUNT], count)
            self.assertEqual(st["RUNCHAR"], plain[SAVE_RUNCHAR:SAVE_RUNCHAR + count * 0x50], side)
            self.assertEqual(st["ROSTER"], plain[SAVE_ROSTER:SAVE_ROSTER + 0xA00], side)
            self.assertEqual(st["CONSUMED"], plain[SAVE_CONSUMED:SAVE_CONSUMED + 0x20], side)
            tileevt = fdfield_entry(0 * 3 + 1)
            self.assertEqual(len(st["TILEEVT"]), len(tileevt), side)
            self.assertEqual(st["TILEEVT"], plain[SAVE_TILEEVT:SAVE_TILEEVT + len(tileevt)], side)
            tmap = fdfield_entry(0 * 3)
            self.assertEqual(st["TILEMAP"][:4], tmap[:4], side)
            self.assertEqual(len(st["TILEMAP"]), 4 + tmap[0] * tmap[2] * 4, side)

    def test_original_against_const_anchor_reader(self):
        """extract_state.py finds DGROUP by a CONST string and reads each global at the vaddr of
        its src/include/ declaration."""
        rep = side_dir("orig") / "snap" / "k00008.sav"
        mem = zipfile.ZipFile(rep).read("Memory")
        _, vals = extract_state.extract(rep)
        vals = dict(vals)
        st = state("orig", 8)
        for mine, theirs in ((S.CHAPTER, "chapter_current_chapter_id"),
                             (S.END, "battle_end_code"), (S.TURN, "battle_turn_counter"),
                             (S.COUNT, "battle_runtime_char_count"),
                             ("data_fd2_shared_party_total_gold", "shared_party_total_gold")):
            self.assertEqual(st[mine], vals[theirs], mine)
        blocks = extract_state.heap_blocks(mem, extract_state.find_dgroup_base(mem))
        for b in ("RUNCHAR", "ROSTER", "CONSUMED", "TILEMAP"):
            self.assertEqual(st[b], blocks[b], b)
        self.assertEqual(st["TILEEVT"], blocks["TILEEVT"][:len(st["TILEEVT"])])

    def test_tile_map_pointer_marks_read_as_no_map(self):
        """0 (no map) and 1 (BATTLE_TILE_MAP_DIALOG_ONLY, a dialog shown outside a battle) are
        not addresses: both read as an empty map, everything else as before."""
        ram = bytearray(S.guest_ram(side_dir("orig") / "snap" / "k00008.sav"))
        reader = S.reader_for(dosrun.ORIGINAL_EXE, shared_cache.game_dir() / "FDFIELD.DAT")
        real = reader.read(ram)
        self.assertEqual(real["TILEMAP"], state("orig", 8)["TILEMAP"])
        sym = reader.layout[S.POINTERS["TILEMAP"]]
        at = reader.locator.base(ram, sym.obj) + sym.offset
        for mark in (0, 1):
            struct.pack_into("<I", ram, at, mark)
            self.assertEqual(reader.read(ram), dict(real, TILEMAP=b""), mark)

    def test_const_anchor_reader_reads_tile_map_pointer_marks_as_no_map(self):
        mem = bytearray(zipfile.ZipFile(side_dir("orig") / "snap" / "k00008.sav").read("Memory"))
        base = extract_state.find_dgroup_base(mem)
        real = extract_state.heap_blocks(mem, base)
        self.assertEqual(real["TILEMAP"], state("orig", 8)["TILEMAP"])
        at = base + S.declarations()[S.POINTERS["TILEMAP"]][1]
        for mark in (0, 1):
            struct.pack_into("<I", mem, at, mark)
            self.assertEqual(extract_state.heap_blocks(mem, base), dict(real, TILEMAP=b""), mark)

    def test_retention_after_run(self):
        for side in ("orig", "rebuild"):
            files = sorted(p.name for p in (TEST / "pristine" / side / "snap").iterdir())
            self.assertEqual(files, ["k00008.sav", "k00009.sav", "k00010.sav", "last.sav"], side)
            self.assertFalse((TEST / "pristine" / side / "save").exists())

    def test_settle_check_groups(self):
        """settle_check.groups regroups a run.json as decode judged it, and refuses one whose
        decoded snapshots lack a field of today's field set."""
        import settle_check
        meta = json.loads((TEST / "pristine" / "orig" / "run.json").read_text(encoding="utf-8"))
        cps = json.loads((TEST / "pristine" / "orig" / "checkpoints.json").read_text(
            encoding="utf-8"))["checkpoints"]
        groups = settle_check.groups(meta)
        for k, c in cps.items():
            self.assertEqual([e["snap"] for e, _ in groups.get(int(k), [])],
                             [s for s in c.get("snaps", [])], k)
        old = copy.deepcopy(meta)
        ent = next(e for e in old["snapshots"] if "error" not in e and "state_error" not in e
                   and "duplicate" not in e)
        del ent[S.VIEW[-1]]
        with self.assertRaises(ValueError):
            settle_check.groups(old)

    def test_injector_log(self):
        """Every key read once, in order; a key is typed `delay` ticks (counting the tick that
        saw the previous key read as the first) after that read, a discarded key on that tick."""
        sched = keyinj.parse(SCHED)
        for side in ("orig", "rebuild"):
            meta = json.loads((TEST / "pristine" / side / "run.json").read_text(encoding="utf-8"))
            kl = meta["keylog"]
            self.assertLess(kl["log_count"], keyinj.LOGMAX)
            dl = keyinj.deliveries((TEST / "pristine" / side / "keylog.bin").read_bytes(),
                                   kl["buf_lo"], kl["buf_hi"])
            reads = [d for d in dl if d[1] == "read"]
            self.assertEqual(len(reads), kl["keys_read"], side)
            self.assertNotIn(None, [d[1] for d in dl[:-1]])
            k, prev, retype = 0, 0, False      # the install zeroes the tick
            for typed, fate, at in dl:
                if retype:
                    expect = prev
                else:   # the first key counts from the install, whose tick is 0
                    expect = prev + max(sched.keys[k][0], 1) - (0 if k == 0 else 1)
                self.assertEqual(typed, expect, (side, k, retype))
                retype = fate == "discarded"
                prev = at
                k += fate == "read"
            self.assertEqual(k, len(sched.keys))
            # the tick the injector stored for the last read is the log's tick of that read
            # (the log keeps the low word), and it is the run's length
            last_read = [at for _, fate, at in dl if fate == "read"][-1]
            self.assertEqual(meta["done_tick"] & 0xFFFF, last_read, side)
            self.assertEqual(meta["snapshots"][-1]["last_read_tick"], meta["done_tick"], side)

    def test_run_original(self):
        meta = LIVE["run_original"]
        self.assertEqual(meta["ended"], "done")
        snaps = [s for s in meta["snapshots"] if "error" not in s]
        self.assertEqual(snaps[-1]["keys_read"], 10)
        for s in snaps:
            png = Path(meta["run_dir"]) / "snap" / s["snap"]
            self.assertTrue(png.exists(), s["snap"])
            # before the game sets mode 13h (no key read yet) there is no picture to write
            before = "screen_error" in s and s["keys_read"] == 0
            self.assertTrue(before or png.with_suffix(".png").exists(), s["snap"])
        self.assertEqual(json.loads((Path(meta["run_dir"]) / "run.json").read_text(encoding="utf-8"))
                         ["keys"], 10)
        last = Path(meta["run_dir"]) / "snap" / snaps[-1]["snap"]
        self.assertEqual(decode_png(last.with_suffix(".png")), (320, 200, S.screen(last)))
        # the battle screen is drawn: many distinct palette indices, not a blank frame
        self.assertGreater(len(set(S.screen(last))), 16)

    def test_screen_position(self):
        # fd2_composite_battle_frame copies a 312x192 view to (4, 4) (src/gfx/rndscene.c), so a
        # battle frame keeps a 4-pixel border of colour 0; a frame read at a shifted offset does not
        meta = LIVE["run_original"]
        last = [s for s in meta["snapshots"] if "error" not in s][-1]
        px = S.screen(Path(meta["run_dir"]) / "snap" / last["snap"])
        border = {px[y * 320 + x] for y in range(200) for x in range(320)
                  if not (4 <= y < 196 and 4 <= x < 316)}
        self.assertEqual(border, {0})
        self.assertTrue(any(px[4 * 320 + 4:4 * 320 + 316]) and any(px[195 * 320 + 4:195 * 320 + 316]))


class Compare(unittest.TestCase):
    def setUp(self):
        self.case = "cmp_" + self._testMethodName
        shutil.rmtree(TEST / self.case, ignore_errors=True)
        for side in ("orig", "rebuild"):
            shutil.copytree(TEST / "pristine" / side, TEST / self.case / side)

    def edit(self, side, k, fn):
        p = TEST / self.case / side / "checkpoints.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        fn(d["checkpoints"][str(k)])
        p.write_text(json.dumps(d), encoding="utf-8")

    def compare(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = wgd.compare(self.case, "orig", "rebuild")
        res = json.loads((TEST / self.case / "compare_orig_rebuild.json").read_text(encoding="utf-8"))
        return rc, res, out.getvalue()

    def snaps(self, side):
        return sorted(p.name for p in (TEST / self.case / side / "snap").iterdir())

    def test_all_match_prunes_everything(self):
        rc, res, _ = self.compare()
        self.assertEqual((rc, res["judged"], res["first_inconsistency"]), (0, 3, None))
        self.assertEqual(self.snaps("orig") + self.snaps("rebuild"), [])

    def test_scalar_difference(self):
        def bump(c):
            c["state"][S.SEED] ^= 1
        self.edit("rebuild", 10, bump)
        rc, res, out = self.compare()
        self.assertEqual(rc, 1)
        self.assertEqual(res["first_inconsistency"]["k"], 10)
        self.assertEqual(res["first_inconsistency"]["fields"],
                         ["%s %d / %d" % (S.SEED, 0x5885, 0x5884)])
        self.assertEqual(res["last_agreeing"], 9)
        self.assertEqual(self.snaps("orig"), ["k00009.sav", "k00010.sav"])
        self.assertEqual(self.snaps("rebuild"), ["k00009.sav", "k00010.sav"])

    def test_block_difference_stops_at_first(self):
        def poke(c):
            b = bytearray.fromhex(c["state"]["RUNCHAR"])
            b[2 * 0x50 + 0x40] ^= 0xFF
            c["state"]["RUNCHAR"] = b.hex()
        self.edit("orig", 9, poke)
        self.edit("orig", 10, poke)
        rc, res, out = self.compare()
        self.assertEqual(rc, 1)
        self.assertEqual(res["first_inconsistency"]["k"], 9)
        self.assertEqual(res["first_inconsistency"]["fields"],
                         ["RUNCHAR length 960 / 960, 1 bytes differ, first at +0xE0 (unit 2 +0x40)"])
        self.assertEqual(self.snaps("orig"), ["k00008.sav", "k00009.sav"])

    def test_length_difference(self):
        def cut(c):
            c["state"]["TILEMAP"] = c["state"]["TILEMAP"][:-8]
        self.edit("rebuild", 8, cut)
        rc, res, _ = self.compare()
        self.assertEqual(res["first_inconsistency"]["k"], 8)
        n = len(state("orig", 8)["TILEMAP"])
        self.assertEqual(res["first_inconsistency"]["fields"],
                         ["TILEMAP length %d / %d, 0 bytes differ, first at +0x%X" % (n, n - 4, n - 4)])
        self.assertIsNone(res["last_agreeing"])
        self.assertEqual(self.snaps("orig"), ["k00008.sav"])

    def test_unsettled_not_judged(self):
        def unsettle(c):
            c["status"], c["settled_snaps"] = "unsettled", 1
            c["state"][S.SEED] ^= 1
        self.edit("orig", 9, unsettle)
        rc, res, out = self.compare()
        self.assertEqual((rc, res["judged"], res["one_sided"]), (0, 2, 1))
        self.assertIn("k=    9  not judged: orig unsettled (1/", out)
        self.assertIn("runs ended: orig done, rebuild done", out)

    def test_missing_checkpoint(self):
        self.edit("rebuild", 10, lambda c: (c.clear(), c.update(status="missing")))
        (TEST / self.case / "rebuild" / "snap" / "k00010.sav").unlink()  # never reached: no snapshot
        rc, res, _ = self.compare()
        self.assertEqual(rc, 1)
        self.assertEqual(res["first_inconsistency"], {
            "k": 10, "fields": ["checkpoint not available: orig settled, rebuild missing"]})
        # the side without a snapshot of k=10 keeps its last one
        self.assertEqual(self.snaps("rebuild"), ["k00009.sav", "last.sav"])
        self.assertEqual(self.snaps("orig"), ["k00009.sav", "k00010.sav"])

    def test_undecoded_checkpoint(self):
        self.edit("orig", 8, lambda c: (c.clear(), c.update(status="undecoded")))
        (TEST / self.case / "orig" / "snap" / "k00008.sav").unlink()
        rc, res, _ = self.compare()
        self.assertEqual(rc, 1)
        self.assertEqual(res["first_inconsistency"]["fields"],
                         ["checkpoint not available: orig undecoded, rebuild settled"])
        self.assertEqual(self.snaps("orig"), ["last.sav"])
        self.assertEqual(self.snaps("rebuild"), ["k00008.sav"])

    def test_other_schedule_refused(self):
        p = TEST / self.case / "rebuild" / "checkpoints.json"
        d = json.loads(p.read_text(encoding="utf-8"))
        d["schedule"] = "0" * 12
        p.write_text(json.dumps(d), encoding="utf-8")
        with self.assertRaises(SystemExit):
            wgd.compare(self.case, "orig", "rebuild")


if __name__ == "__main__":
    unittest.main(verbosity=2)
