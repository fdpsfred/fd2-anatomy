"""Tests for the battle case set: macro.py, endturn.py, cases.py.

    python tools/wgd/test_cases.py [-k Macro|EndTurn|Selection|BlockLists|CaseTable|...]

Needs DOSBox-X, Watcom and LLVM like test_wgd.py for the classes that use the live run
(HeapAndExceptions, Unsampled): the first of them builds the production rebuild afresh and runs a
short case (the CH01 battle-start save, load and two Esc presses) on the original and on the
rebuild into workspace/wgd/test_cases/live/. workspace/wgd/test_cases/ is emptied at the start;
nothing is assumed to exist there.

What the tools produce is checked against data they do not use: the schedule grammar of
keyinj.py, FDFIELD.DAT parsed here, the battle save's own unit positions, the injector's read-key
count, and a brute-force set cover.
"""
from __future__ import annotations

import contextlib
import concurrent.futures
import io
import itertools
import json
import random
import shutil
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import blockcov  # noqa: E402
import cases  # noqa: E402
import dosrun  # noqa: E402
import endturn  # noqa: E402
import keyinj  # noqa: E402
import macro  # noqa: E402
import snapshot as S  # noqa: E402
import srcsize  # noqa: E402
import wgd  # noqa: E402

TEST = REPO / "workspace" / "wgd" / "test_cases"
SAV = REPO / "tests" / "saves" / "battle" / "ch01.sav"
SCHED = "gap=9 rest=100\n+60 esc*6 up enter   # load\n+300 esc +300 esc\n"
CASE = "live"
LIVE = {}


def setUpModule():
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    wgd.WORK = TEST


def live():
    """The short case run once on the original and on the production rebuild (side "rebuild"),
    on first use."""
    if not LIVE:
        with contextlib.redirect_stdout(io.StringIO()):
            exe, mp = cases.build_rebuild()
            sched = TEST / "live.sched"
            sched.write_text(SCHED, encoding="utf-8")
            with concurrent.futures.ThreadPoolExecutor(2) as pool:
                jobs = [pool.submit(wgd.run_side, CASE, "orig", SAV, sched, dosrun.ORIGINAL_EXE,
                                    None, wgd.DEFAULT_CYCLES, True),
                        pool.submit(wgd.run_side, CASE, "rebuild", SAV, sched, exe, mp,
                                    wgd.DEFAULT_CYCLES, True)]
                LIVE["orig"], LIVE["rebuild"] = [j.result() for j in jobs]
        keep = TEST / CASE / "rebuild_exe"     # the copy wgd.run_side ran
        LIVE["exe"], LIVE["map"] = keep / "FD2.EXE", keep / "fd2.map"
    return LIVE


def fdfield():
    return (shared_cache.game_dir() / "FDFIELD.DAT").read_bytes()


def fdfield_entry(index):
    d = fdfield()
    first = struct.unpack_from("<I", d, 6)[0]
    offs = struct.unpack_from("<%dI" % ((first - 6) // 4), d, 6)
    return d[offs[index]:offs[index + 1]]


class Macro(unittest.TestCase):
    ACTION = ("esc enter (?:(?:up|down|left|right) ){0,4}enter "
              "(?:(?:up|down) enter |(?:left|right) enter (?:(?:up|down) ){0,2}enter )"
              "(?:(?:up|down|left|right) ){0,2}enter g\\*40 esc esc")

    def test_structure(self):
        text = macro.generate(7, keys=2000)
        lines = [ln for ln in text.splitlines() if not ln.startswith("#")]
        self.assertEqual(lines[0], "gap=1 rest=500")
        self.assertEqual(lines[1], "+60 esc*6 +36 up +18 enter")
        self.assertEqual(lines[-1], "+500 g")
        for ln in lines[2:-1]:
            delay, *tokens = ln.split()
            keys = []
            for t in tokens:        # a run NAME*K stands for K keys (g*40 stays as written)
                name, _, n = t.partition("*")
                keys += [t] if name == "g" else [name] * int(n or 1)
            with self.subTest(line=ln):
                self.assertEqual(delay, "+500")
                self.assertRegex(" ".join(keys), "^" + self.ACTION + "$")
        s = keyinj.parse(text)
        # actions are added until the load keys and the actions reach 2000 keys
        sizes = [len(keyinj.parse("gap=1 rest=1 " + ln.split(" ", 1)[1]).keys)
                 for ln in lines[2:-1]]
        self.assertEqual(len(s.keys), 8 + sum(sizes) + 1)
        self.assertGreaterEqual(8 + sum(sizes), 2000)
        self.assertLess(8 + sum(sizes[:-1]), 2000)
        # checkpoints: the first key of every action, the closing G, and the end
        starts = [8 + sum(sizes[:i]) for i in range(len(sizes))]
        k = 8 + sum(sizes)
        self.assertEqual(s.checkpoints(), starts + [k, k + 1])

    def test_deterministic_and_seeded(self):
        self.assertEqual(macro.generate(3, keys=500), macro.generate(3, keys=500))
        self.assertNotEqual(macro.generate(3, keys=500), macro.generate(4, keys=500))
        self.assertEqual(len([ln for ln in macro.generate(3, actions=5).splitlines()
                              if ln.startswith("+500 esc")]), 5)
        with self.assertRaises(ValueError):
            macro.generate(3)

    def test_committed_schedules(self):
        for seed in (1, 2):
            p = REPO / "tests" / "wgd" / ("battle_macro_%d.sched" % seed)
            self.assertEqual(p.read_text(encoding="utf-8"), macro.generate(seed, keys=2000))

    def test_compact(self):
        self.assertEqual(macro.compact(["g"] * 3 + ["esc", "esc"]), "g*3 esc esc")
        self.assertEqual(macro.compact(["up", "up", "down"]), "up up down")


class EndTurn(unittest.TestCase):
    def test_map_size_against_fdfield(self):
        for ch in range(1, 31):
            tm = fdfield_entry((ch - 1) * 3)
            w, h = endturn.map_size(ch)
            self.assertEqual((w, h), (tm[0], tm[2]), ch)
            self.assertEqual(len(tm), 4 + w * h * 4, ch)     # resource_info/fdfield.md

    def test_schedule(self):
        w, h = endturn.map_size(5)
        s = keyinj.parse(endturn.generate(5, "se", 3))
        turn = [(500, keyinj.KEYS["down"])] + [(1, keyinj.KEYS["down"])] * (h - 2) \
            + [(1, keyinj.KEYS["right"])] * (w - 1) \
            + [(1, keyinj.KEYS[k]) for k in ("enter", "down", "enter", "enter")] \
            + [(1, keyinj.KEYS["g"])] * endturn.G_RUN
        self.assertEqual(list(s.keys[8:]), turn * 3 + [(500, keyinj.KEYS["g"])])
        n = len(turn)
        self.assertEqual(s.checkpoints(), [8, 8 + n, 8 + 2 * n, 8 + 3 * n, 8 + 3 * n + 1])
        with self.assertRaises(ValueError):
            endturn.generate(5, "up", 3)

    def test_committed_schedules(self):
        table = endturn.read_table()
        self.assertEqual(sorted(table), list(range(1, 31)))
        for ch, (corner, turns) in table.items():
            self.assertEqual(endturn.sched_path(ch).read_text(encoding="utf-8"),
                             endturn.generate(ch, corner, turns), ch)


class HeapAndExceptions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        live()

    def test_heap_size_against_src_mallocs(self):
        """The usable lengths of the battle array, the roster and the consumed flags read from the
        heap equal the lengths of the malloc that src/ allocates them with, on both sides (the
        battle array: the largest of the mallocs src/ assigns to the runtime_char pointer, the
        other being the title attract's)."""
        import re
        # src/ writes these lengths as products of named constants (enum members and #defines
        # of src/include/, e.g. BATTLE_CHAR_CAPACITY * RUNTIME_CHAR_SIZE)
        num = r"(0x[0-9A-Fa-f]+|\d+)"
        consts = {}
        for h in sorted((REPO / "src" / "include").glob("*.h")):
            text = h.read_text(encoding="latin-1")
            for m in re.finditer(r"^\s*(?:#define\s+(\w+)\s+|(\w+)\s*=\s*)%s\b" % num, text,
                                 re.M):
                consts.setdefault(m.group(1) or m.group(2), int(m.group(3), 0))

        def value(expr):
            terms = [t.strip() for t in expr.split("*")]
            out = 1
            for t in terms:
                if not re.fullmatch(num, t) and t not in consts:
                    self.fail("malloc(%s): %r is neither a number nor a constant with an "
                              "explicit value in src/include/" % (expr, t))
                out *= int(t, 0) if re.fullmatch(num, t) else consts[t]
            return out

        pat = re.compile(r"\b%s\s*=\s*\([^)]*\)\s*malloc\(([\w\s*]+)\)\s*;"
                         % S.POINTERS["RUNCHAR"])
        runchar = {value(m.group(1)) for p in sorted((REPO / "src").rglob("*.c"))
                   for m in pat.finditer(p.read_text(encoding="latin-1"))}
        self.assertEqual(len(runchar), 2)
        battle = max(runchar)
        for side, exe, mp in (("orig", dosrun.ORIGINAL_EXE, None),
                              ("rebuild", LIVE["exe"], LIVE["map"])):
            reader = S.reader_for(exe, shared_cache.game_dir() / "FDFIELD.DAT", mp)
            ram = S.guest_ram(TEST / CASE / side / "snap" / "k00008.sav")
            ptr = {k: reader.value(ram, v) for k, v in S.POINTERS.items()}
            self.assertEqual(S.heap_size(ram, ptr["RUNCHAR"]), battle, side)
            self.assertEqual(S.heap_size(ram, ptr["ROSTER"]), srcsize.malloc_len(S.POINTERS["ROSTER"], S.SRC))
            self.assertEqual(S.heap_size(ram, ptr["CONSUMED"]),
                             srcsize.malloc_len(S.POINTERS["CONSUMED"], S.SRC))
            st = wgd.from_json(json.loads((TEST / CASE / side / "checkpoints.json").read_text(
                encoding="utf-8"))["checkpoints"]["8"]["state"])
            self.assertEqual(st[S.RUNCHAR_ALLOC], battle)
            self.assertGreaterEqual(battle, st[S.COUNT] * S.RUNTIME_CHAR_SIZE)
            # a word without the in-use bit is no allocated block
            bad = bytearray(ram)
            bad[ptr["RUNCHAR"] - 4] &= 0xFE
            with self.assertRaises(ValueError):
                S.heap_size(bytes(bad), ptr["RUNCHAR"])

    def test_read_stops_at_the_allocation(self):
        """A runtime_char pointer to a block smaller than the battle count says is read only up to
        the block's usable length."""
        reader = S.reader_for(dosrun.ORIGINAL_EXE, shared_cache.game_dir() / "FDFIELD.DAT")
        ram = bytearray(S.guest_ram(TEST / CASE / "orig" / "snap" / "k00008.sav"))
        ptr = reader.value(bytes(ram), S.POINTERS["RUNCHAR"])
        struct.pack_into("<I", ram, ptr - 4, 0xA4 | 1)
        st = reader.read(bytes(ram))
        self.assertEqual((st[S.RUNCHAR_ALLOC], len(st["RUNCHAR"])), (0xA0, 0xA0))
        self.assertGreater(st[S.COUNT] * S.RUNTIME_CHAR_SIZE, 0xA0)

    def test_exception_records(self):
        rows = wgd.load_exceptions()
        self.assertIn(("RUNCHAR", None, {S.RUNCHAR_ALLOC: 0xA0}, "title-attract-runtime-char.md"),
                      rows)
        d = TEST / "exceptions"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir()
        good = "# x\n\n## 整局差分\n\n| 欄位 | 條件 |\n| --- | --- |\n| ROSTER | `%s=3 %s=0x10` |\n" \
            "\n## 其他\n\n| a | b |\n" % (S.CHAPTER, S.TURN)
        (d / "a.md").write_text(good, encoding="utf-8")
        self.assertEqual(wgd.load_exceptions(d),
                         [("ROSTER", None, {S.CHAPTER: 3, S.TURN: 16}, "a.md")])
        for row in ("| BOGUS | `%s=1` |" % S.CHAPTER, "| ROSTER | `nofield=1` |",
                    "| ROSTER | `%s=` |" % S.CHAPTER, "| ROSTER | |"):
            (d / "a.md").write_text("## 整局差分\n\n| 欄位 | 條件 |\n| --- | --- |\n%s\n" % row,
                                    encoding="utf-8")
            with self.subTest(row=row), self.assertRaises(ValueError):
                wgd.load_exceptions(d)

    def compare_edited(self, name, fn_a, fn_b):
        case = "exc_" + name
        shutil.rmtree(TEST / case, ignore_errors=True)
        for side in ("orig", "rebuild"):
            shutil.copytree(TEST / CASE / side, TEST / case / side)
        for side, fn in (("orig", fn_a), ("rebuild", fn_b)):
            p = TEST / case / side / "checkpoints.json"
            d = json.loads(p.read_text(encoding="utf-8"))
            fn(d["checkpoints"]["9"]["state"])
            p.write_text(json.dumps(d), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = wgd.compare(case, "orig", "rebuild", prune=False)
        return rc, json.loads((TEST / case / "compare_orig_rebuild.json").read_text(
            encoding="utf-8")), out.getvalue()

    def test_exception_applied_only_when_both_sides_meet_it(self):
        def title(fill):
            def fn(st):
                st[S.RUNCHAR_ALLOC] = 0xA0
                st["RUNCHAR"] = (bytes([fill]) * 0xA0).hex()
            return fn
        rc, res, out = self.compare_edited("both", title(1), title(2))
        self.assertEqual(rc, 0, out)
        self.assertEqual(res["excepted"], {"9": {"RUNCHAR": "title-attract-runtime-char.md"}})
        self.assertIn("RUNCHAR excepted (title-attract-runtime-char.md)", out)
        rc, res, _ = self.compare_edited("one", title(1), lambda st: None)
        self.assertEqual(rc, 1)
        self.assertEqual(res["first_inconsistency"]["k"], 9)
        self.assertEqual(res["first_inconsistency"]["fields"][0],
                         "%s %d / %d" % (S.RUNCHAR_ALLOC, 0xA0, 0x1E00))


class Unsampled(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        live()

    def test_checkpoint_gone_past_without_a_snapshot(self):
        """Decode a copy of the live run without the snapshots of checkpoint 9: it was gone past
        (a later snapshot has 10 keys read), so it is 'unsampled' and not judged; without the
        snapshots of checkpoint 10 as well it is 'missing'."""
        src = TEST / CASE / "orig"
        for drop, expect in (({9}, {"8": "settled", "9": "unsampled", "10": "settled"}),
                             ({9, 10}, {"8": "settled", "9": "missing", "10": "missing"})):
            run = TEST / "unsampled" / "orig"
            shutil.rmtree(run.parent, ignore_errors=True)
            (run / "snap").mkdir(parents=True)
            (run / "game").mkdir()
            shutil.copyfile(shared_cache.game_dir() / "FDFIELD.DAT", run / "game" / "FDFIELD.DAT")
            meta = json.loads((src / "run.json").read_text(encoding="utf-8"))
            real = json.loads((src / "checkpoints.json").read_text(encoding="utf-8"))["checkpoints"]
            snaps = []
            for k in (8, 9, 10):
                if k in drop:
                    continue
                # two moments of the settled state, at the real run's first and last tick of it
                for tick in real[str(k)]["ticks"]:
                    name = "%03d.sav" % len(snaps)
                    shutil.copyfile(src / "snap" / ("k%05d.sav" % k), run / "snap" / name)
                    snaps.append({"snap": name, "t": 0, "keys_read": k, "tick": tick,
                                  "last_read_tick": real[str(k)]["window"][0]})
            meta["snapshots"] = snaps
            sched = keyinj.parse(SCHED)
            with contextlib.redirect_stdout(io.StringIO()):
                cps = wgd.decode(run, meta, sched, dosrun.ORIGINAL_EXE, None)
            with self.subTest(drop=drop):
                self.assertEqual({str(k): c["status"] for k, c in cps.items()}, expect)

    def test_capture_order_does_not_matter(self):
        """The slot files are not always copied in the order they were saved, and one can be
        copied twice: decode the live run's snapshots captured newest first, with one moment
        copied again at the end. Every checkpoint settles in the state of the real run, the
        repeat counts once, and last.sav is the latest moment."""
        src = TEST / CASE / "orig"
        real = json.loads((src / "checkpoints.json").read_text(encoding="utf-8"))["checkpoints"]
        run = TEST / "reordered" / "orig"
        shutil.rmtree(run.parent, ignore_errors=True)
        (run / "snap").mkdir(parents=True)
        (run / "game").mkdir()
        shutil.copyfile(shared_cache.game_dir() / "FDFIELD.DAT", run / "game" / "FDFIELD.DAT")
        meta = json.loads((src / "run.json").read_text(encoding="utf-8"))
        moments = [(k, tick) for k in (8, 9, 10) for tick in real[str(k)]["ticks"]]
        order = moments[::-1] + [moments[2]]        # newest first, then k=9's first again
        snaps = []
        for k, tick in order:
            name = "%03d.sav" % len(snaps)
            shutil.copyfile(src / "snap" / ("k%05d.sav" % k), run / "snap" / name)
            snaps.append({"snap": name, "t": 0, "keys_read": k, "tick": tick,
                          "last_read_tick": real[str(k)]["window"][0]})
        meta["snapshots"] = snaps
        with contextlib.redirect_stdout(io.StringIO()):
            cps = wgd.decode(run, meta, keyinj.parse(SCHED), dosrun.ORIGINAL_EXE, None)
        for k in (8, 9, 10):
            self.assertEqual(cps[k]["status"], "settled", k)
            self.assertEqual(cps[k]["state"], real[str(k)]["state"], k)
            self.assertEqual(cps[k]["settled_snaps"], 2, k)
            self.assertEqual(cps[k]["ticks"], real[str(k)]["ticks"], k)
        self.assertEqual(meta["out_of_order"], len(order) - 1)
        self.assertEqual(sum(1 for e in snaps if e.get("duplicate")), 1)
        self.assertEqual((run / "snap" / "last.sav").read_bytes(),
                         (src / "snap" / "k00010.sav").read_bytes())


class Selection(unittest.TestCase):
    def brute(self, targets, cov):
        need = [t for t in targets if any(t in f for _, f in cov.values())]
        best = None
        names = sorted(cov)
        for r in range(len(names) + 1):
            for combo in itertools.combinations(names, r):
                if all(any(t in cov[c][1] for c in combo) for t in need):
                    cost = sum(cov[c][0] for c in combo)
                    if best is None or cost < best:
                        best = cost
        return best

    def test_against_brute_force(self):
        rng = random.Random(11)
        funcs = ["f%d" % i for i in range(14)]
        for trial in range(60):
            cov = {"c%d" % i: (rng.randint(1, 50), frozenset(rng.sample(funcs, rng.randint(1, 6))))
                   for i in range(rng.randint(1, 9))}
            targets = rng.sample(funcs + ["nowhere"], rng.randint(1, 8))
            chosen, uncovered = cases.select(targets, cov)
            with self.subTest(trial=trial):
                self.assertEqual(uncovered, sorted(t for t in set(targets)
                                                   if not any(t in f for _, f in cov.values())))
                self.assertEqual(sum(cov[c][0] for c in chosen), self.brute(targets, cov))
                for t in set(targets) - set(uncovered):
                    self.assertTrue(any(t in cov[c][1] for c in chosen))

    def test_prefers_two_short_cases_over_one_long(self):
        cov = {"long": (100, frozenset("ab")), "a": (30, frozenset("a")),
               "b": (40, frozenset("b"))}
        self.assertEqual(cases.select(["a", "b"], cov), (["a", "b"], []))
        self.assertEqual(cases.select(["a", "b", "zz"], {"long": (60, frozenset("ab")), **{
            k: v for k, v in cov.items() if k != "long"}}), (["long"], ["zz"]))
        self.assertEqual(cases.select(["zz"], cov), ([], ["zz"]))


class BlockLists(unittest.TestCase):
    INFO = {"functions": {"fd2_a": [0x100, 0x104, 0x108, 0x10C], "fd2_b": [0x200, 0x204],
                          "main": [0x300], "fd2_c": [0x400, 0x404]},
            "fingerprints": {"fd2_a": "a" * 64, "fd2_b": "b" * 64, "main": "c" * 64,
                             "fd2_c": "d" * 64}}

    def test_ordinal_runs(self):
        for xs, text in (([0], "0"), ([0, 1, 2, 3, 5, 8, 9], "0-3,5,8-9"), ([3, 1, 2], "1-3")):
            self.assertEqual(cases.ordinal_text(xs), text)
            self.assertEqual(cases.parse_ordinals(text), frozenset(xs))
        for bad in ("3-1", "-1", "a", "", "5-", "1,0", "0-1,1", "0,1", "2-2", "0-2,2-3"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                cases.parse_ordinals(bad)

    def test_round_trip_and_stale_fingerprints(self):
        d = TEST / "blockfiles"
        shutil.rmtree(d, ignore_errors=True)
        case = cases.Case("x", SAV, REPO / "tests" / "wgd" / "battle_macro_1.sched")
        # fd2_b's second block is a shared tail fd2_c also runs: fd2_c is not entered
        blocks = {"hits": [0x100, 0x108, 0x10C, 0x300, 0x204], "functions": ["main", "fd2_a"]}
        cases.write_block_list(case, blocks, self.INFO, 1234, 2015, d)
        text = (d / "x.txt").read_text(encoding="utf-8").splitlines()
        sched = keyinj.parse(case.sched.read_text(encoding="utf-8"))
        self.assertEqual(text[1], "# schedule %s keys 2015" % wgd.digest(sched.payload()))
        self.assertEqual(text[2:], ["# ticks 1234", "fd2_a %s 0,2-3" % ("a" * 64),
                                    "main %s 0" % ("c" * 64)])
        lst = cases.read_block_lists(d)["x"]
        self.assertEqual((lst.ticks, lst.keys), (1234, 2015))
        self.assertEqual(lst.entered(), frozenset(["fd2_a", "main"]))
        self.assertEqual(cases.block_details(lst, self.INFO["fingerprints"]),
                         {"fd2_a": frozenset([0, 2, 3]), "main": frozenset([0])})
        # a function rewritten since (another fingerprint) keeps its entry, not its blocks
        now = dict(self.INFO["fingerprints"], fd2_a="e" * 64)
        self.assertEqual(cases.block_details(lst, now), {"fd2_a": None, "main": frozenset([0])})
        self.assertEqual(cases.block_details(lst, {}), {"fd2_a": None, "main": None})
        self.assertEqual(lst.entered(), frozenset(["fd2_a", "main"]))
        # a function listed as entered whose entry block did not run is refused
        with self.assertRaises(ValueError):
            cases.block_list_lines({"hits": [0x104], "functions": ["fd2_a"]}, self.INFO)
        # a merged result replaces the case's list
        res = TEST / "blockfiles_res"
        shutil.rmtree(res, ignore_errors=True)
        cases.write_result(case, {"hits": [0x300], "functions": ["main"]}, self.INFO, 99, 2015,
                           res)
        self.assertEqual(cases.merge_results(res, d, {"x": case}), ["x"])
        self.assertEqual(cases.read_block_lists(d)["x"].entered(), frozenset(["main"]))

    def test_rename_in_block_lists(self):
        d = TEST / "blockrename"
        shutil.rmtree(d, ignore_errors=True)
        sched = REPO / "tests" / "wgd" / "battle_macro_1.sched"
        x, y = cases.Case("x", SAV, sched), cases.Case("y", SAV, sched)
        cases.write_block_list(x, {"hits": [0x100, 0x300], "functions": ["main", "fd2_a"]},
                               self.INFO, 10, 2015, d)
        cases.write_block_list(y, {"hits": [0x300], "functions": ["main"]}, self.INFO, 10, 2015, d)
        before = (d / "y.txt").read_bytes()
        self.assertEqual(cases.rename_in_block_lists("fd2_a", "fd2_z", d), ["x"])
        lst = cases.read_block_lists(d)["x"]
        self.assertEqual(lst.functions["fd2_z"], ("a" * 64, frozenset([0])))
        self.assertEqual(lst.entered(), frozenset(["fd2_z", "main"]))
        self.assertEqual((lst.ticks, lst.keys), (10, 2015))
        self.assertEqual((d / "y.txt").read_bytes(), before)
        lines = [ln for ln in (d / "x.txt").read_text(encoding="utf-8").splitlines()
                 if not ln.startswith("#")]
        self.assertEqual(lines, sorted(lines))
        with self.assertRaises(ValueError):                  # both names: nothing written
            cases.rename_in_block_lists("main", "fd2_z", d)
        self.assertEqual(cases.read_block_lists(d)["x"].entered(), frozenset(["fd2_z", "main"]))

    def results_of(self, d, table, blocks_by_case):
        """A worktree's results: block lists of the cases in blocks_by_case."""
        for name, blocks in blocks_by_case.items():
            cases.write_result(table[name], blocks, self.INFO, 1000 + len(name), 2015, d)

    def test_merge_writes_only_the_cases_run(self):
        """Two worktrees hand over results one after the other: each merge writes the cases that
        worktree ran and nothing else, so neither overwrites the other's cases (a case a
        worktree ran without a result keeps its list); merged results are consumed."""
        root = TEST / "merge"
        shutil.rmtree(root, ignore_errors=True)
        sched = REPO / "tests" / "wgd" / "battle_macro_1.sched"
        table = {n: cases.Case(n, SAV, sched) for n in ("ca", "cb", "cc", "cd")}
        main = root / "main"
        old = {"hits": [0x300], "functions": ["main"]}
        for n in ("cc", "cd"):
            cases.write_block_list(table[n], old, self.INFO, 77, 2015, main)
        a, b = root / "wt_a", root / "wt_b"
        self.results_of(a, table, {"ca": {"hits": [0x100, 0x104], "functions": ["fd2_a"]}})
        self.results_of(b, table, {"cb": {"hits": [0x200], "functions": ["fd2_b"]},
                                   "cc": {"hits": [0x100, 0x300], "functions": ["fd2_a", "main"]}})
        self.assertEqual(cases.merge_results(a, main, table), ["ca"])
        self.assertEqual(cases.merge_results(b, main, table), ["cb", "cc"])
        lists = cases.read_block_lists(main)
        self.assertEqual(sorted(lists), ["ca", "cb", "cc", "cd"])
        self.assertEqual(lists["ca"].entered(), frozenset(["fd2_a"]))
        self.assertEqual(lists["ca"].functions["fd2_a"][1], frozenset([0, 1]))
        self.assertEqual(lists["cb"].entered(), frozenset(["fd2_b"]))
        self.assertEqual(lists["cc"].entered(), frozenset(["fd2_a", "main"]))
        self.assertEqual(lists["cc"].ticks, 1002)
        self.assertEqual((lists["cd"].ticks, lists["cd"].entered()), (77, frozenset(["main"])))
        # the results were consumed: merging again writes nothing
        self.assertEqual(list(a.iterdir()) + list(b.iterdir()), [])
        self.assertEqual(cases.merge_results(a, main, table), [])
        # a later result of a case replaces the earlier one in the same results directory
        self.results_of(a, table, {"ca": {"hits": [0x100], "functions": ["fd2_a"]}})
        self.results_of(a, table, {"ca": {"hits": [0x200], "functions": ["fd2_b"]}})
        self.assertEqual(sorted(p.name for p in a.iterdir()), ["ca.txt"])
        self.assertEqual(cases.read_block_list(a / "ca.txt").entered(), frozenset(["fd2_b"]))

    def test_merge_refuses_bad_results_before_writing(self):
        """A result of a case not in the table, of another schedule or key count, that does not
        parse, or a file that is no block list is refused, and then nothing at all is written or
        consumed."""
        root = TEST / "merge_bad"
        sched = REPO / "tests" / "wgd" / "battle_macro_1.sched"
        other = REPO / "tests" / "wgd" / "battle_macro_2.sched"
        table = {n: cases.Case(n, SAV, sched) for n in ("ca", "cb")}
        blocks = {"hits": [0x100], "functions": ["fd2_a"]}
        for bad in ("unknown", "schedule", "keys", "garbled", "stray"):
            shutil.rmtree(root, ignore_errors=True)
            res, main = root / "res", root / "main"
            self.results_of(res, table, {"ca": blocks})
            if bad == "unknown":
                cases.write_result(cases.Case("zz", SAV, sched), blocks, self.INFO, 5, 2015, res)
            elif bad == "schedule":
                cases.write_result(cases.Case("cb", SAV, other), blocks, self.INFO, 5, 2047, res)
            elif bad == "keys":
                cases.write_result(table["cb"], blocks, self.INFO, 5, 2014, res)
            elif bad == "garbled":
                (res / "cb.txt").write_text("fd2_a\n", encoding="utf-8")
            else:
                (res / "cb.drop").write_text("x\n", encoding="utf-8")
            before = sorted(p.name for p in res.iterdir())
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                cases.merge_results(res, main, table)
            self.assertFalse(main.exists(), bad)
            self.assertEqual(sorted(p.name for p in res.iterdir()), before, bad)

    def test_stale_fingerprints_still_select(self):
        """Selection reads only whether a case entered a function: a function whose recorded
        fingerprint is not the current build's (block_details None) still makes its case
        chosen."""
        d = TEST / "stalesel"
        shutil.rmtree(d, ignore_errors=True)
        sched = REPO / "tests" / "wgd" / "battle_macro_1.sched"
        table = {n: cases.Case(n, SAV, sched) for n in ("short", "long")}
        cases.write_block_list(table["short"], {"hits": [0x100], "functions": ["fd2_a"]},
                               self.INFO, 10, 2015, d)
        cases.write_block_list(table["long"], {"hits": [0x100, 0x200],
                                               "functions": ["fd2_a", "fd2_b"]},
                               self.INFO, 50, 2015, d)
        lists = cases.read_block_lists(d)
        now = dict(self.INFO["fingerprints"], fd2_a="e" * 64, fd2_b="f" * 64)
        self.assertEqual(cases.block_details(lists["short"], now), {"fd2_a": None})
        self.assertEqual(cases.select_from_lists(["fd2_a"], lists), (["short"], []))
        self.assertEqual(cases.select_from_lists(["fd2_a", "fd2_b", "fd2_zz"], lists),
                         (["long"], ["fd2_zz"]))
        # every case entering a function, also with stale fingerprints, not only the shortest
        self.assertEqual(cases.entering(["fd2_a"], lists), ["long", "short"])
        self.assertEqual(cases.entering(["fd2_b", "fd2_zz"], lists), ["long"])
        self.assertEqual(cases.entering(["fd2_zz"], lists), [])

    def test_select_fixed_on_the_committed_lists(self):
        """`select --fixed F` chooses the FIXED_CASES shortest cases whose committed block list
        enters F (found here from the list files themselves), besides the shortest set of the
        other targets; without --fixed only one case. A function fewer cases enter gets them
        all."""
        lists = cases.read_block_lists()
        fn = "fd2_game_main_loop"
        every = sorted(p.stem for p in (REPO / "tests" / "wgd" / "blocks").glob("*.txt")
                       if any(ln.split(" ")[0] == fn for ln in p.read_text(encoding="utf-8").splitlines()
                              if not ln.startswith("#")))
        self.assertGreater(len(every), cases.FIXED_CASES)
        self.assertEqual(cases.entering([fn], lists), every)

        def ticks(name):
            return int(next(ln for ln in (REPO / "tests" / "wgd" / "blocks" / (name + ".txt"))
                            .read_text(encoding="utf-8").splitlines() if ln.startswith("# ticks ")).split()[2])
        want = sorted(sorted(every, key=lambda c: (ticks(c), c))[:cases.FIXED_CASES])
        self.assertEqual(len(want), cases.FIXED_CASES)
        self.assertEqual(cases.shortest_entering(fn, lists), want)
        self.assertLessEqual(max(map(ticks, want)), min(ticks(c) for c in every if c not in want))
        self.assertEqual(cases.shortest_entering(fn, lists, 3), sorted(sorted(every, key=lambda c: (ticks(c), c))[:3]))
        self.assertEqual(cases.shortest_entering(fn, lists, 10 ** 6), every)
        self.assertEqual(cases.shortest_entering("fd2_no_such_function", lists), [])

        def chosen(argv):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(cases.main(argv), 0)
            line = next(ln for ln in out.getvalue().splitlines() if ln.startswith("cases ("))
            return line.split(": ", 1)[1].split()

        self.assertEqual(len(chosen(["select", fn])), 1)
        self.assertEqual(chosen(["select", "--fixed", fn]),
                         sorted(set(want) | set(cases.select_from_lists([fn], lists)[0])))
        # with other targets: the shortest set for all of them joined with the cases of fn
        short, _ = cases.select_from_lists(["main", fn], lists)
        self.assertEqual(chosen(["select", "main", "--fixed", fn]), sorted(set(want) | set(short)))

    def test_bad_files_refused(self):
        d = TEST / "blockbad"
        good = "# schedule %s keys 9\n# ticks 5\nfd2_a %s 0-1\n" % ("0" * 16, "a" * 64)
        for text in (good.replace("# ticks 5\n", ""), good.replace("# schedule", "# sch"),
                     good.replace(" 0-1", " 1-2"), good.replace("a" * 64, "a" * 63),
                     good + "fd2_a %s 0\n" % ("a" * 64), good.replace(" 0-1", ""),
                     good.replace(" keys 9", " keys"), good.replace("# ticks 5", "# ticks"),
                     good.replace(" 0-1", " 0-1-")):
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir(parents=True)
            (d / "y.txt").write_text(text, encoding="utf-8")
            with self.subTest(text=text), self.assertRaises(ValueError):
                cases.read_block_lists(d)
        shutil.rmtree(d)
        d.mkdir()
        (d / "y.txt").write_text(good, encoding="utf-8")
        self.assertEqual(cases.read_block_lists(d)["y"].functions["fd2_a"][1], frozenset([0, 1]))


class CaseTable(unittest.TestCase):
    def test_battle_cases(self):
        table = cases.read_cases()
        for ch in range(1, 31):
            sav = REPO / "tests" / "saves" / "battle" / ("ch%02d.sav" % ch)
            self.assertEqual(table["ch%02d_end_turn" % ch], cases.Case(
                "ch%02d_end_turn" % ch, sav, endturn.sched_path(ch)))
            for m in (1, 2):
                name = "ch%02d_macro_%d" % (ch, m)
                self.assertEqual(table[name], cases.Case(
                    name, sav, REPO / "tests" / "wgd" / ("battle_macro_%d.sched" % m)))
        for c in table.values():
            self.assertTrue(c.sav.is_file(), c.name)
            keyinj.parse(c.sched.read_text(encoding="utf-8"))

    def test_block_lists_belong_to_cases(self):
        table = cases.read_cases()
        lists = cases.read_block_lists()
        self.assertTrue(lists)
        for name, lst in lists.items():
            self.assertIn(name, table)
            self.assertTrue(lst.functions and all(blockcov.is_game_function(n)
                                                  for n in lst.functions), name)
            head = (cases.BLOCKS / (name + ".txt")).read_text(encoding="utf-8").splitlines()[1]
            sched = keyinj.parse(table[name].sched.read_text(encoding="utf-8"))
            self.assertEqual(head, "# schedule %s keys %d" % (wgd.digest(sched.payload()),
                                                               len(sched.keys)), name)
            self.assertEqual(lst.keys, len(sched.keys), name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
