"""Tests for the worklist tool, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/worklist/test_worklist.py

Needs Ghidra with FD2.LE open and serving on 127.0.0.1:8089. Every run collects afresh into
emptied directories under workspace/worklist/test/ and only reads what it wrote itself. The
ordering edges and the indirect-call candidates are cross-checked against data the tool does not
use: the real game file fd2_game_files/FD2.LE, disassembled with capstone and parsed by the
independent LE parser of tools/coverage/test_coverage.py. The checks must pass on the real
collection, and every injected error below (made on a copy of the real inputs or plan) must be
caught by the named check.
"""
from __future__ import annotations

import collections
import contextlib
import copy
import io
import json
import re
import shutil
import struct
import sys
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "ghidra_slot"))
import ghidra_slot  # noqa: E402

import capstone
from capstone import x86

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "coverage"))
import worklist as W  # noqa: E402
from test_coverage import parse_le  # noqa: E402

WORK = W.WORK / "test"
GAME_LE = shared_cache.game_dir() / "FD2.LE"
CLASSIFICATION = {"class", "category", "target", "decision", "judge", "kind_of", "classification", "meaning"}


def fresh(name: str) -> Path:
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    return d


def run_main(args: list[str]) -> int:
    with contextlib.redirect_stdout(io.StringIO()):
        return W.main(args)


def files_under(d: Path) -> dict[str, bytes]:
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}


def le_image(data: bytes) -> dict[int, bytes]:
    """Object base -> the object's bytes as loaded (IBM LX/LE format: header +0x80 data pages
    offset from the file start, +0x28 page size, +0x2C bytes on the last page, +0x14 page count;
    the object table as in parse_le)."""
    le = struct.unpack_from("<I", data, 0x3C)[0] if data[:2] == b"MZ" else 0
    u32 = lambda off: struct.unpack_from("<I", data, le + off)[0]
    page_size, last, n_pages, pages = u32(0x28), u32(0x2C), u32(0x14), u32(0x80)
    objs, _ = parse_le(data)
    out = {}
    for o in objs:
        buf = bytearray()
        for i in range(o["npages"]):
            page = o["pmi"] + i
            n = last if page == n_pages else page_size
            off = pages + (page - 1) * page_size
            buf += data[off:off + n]
        out[o["base"]] = bytes(buf[:o["vsize"]]) + bytes(max(0, o["vsize"] - len(buf)))
    return out


def body_ranges(out: Path) -> dict[str, list[tuple[int, int]]]:
    """Game function -> its body's address ranges (start, end inclusive), from BodyRanges.java."""
    body = json.dumps({"script_name": (Path(__file__).resolve().parent / "BodyRanges.java").as_posix(),
                       "args": out.as_posix()}).encode("utf-8")
    query = urllib.parse.urlencode({"program": W.universe.PROGRAM})
    req = urllib.request.Request(f"{W.universe.GHIDRA}/run_ghidra_script?{query}", data=body,
                                 headers={"Content-Type": "application/json"})
    with ghidra_slot.slot("test_worklist"), urllib.request.urlopen(req, timeout=600) as r:
        resp = json.loads(r.read().decode("utf-8"))
    console = resp.get("console_output", resp.get("error", ""))
    if not (resp.get("success") and re.search(r"^Program: FD2\.LE", console, re.M)
            and re.search(r"^funcs=\d+ ranges=\d+", console, re.M)):
        raise RuntimeError(f"BodyRanges.java did not complete: {console[-800:]}")
    ranges = collections.defaultdict(list)
    for r in W.evidence.read_tsv(out):
        ranges[r["func"]].append((int(r["start"], 16), int(r["end"], 16)))
    return ranges


def disassemble(image: dict[int, bytes], start: int, size: int):
    base = max(b for b in image if b <= start)
    blob = image[base][start - base:start - base + size]
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.detail = True
    return list(md.disasm(blob, start))


class Collection(unittest.TestCase):
    """Two plain runs and one run with --group / --func on the current FD2.LE state."""

    @classmethod
    def setUpClass(cls):
        cls.a, cls.b, cls.c = fresh("run_a"), fresh("run_b"), fresh("run_c")
        cls.rc = run_main(["--out", str(cls.a)])
        run_main(["--out", str(cls.b)])
        cls.files_a, cls.files_b = files_under(cls.a), files_under(cls.b)
        cls.units = W.evidence.read_tsv(cls.a / "units.tsv")
        cls.edges = W.evidence.read_tsv(cls.a / "edges.tsv")
        cls.ukeys = W.evidence.read_tsv(cls.a / "evidence" / "universe" / "universe.tsv")
        cls.ffuncs = W.evidence.read_tsv(cls.a / "frame" / "funcs.tsv")
        cls.exits = W.evidence.read_tsv(cls.a / "frame" / "exits.tsv")
        cls.fcalls = W.evidence.read_tsv(cls.a / "frame" / "calls.tsv")
        game = {r["func"] for r in cls.ffuncs}
        cls.tables = [t for t in W.evidence.read_tsv(cls.a / "frame" / "tables.tsv") if t["host"] in game]
        cls.fixup_purge = W.evidence.read_tsv(cls.a / "frame" / "fixup_purge.tsv")
        # two single-function units at level 0, merged by --group in run c
        singles = [u for u in cls.units if u["level"] == "0" and "," not in u["members"]]
        cls.g1, cls.g2 = singles[0]["unit"], singles[-1]["unit"]
        cls.rc_c = run_main(["--out", str(cls.c), "--group", f"{cls.g1},{cls.g2}", "--func", cls.g2])
        # the in-memory inputs, rebuilt from the files of run a (after the byte comparison above)
        summary = re.search(r"^script: (.*)$", (cls.a / "evidence" / "report.txt").read_text(encoding="utf-8"),
                            re.M).group(1)
        cls.inp = W.load(cls.a, [], [], summary)
        cls.res = W.build(cls.inp)

    # -- the real collection --------------------------------------------------------------------

    def test_main_succeeds(self):
        self.assertEqual(self.rc, 0)
        self.assertTrue((self.a / "report.txt").read_text(encoding="utf-8").endswith("all checks passed\n"))
        self.assertEqual(self.res.fails, [])

    def test_two_runs_are_byte_identical(self):
        self.assertEqual(sorted(self.files_a), sorted(self.files_b))
        for name in self.files_a:
            with self.subTest(file=name):
                self.assertEqual(self.files_a[name], self.files_b[name])

    def test_files_are_utf8_with_lf_only(self):
        mine = [n for n in self.files_a if not n.startswith(("frame/", "evidence/"))]
        self.assertGreater(len(mine), 3)
        for name in mine:
            with self.subTest(file=name):
                data = self.files_a[name]
                self.assertNotIn(b"\r", data)
                data.decode("utf-8")
                self.assertTrue(data.endswith(b"\n"))

    def test_columns_are_the_documented_ones(self):
        doc = (W.REPO / "tools" / "worklist" / "_index.md").read_text(encoding="utf-8")
        out = doc[doc.index("## 輸出"):doc.index("## 測試")]
        documented = {}
        for m in re.finditer(r"^\| `([a-z_<>/]+\.tsv)` \| [^\n]*?`([a-z_]+(?: [a-z_]+){2,})`", out, re.M):
            documented[m.group(1)] = m.group(2).split()
        self.assertEqual(sorted(documented), ["edges.tsv", "units.tsv", "units/<unit>.tsv"])
        self.assertEqual(documented["units.tsv"], list(W.UNIT_COLS))
        self.assertEqual(documented["edges.tsv"], list(W.EDGE_COLS))
        self.assertEqual(documented["units/<unit>.tsv"], list(W.COLS))
        for name, cols in (("units.tsv", W.UNIT_COLS), ("edges.tsv", W.EDGE_COLS)):
            self.assertEqual(self.files_a[name].decode("utf-8").split("\n", 1)[0].split("\t"), list(cols))
        lists = [n for n in self.files_a if re.fullmatch(r"units/[^/]+\.tsv", n)]
        for name in lists:
            self.assertEqual(self.files_a[name].decode("utf-8").split("\n", 1)[0].split("\t"), list(W.COLS))
        self.assertFalse(CLASSIFICATION & (set(W.COLS) | set(W.UNIT_COLS) | set(W.EDGE_COLS)))

    def test_worklists_hold_the_universe_once(self):
        # read back from the written files, against the universe.tsv tools/evidence/ wrote
        members = {u["unit"]: set(u["members"].split(",")) for u in self.units}
        seen = collections.Counter()
        text = {k["key"]: (k["func"], k["text"], k["kind"]) for k in self.ukeys}
        for name in members:
            p = self.a / "units" / f"{name}.tsv"
            self.assertTrue(p.is_file(), name)
            self.assertTrue((self.a / "units" / f"{name}.txt").is_file(), name)
            rows = W.evidence.read_tsv(p)
            for r in rows:
                seen[r["key"]] += 1
                self.assertIn(r["func"], members[name])
                self.assertEqual((r["func"], r["text"], r["kind"]), text[r["key"]])
            order = [k["key"] for k in self.ukeys if k["func"] in members[name]]
            self.assertEqual([r["key"] for r in rows], order, name)
        self.assertEqual(set(seen), set(text))
        self.assertEqual(set(seen.values()), {1})

    def test_evidence_columns_come_from_the_evidence_files(self):
        imm = {r["key"]: r for r in W.evidence.read_tsv(self.a / "evidence" / "imm.tsv")}
        addr = {r["key"]: r for r in W.evidence.read_tsv(self.a / "evidence" / "addr.tsv")}
        frame = collections.defaultdict(list)
        for r in W.evidence.read_tsv(self.a / "frame" / "frame.tsv"):
            frame[r["instr"]].append(r)
        n_stack = 0
        for r in self.res.rows.values():
            if r["kind"] == "immediate":
                self.assertEqual({c: r[c] for c in W.IMM_JOIN}, {c: imm[r["key"]][s] for c, s in W.IMM_JOIN.items()})
            elif r["kind"] in ("memory", "lea-displacement"):
                self.assertEqual({c: r[c] for c in W.ADDR_JOIN}, {c: addr[r["key"]][s] for c, s in W.ADDR_JOIN.items()})
            else:
                n_stack += 1
                # the stack operands of the instruction, matched by direction (LEA has none)
                rw = r["key"].split(":")[2]
                cands = [f for f in frame[r["instr"]]
                         if (r["kind"] == "stack lea-displacement" and f["rw"] == "LEA" and f["opidx"] == rw)
                         or (r["kind"] == "stack" and rw in f["rw"])]
                self.assertEqual(r["frame"], " | ".join(f["frame"] for f in cands), r["key"])
                self.assertEqual(r["other_walks"], " | ".join(f["other_walks"] for f in cands), r["key"])
                self.assertTrue(all(r[c] == "" for c in list(W.IMM_JOIN) + list(W.ADDR_JOIN)))
        self.assertGreater(n_stack, 0)

    # -- ordering, against the game file ----------------------------------------------------------

    def test_edges_agree_with_the_game_file(self):
        image = le_image(GAME_LE.read_bytes())
        entry = {r["func"]: int(r["entry"], 16) for r in self.ffuncs}
        by_entry = {v: k for k, v in entry.items()}
        ranges = body_ranges(fresh("bodies") / "bodies.tsv")
        self.assertEqual(set(ranges), set(entry))
        body, instrs = {}, {}
        calls, indirect, jumps = set(), set(), set()
        for f, e in entry.items():
            insns = []
            for lo, hi in ranges[f]:
                part = disassemble(image, lo, hi - lo + 1)
                # every range of a game function body is instructions only (tools/coverage/)
                self.assertEqual(part[-1].address + part[-1].size, hi + 1, f"{f}: {lo:x}..{hi:x} does not decode")
                insns += part
            instrs[f] = {i.address for i in insns}
            for i in insns:
                body[i.address] = f
                ops = i.operands
                if i.id == x86.X86_INS_CALL:
                    if ops[0].type == x86.X86_OP_IMM:
                        if ops[0].imm in by_entry:
                            calls.add((f, by_entry[ops[0].imm], f"{i.address:08x}"))
                    else:
                        indirect.add((f, f"{i.address:08x}"))
                elif i.group(capstone.CS_GRP_JUMP) and ops and ops[0].type == x86.X86_OP_IMM:
                    t = ops[0].imm
                    if t in by_entry and by_entry[t] != f:
                        jumps.add((f, by_entry[t], f"{i.address:08x}"))
            # falling off the end of a range into another function's entry
            for lo, hi in ranges[f]:
                last = next(i for i in insns if i.address <= hi < i.address + i.size)
                ends = last.group(capstone.CS_GRP_RET) or last.id == x86.X86_INS_JMP
                if not ends and hi + 1 in by_entry and by_entry[hi + 1] != f:
                    jumps.add((f, by_entry[hi + 1], f"{last.address:08x}"))
        # the universe's instructions are among the disassembled ones
        for k in self.ukeys:
            self.assertIn(int(k["instr"], 16), instrs[k["func"]], k["key"])
        ours = collections.defaultdict(set)
        for e in self.edges:
            ours[e["kind"]].add((e["caller"], e["callee"], e["instr"]))
        self.assertEqual(ours["call"], calls)
        self.assertEqual({(t["host"], t["instr"]) for t in self.tables}, indirect)
        own = {x for x in ours["flow-to-entry"] if body[int(x[2], 16)] == x[0]}
        self.assertEqual(own, jumps)
        # a flow-to-entry edge from another function's body: the caller's walk entered that body
        into = {(r["walker"], r["to_host"]) for r in self.exits}
        for x in ours["flow-to-entry"] - own:
            self.assertIn((x[0], body[int(x[2], 16)]), into, x)
        # a direct CALL in another function's body that the caller's walk entered (a shared tail):
        # the CALL is in that body by the game file, and every such CALL of every walk is an edge.
        # exits.tsv lists the step out of the walker's own body; from an entered body the walk goes on
        # where that body's own walk goes, so the bodies a walk enters are the closure of the steps
        reach = collections.defaultdict(set)
        for w, h in into:
            reach[w].add(h)
        grown = True
        while grown:
            grown = False
            for w in list(reach):
                more = set().union(*(reach.get(h, set()) for h in reach[w])) - reach[w] - {w}
                if more:
                    reach[w] |= more
                    grown = True
        for caller, callee, instr in ours["entered-call"]:
            host = body[int(instr, 16)]
            self.assertNotEqual(host, caller)
            self.assertIn((host, callee, instr), calls)
            self.assertIn(host, reach[caller], (caller, callee, instr))
        walked = {(r["walker"], r["callee"], r["instr"]) for r in self.fcalls
                  if r["kind"] == "direct" and r["walker"] != r["host"] and r["callee"] in entry}
        self.assertEqual(ours["entered-call"], walked)
        self.assertTrue(walked)
        # the same for an indirect CALL in an entered body: the caller waits for every candidate
        ent = {int(r["entry"], 16): r["func"] for r in self.ffuncs}
        want_ind = set()
        for r in self.fcalls:
            if r["kind"] == "indirect" and r["walker"] != r["host"] and r["walker"] in entry and r["host"] in entry:
                self.assertIn((body[int(r["instr"], 16)], r["instr"]), indirect)
                for x in self.res.plan.candidates[r["instr"]]:
                    if int(x["target"], 16) in ent:
                        want_ind.add((r["walker"], ent[int(x["target"], 16)], r["instr"]))
        self.assertEqual(ours["entered-indirect"], want_ind)
        # fd2_show_chapter_intro_text_dialog_mode_3 jumps into the tail of
        # fd2_show_chapter_dialog_with_portrait_set_1, which calls fd2_display_dialog_scene at 0x34C15
        self.assertIn(("fd2_show_chapter_intro_text_dialog_mode_3", "fd2_display_dialog_scene", "00034c15"),
                      ours["entered-call"])

    def test_indirect_candidates_agree_with_the_game_file(self):
        _, fixups = parse_le(GAME_LE.read_bytes())
        entry = {int(r["entry"], 16): r["func"] for r in self.ffuncs}
        for t in self.tables:
            a, b = int(t["first"], 16), int(t["last"], 16)
            want = sorted((s, d) for s, d in fixups if a <= s <= b)
            got = sorted((int(x["site"], 16), int(x["target"], 16)) for x in self.res.plan.candidates[t["instr"]])
            self.assertEqual(got, want, t["instr"])
            self.assertTrue(all(d in entry for _, d in want), t["instr"])
            self.assertTrue((t["table"] >= t["first"]) and (t["table"] <= t["last"]))
            edges = {(e["caller"], e["callee"]) for e in self.edges if e["kind"] == "indirect" and e["instr"] == t["instr"]}
            self.assertEqual(edges, {(t["host"], entry[d]) for _, d in want})

    def test_order_from_the_written_files(self):
        # recomputed from units.tsv and edges.tsv alone
        unit = {f: u for u in self.units for f in u["members"].split(",")}
        n = {u["unit"]: int(u["n"]) for u in self.units}
        level = {u["unit"]: int(u["level"]) for u in self.units}
        self.assertEqual(sorted(n.values()), list(range(1, len(self.units) + 1)))
        self.assertEqual(set(unit), {r["func"] for r in self.ffuncs})
        deps = collections.defaultdict(set)
        for e in self.edges:
            a, b = unit[e["caller"]]["unit"], unit[e["callee"]]["unit"]
            if a != b:
                deps[a].add(b)
                self.assertGreater(n[a], n[b], e)
        for u in self.units:
            want = set(u["deps"].split(",")) - {""}
            self.assertEqual(want, deps[u["unit"]], u["unit"])
            self.assertEqual(level[u["unit"]], 1 + max((level[d] for d in want), default=-1), u["unit"])
        # processing order: by level, then by the unit's entry
        entry = {r["func"]: r["entry"] for r in self.ffuncs}
        self.assertEqual([u["unit"] for u in self.units],
                         [u["unit"] for u in sorted(self.units, key=lambda u: (int(u["level"]), entry[u["unit"]]))])

    def test_forced_groups_from_the_frame_files(self):
        unit = {f: u["unit"] for u in self.units for f in u["members"].split(",")}
        reasons = {u["unit"]: u["reasons"].split(",") for u in self.units}
        # fragments: a function whose own walk returns with ESP != 0 (tools/frame/ check 3)
        frags = [r for r in self.ffuncs if any(x.split("=")[1] != "0" for x in r["rets"].split(",") if x)]
        self.assertTrue(frags)
        for r in frags:
            walkers = {x["walker"] for x in self.exits if x["to_host"] == r["func"] and x["to_is_entry"] == "1"}
            self.assertTrue(walkers, r["func"])
            self.assertEqual({unit[w] for w in walkers | {r["func"]}}, {unit[r["func"]]}, r["func"])
            self.assertIn(f"fragment:{r['func']}", reasons[unit[r["func"]]])
        # ANI decoding: the dispatcher and every candidate of its table, which are the chunk handlers
        ani = unit[W.ANI_DISPATCHER]
        handlers = {f for f in unit if f.startswith("fd2_ani_decoder_chunk_")}
        self.assertTrue(handlers)
        self.assertEqual({f for f, u in unit.items() if u == ani}, handlers | {W.ANI_DISPATCHER})
        self.assertIn("ani", reasons[ani])

    def test_group_and_func_options(self):
        self.assertEqual(self.rc_c, 0)
        units = W.evidence.read_tsv(self.c / "units.tsv")
        u = next(x for x in units if self.g1 in x["members"].split(","))
        self.assertEqual(set(u["members"].split(",")), {self.g1, self.g2})
        self.assertIn(f"group:{self.g1},{self.g2}", u["reasons"])
        written = sorted(p.name for p in (self.c / "units").iterdir())
        self.assertEqual(written, [f"{u['unit']}.tsv", f"{u['unit']}.txt"])
        rows = W.evidence.read_tsv(self.c / "units" / f"{u['unit']}.tsv")
        want = [k["key"] for k in self.ukeys if k["func"] in (self.g1, self.g2)]
        self.assertEqual([r["key"] for r in rows], want)
        self.assertEqual({r["func"] for r in rows}, {self.g1, self.g2} & {k["func"] for k in self.ukeys})

    def test_overlapping_and_reversed_groups(self):
        # a --group listing a fragment's members in the opposite order, and two groups sharing a
        # function, merge into one unit and pass every check
        frag = next(iter(self.inp.frep.fragments))
        entrant = sorted(w for w, _ in self.inp.frep.entered[frag])[0]
        singles = [u.name for u in self.res.plan.units if len(u.members) == 1 and not u.reasons]
        a, b, c = singles[:3]
        with contextlib.redirect_stdout(io.StringIO()):
            res = W.build(self.inp, [[entrant, frag], [a, b], [c, b]])
        self.assertEqual(res.fails, [])
        self.assertEqual(res.plan.unit_of[entrant], res.plan.unit_of[frag])
        self.assertEqual({res.plan.unit_of[x] for x in (a, b, c)}, {res.plan.unit_of[a]})

    def test_context_lists_fragment_entrants_and_shared_tails(self):
        frag = next(f for f in self.inp.frep.fragments)
        u = self.res.plan.unit_of[frag]
        txt = (self.a / "units" / f"{u}.txt").read_text(encoding="utf-8")
        for w, esp in self.inp.frep.entered[frag]:
            self.assertIn(f"{w} at ESP {esp}", txt)
        for r in self.exits:
            if r["to_is_entry"] == "0" and r["to_host"] in self.inp.funcs and r["walker"] != r["to_host"]:
                host = self.res.plan.unit_of[r["to_host"]]
                if self.res.plan.unit_of[r["walker"]] != host:
                    t = (self.a / "units" / f"{host}.txt").read_text(encoding="utf-8")
                    self.assertIn(f"{r['from']} -> {r['to']}", t)

    # -- injected errors --------------------------------------------------------------------------

    def fails_of(self, inp: W.Inputs, extra=None) -> list[str]:
        with contextlib.redirect_stdout(io.StringIO()):
            return W.build(inp, extra).fails

    def assert_caught(self, fails: list[str], check: str, text: str = "") -> None:
        hit = [x for x in fails if x.startswith(check + ".") and text in x]
        self.assertTrue(hit, f"check {check} ({text!r}) not raised; got {fails[:5]}")

    def inp_copy(self) -> W.Inputs:
        c = copy.copy(self.inp)
        c.fails = list(self.inp.fails)
        c.keys = list(self.inp.keys)
        c.frame_rows = list(self.inp.frame_rows)
        c.funcs = dict(self.inp.funcs)
        c.ev_funcs = set(self.inp.ev_funcs)
        c.eres = copy.copy(self.inp.eres)
        c.eres.imm, c.eres.addr = list(self.inp.eres.imm), list(self.inp.eres.addr)
        c.ff = dict(self.inp.ff)
        return c

    def test_upstream_failure(self):
        # the two collections enumerated different universes (a raw row missing on one side), and
        # tools/frame/ fails its own checks
        d = fresh("upstream")
        shutil.copytree(self.a / "frame", d / "frame")
        shutil.copytree(self.a / "evidence", d / "evidence")
        raw = d / "evidence" / "universe" / "raw.tsv"
        lines = raw.read_bytes().split(b"\n")
        raw.write_bytes(b"\n".join(lines[:1] + lines[2:]))
        summary = re.search(r"^script: (.*)$", (d / "evidence" / "report.txt").read_text(encoding="utf-8"), re.M).group(1)
        fails = W.load(d, [], [], summary).fails
        self.assert_caught(fails, "1", "different universes")
        self.assert_caught(W.load(d, ["injected frame"], [], summary).fails, "1", "tools/frame/")

    def test_function_sets_differ(self):
        c = self.inp_copy()
        c.ev_funcs.discard(next(iter(c.funcs)))
        self.assert_caught(self.fails_of(c), "2", "different game functions")

    def test_key_of_an_unknown_function(self):
        c = self.inp_copy()
        k = copy.copy(c.keys[0])
        k.func = "nosuch"
        c.keys[0] = k
        self.assert_caught(self.fails_of(c), "2", "nosuch")

    def test_func_that_is_not_a_game_function(self):
        with contextlib.redirect_stdout(io.StringIO()):
            res = W.build(self.inp, None, ["nosuch"])
        self.assert_caught(res.fails, "2", "--func nosuch")
        d = fresh("bad_func")
        d.mkdir(parents=True)
        self.assertEqual(W.write_all(res, self.inp, d, {"nosuch"}), [])
        self.assertEqual(list((d / "units").iterdir()), [])

    def test_frame_row_missing(self):
        c = self.inp_copy()
        del c.frame_rows[0]
        self.assert_caught(self.fails_of(c), "3", "has no frame row")

    def test_frame_row_of_no_key(self):
        c = self.inp_copy()
        c.frame_rows.append({**c.frame_rows[0], "instr": "ffffffff"})
        self.assert_caught(self.fails_of(c), "3", "belongs to no key")

    def test_imm_row_missing(self):
        c = self.inp_copy()
        del c.eres.imm[0]
        self.assert_caught(self.fails_of(c), "3", "0 imm.tsv rows")

    def test_imm_row_not_in_the_universe(self):
        c = self.inp_copy()
        c.eres.imm.append({**c.eres.imm[0], "key": "I:ffffffff:0"})
        self.assert_caught(self.fails_of(c), "3", "imm.tsv row I:ffffffff:0")

    def test_addr_row_twice(self):
        c = self.inp_copy()
        c.eres.addr.append(c.eres.addr[0])
        self.assert_caught(self.fails_of(c), "3", "2 addr.tsv rows")

    def test_addr_row_not_in_the_universe(self):
        c = self.inp_copy()
        c.eres.addr.append({**c.eres.addr[0], "key": "M:ffffffff:R"})
        self.assert_caught(self.fails_of(c), "3", "addr.tsv row M:ffffffff:R")

    def test_indirect_candidate_missing(self):
        c = self.inp_copy()
        t = c.ff["tables"][0]
        drop = next(x for x in c.ff["fixup_purge"] if x["site"] == t["first"])
        c.ff["fixup_purge"] = [x for x in c.ff["fixup_purge"] if x is not drop]
        self.assert_caught(self.fails_of(c), "4", t["instr"])

    def test_unknown_group_member(self):
        self.assert_caught(self.fails_of(self.inp_copy(), [["nosuch", W.ANI_DISPATCHER]]), "5", "nosuch")

    def test_ani_dispatcher_missing(self):
        c = self.inp_copy()
        del c.funcs[W.ANI_DISPATCHER]
        self.assert_caught(self.fails_of(c), "5", "ANI dispatcher")

    def plan_copy(self) -> W.Plan:
        return copy.deepcopy(self.res.plan)

    def test_function_in_two_units(self):
        pl = self.plan_copy()
        pl.units[1].members.append(pl.units[0].members[0])
        self.assert_caught(W.check_plan(self.inp, pl), "5", "in 2 units")

    def test_function_in_no_unit(self):
        pl = self.plan_copy()
        u = next(u for u in pl.units if len(u.members) > 1)
        u.members.pop()
        self.assert_caught(W.check_plan(self.inp, pl), "5", "in 0 units")

    def test_forced_group_split(self):
        pl = self.plan_copy()
        u = next(u for u in pl.units if any(r.startswith("fragment:") for r in u.reasons) and len(u.members) == 3)
        moved = u.members.pop()
        pl.units.append(W.Unit(moved, [moved], [], level=99, n=len(pl.units) + 1))
        self.assert_caught(W.check_plan(self.inp, pl), "5", "is split")

    def test_unit_that_could_be_split(self):
        pl = self.plan_copy()
        a, b = [u for u in pl.units if len(u.members) == 1 and u.level == 0 and not u.reasons][:2]
        pl.units.remove(b)
        a.members += b.members
        for i, u in enumerate(pl.units, 1):
            u.n = i
        self.assert_caught(W.check_plan(self.inp, pl), "5", "falls apart")

    def test_caller_before_callee(self):
        pl = self.plan_copy()
        e = next(e for e in pl.edges if pl.unit_of[e["caller"]] != pl.unit_of[e["callee"]])
        a = next(u for u in pl.units if u.name == pl.unit_of[e["caller"]])
        b = next(u for u in pl.units if u.name == pl.unit_of[e["callee"]])
        a.n, b.n = b.n, a.n
        self.assert_caught(W.check_plan(self.inp, pl), "5", "is not after")

    def test_caller_level_not_above_callee(self):
        pl = self.plan_copy()
        e = next(e for e in pl.edges if pl.unit_of[e["caller"]] != pl.unit_of[e["callee"]])
        a = next(u for u in pl.units if u.name == pl.unit_of[e["caller"]])
        b = next(u for u in pl.units if u.name == pl.unit_of[e["callee"]])
        a.level = b.level
        self.assert_caught(W.check_plan(self.inp, pl), "5", "is not after")

    def test_numbering_gap(self):
        pl = self.plan_copy()
        pl.units[-1].n += 1
        self.assert_caught(W.check_plan(self.inp, pl), "5", "numbered")

    def by_unit_copy(self) -> dict[str, list[dict]]:
        return {k: list(v) for k, v in self.res.by_unit.items()}

    def test_list_missing_a_key(self):
        bu = self.by_unit_copy()
        name = next(n for n, v in bu.items() if v)
        bu[name].pop()
        self.assert_caught(W.check_lists(self.inp, self.res.plan, bu), "6", name)

    def test_list_with_a_key_twice(self):
        bu = self.by_unit_copy()
        name = next(n for n, v in bu.items() if v)
        bu[name].append(bu[name][0])
        self.assert_caught(W.check_lists(self.inp, self.res.plan, bu), "6", "twice")

    def test_list_with_a_key_of_another_unit(self):
        bu = self.by_unit_copy()
        a, b = [n for n, v in bu.items() if v][:2]
        bu[a].append(bu[b][0])
        self.assert_caught(W.check_lists(self.inp, self.res.plan, bu), "6", "not its own")

    def test_list_out_of_order(self):
        bu = self.by_unit_copy()
        name = next(n for n, v in bu.items() if len(v) > 1)
        bu[name][0], bu[name][1] = bu[name][1], bu[name][0]
        self.assert_caught(W.check_lists(self.inp, self.res.plan, bu), "6", "out of order")

    def test_keys_under_no_unit(self):
        bu = self.by_unit_copy()
        bu["nosuch"] = [next(iter(self.res.rows.values()))]
        self.assert_caught(W.check_lists(self.inp, self.res.plan, bu), "6", "not a unit")

    # -- guards ---------------------------------------------------------------------------------

    def test_output_outside_workspace_is_refused(self):
        with self.assertRaises(ValueError):
            W.collect_fresh(W.REPO / "tools" / "worklist" / "no_such_dir")


if __name__ == "__main__":
    unittest.main(verbosity=2)
