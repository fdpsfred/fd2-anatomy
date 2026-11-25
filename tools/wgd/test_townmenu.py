"""Tests for the town-menu macro and the derived dead-member save: townmenu.py, deadsave.py, the
town-menu rows of tests/wgd/cases.tsv and tests/wgd/town_menu/.

    python tools/wgd/test_townmenu.py

Needs DOSBox-X, Watcom and LLVM like test_wgd.py. Every run builds the rebuild (build_fd2.py
--map), then into an emptied workspace/wgd/test_townmenu/ runs ch02_town_menu (a plain town save)
and ch07_town_menu (the derived save with two dead members) on the original and on the rebuild;
nothing is assumed to exist there. About three minutes.

The schedules are checked by replaying their keys through a place-menu and service-menu model
written here from src/field/chtrans.c and src/ui_menu/chintro.c, not through townmenu.py's own
planner; the hotkeys against the metadata table's initializer in src/table/chtab3.c; the slots
against each town-save slot decoded here; the derived save byte by byte against the real save;
the CH07 run against the derived save's roster (the dead revived, members promoted).
"""
from __future__ import annotations

import concurrent.futures
import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import cases  # noqa: E402
import deadsave  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402
import snapshot as S  # noqa: E402
import townmenu  # noqa: E402
import wgd  # noqa: E402

sys.path.insert(0, str(REPO / "tools" / "fd2_play"))
import gen_scenario as gs  # noqa: E402

TEST = REPO / "workspace" / "wgd" / "test_townmenu"
LIVE_CASES = ("ch02_town_menu", "ch07_town_menu")
TOWN_SAVES = REPO / "tests" / "saves" / "town"
# runtime_char offsets (src/include/common.h): flags, char_id, level, hp_current, hp_max
FLAGS, CHAR_ID, LEVEL, HP, HP_MAX = 0x05, 0x08, 0x21, 0x40, 0x42
GOLD = "data_fd2_shared_party_total_gold"
MENU_COUNT = "data_fd2_shared_menu_party_member_count"
LIVE = {}


def setUpModule():
    shutil.rmtree(TEST, ignore_errors=True)
    TEST.mkdir(parents=True)
    wgd.WORK = TEST
    r = subprocess.run([sys.executable, str(REPO / "tools" / "fd2_build" / "build_fd2.py"),
                        "--map"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]
    table = cases.read_cases()
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            jobs = []
            for name in LIVE_CASES:
                c = table[name]
                sav = c.save_for_run(TEST)
                LIVE[name + ":sav"] = sav
                for tag, exe, mp in (("orig", dosrun.ORIGINAL_EXE, None),
                                     ("rebuild", wgd.BUILD / "FD2.EXE", wgd.BUILD / "fd2.map")):
                    jobs.append(pool.submit(wgd.run_side, name, tag, sav, c.sched, exe, mp,
                                            wgd.DEFAULT_CYCLES, True))
            for j in jobs:
                j.result()
        for name in LIVE_CASES:
            LIVE[name] = wgd.compare(name, "orig", "rebuild", prune=False)
    LIVE["out"] = out.getvalue()


# --- independent readings of the files ----------------------------------------------------------

def slot_chapters() -> dict:
    """chapter number -> (town save, slot), from each slot's chapter byte, first holder wins."""
    out = {}
    for f in sorted(TOWN_SAVES.glob("*.sav")):
        plain = gs.crypt(f.read_bytes())
        for slot in range(4):
            ch = plain[gs.OFF_SLOTS + slot * gs.SLOT_SIZE + gs.SLOT_CHAPTER]
            if ch != 0xFF:
                out.setdefault(ch + 1, (f, slot))
    return out


def metadata_from_src() -> list[bytes]:
    """The chapter intro metadata table's entries from its initializer in src/table/chtab3.c."""
    text = (REPO / "src" / "table" / "chtab3.c").read_text(encoding="utf-8")
    m = re.search(r"data_fd2_chapter_intro_metadata_table\[(\d+)\] = \{(.*?)\};", text, re.S)
    entries = int(m.group(1))
    stride = int(re.search(r"ASSERT_SIZE\(chapter_intro_metadata_entry, (\d+)\)",
                           (REPO / "src" / "include" / "table.h").read_text(encoding="utf-8")).group(1))
    body = re.sub(r"/\*.*?\*/", "", m.group(2), flags=re.S)
    data = bytes(int(x, 16) for x in re.findall(r"0x([0-9a-fA-F]{2})", body))
    assert len(data) == entries * stride
    return [data[i * stride:(i + 1) * stride] for i in range(entries)]


def key_names(sched: keyinj.Schedule) -> list[str]:
    rev = {w: n for n, w in keyinj.KEYS.items()}
    return [rev.get(w, "sc_%02x" % (w >> 8)) for _, w in sched.keys]


# --- the model ------------------------------------------------------------------------------------

def replay(sched: keyinj.Schedule, slot: int, hotkey: tuple) -> list[tuple]:
    """Replay the keys after the town-slot load through the town's input rules and return
    (place, service, random keys) per action; fail on anything the model does not allow."""
    names = key_names(sched)
    load = ["esc"] * 6 + ["down", "enter"] + ["down"] * slot + ["enter"]
    assert names[:len(load)] == load, names[:len(load)]
    cps = sched.checkpoints()
    assert cps[0] == len(load), (cps[0], len(load))
    assert names[cps[-2]:] == ["esc"], "the macro ends with a rest and one Esc"
    cursor, out = 0, []
    for a, b in zip(cps, cps[1:-1]):
        keys = names[a:b]
        i = 0
        while keys[i] != "enter":                 # the place menu (fd2_chapter_transition_menu)
            if keys[i] == "left":
                cursor = 0 if cursor + 1 > 4 else cursor + 1
            elif keys[i].startswith("sc_"):
                assert int(keys[i][3:], 16) == hotkey[1] and cursor == hotkey[0], keys[i]
                cursor = 5
            else:
                raise AssertionError("key %r on the place menu" % keys[i])
            i += 1
        assert cursor != 2, "Enter on the exit"
        place = cursor
        i += 1
        service = 0                               # the four-way menu starts at 0
        while keys[i] != "enter":
            assert keys[i] == "right", keys[i]
            service += 1
            i += 1
        assert service < 4
        rand = keys[i + 1:]
        assert rand[-townmenu.ESC:] == ["esc"] * townmenu.ESC, rand
        rand = rand[:-townmenu.ESC]
        out.append((place, service, rand))
    return out


class Schedules(unittest.TestCase):
    def test_story_chapters_and_hotkeys(self):
        holders = slot_chapters()
        src = metadata_from_src()
        cats = townmenu.gbs.chapter_category_table()
        expect = [ch for ch in range(2, len(cats) + 1) if cats[ch - 1] == 0 and ch in holders]
        self.assertEqual(townmenu.chapters(), expect)
        self.assertEqual(len(expect), 23)
        for ch in expect:
            t = townmenu.town_for(ch)
            self.assertEqual((t.save, t.slot), holders[ch], ch)
            self.assertEqual(t.hotkey, (src[ch - 2][1], src[ch - 2][2]), ch)

    def test_refusals(self):
        with self.assertRaises(ValueError):
            townmenu.town_for(1)                  # the new game, no town save
        cats = townmenu.gbs.chapter_category_table()
        battle = [ch for ch in range(2, len(cats) + 1) if cats[ch - 1] != 0]
        self.assertTrue(battle)
        for ch in battle:
            with self.assertRaises(ValueError, msg=ch):
                townmenu.town_for(ch)
        for scan in townmenu.PLACE_MENU_SCANS:
            with mock.patch.object(townmenu, "hotkey", return_value=(0, scan)):
                with self.assertRaises(ValueError, msg=scan):
                    townmenu.town_for(2)
        with mock.patch.object(townmenu, "hotkey", return_value=(5, 0x54)):
            with self.assertRaises(ValueError):
                townmenu.town_for(2)

    def test_every_chapter_follows_the_model(self):
        for ch in townmenu.chapters():
            with self.subTest(chapter=ch):
                t = townmenu.town_for(ch)
                text = townmenu.generate(t)
                sched = keyinj.parse(text)
                self.assertEqual((sched.gap, sched.rest), (1, 500))
                acts = replay(sched, t.slot, t.hotkey)
                visited = sorted((p, s) for p, s, _ in acts)
                expect = sorted([(0, 0), (0, 1)] + [(p, s) for p in (1, 3, 4)
                                                    + ((5,) if t.hotkey[1] else ())
                                                    for s in range(4)])
                self.assertEqual(visited, expect)
                for place, _, rand in acts:
                    self.assertEqual(len(rand), townmenu.LENGTH)
                    allowed = {"up", "down", "enter"} | (set() if place == 0 else {"left", "right"})
                    self.assertTrue(set(rand) <= allowed, (place, rand))
                    run = 0
                    for k in rand:
                        run = 0 if k == "enter" else run + 1
                        self.assertLessEqual(run, townmenu.MAX_RUN)
                # delays: the load's own, a rest before each action and the closing Esc, else 1
                n_load = townmenu.load_len(t)
                cps = set(sched.checkpoints()[:-1])
                for k, (delay, _) in enumerate(sched.keys[n_load:], n_load):
                    self.assertEqual(delay, 500 if k in cps else 1, k)
                self.assertEqual(len(sched.checkpoints()), len(acts) + 2)

    def test_model_rejects_broken_schedules(self):
        t = townmenu.town_for(4)                  # hotkey on cursor 2, the exit
        good = townmenu.generate(t)
        hk = "sc_%02x" % t.hotkey[1]
        old = townmenu.ESC
        try:
            townmenu.ESC = 7
            short_esc = townmenu.generate(t)
        finally:
            townmenu.ESC = old
        # Left in the four-way menu: on an action line the first "enter right" follows the
        # place's Enter, so it is the service selection
        line = next(ln for ln in good.splitlines() if ln.endswith("service 2"))
        left_in_menu = good.replace(line, line.replace("enter right", "enter left", 1))
        broken = [good.replace(hk, "left " + hk, 1),                  # hotkey off its cursor
                  good.replace("left left enter", "left left left enter", 1),
                  short_esc,
                  left_in_menu,
                  good.replace("+500 esc\n", "+500 esc enter\n")]     # not ending on one Esc
        for i, text in enumerate(broken):
            self.assertNotEqual(text, good, i)
            with self.assertRaises(AssertionError, msg=i):
                acts = townmenu.actions(t, townmenu.SEED)
                got = replay(keyinj.parse(text), t.slot, t.hotkey)
                # a schedule the model accepts must still visit the same pairs
                self.assertEqual(sorted((p, s) for p, s, _ in got),
                                 sorted((p, s) for p, s, _ in acts))

    def test_seeds(self):
        t = townmenu.town_for(7)
        self.assertEqual(townmenu.generate(t, 3), townmenu.generate(t, 3))
        self.assertNotEqual(townmenu.generate(t, 1), townmenu.generate(t, 2))

    def test_committed_schedules_and_cases(self):
        table = cases.read_cases()
        names = [n for n in table if n.endswith("_town_menu")]
        self.assertEqual(names, ["ch%02d_town_menu" % ch for ch in townmenu.chapters()])
        for ch in townmenu.chapters():
            t = townmenu.town_for(ch)
            self.assertEqual(townmenu.sched_path(ch).read_text(encoding="utf-8"),
                             townmenu.generate(t), ch)
            c = table["ch%02d_town_menu" % ch]
            self.assertEqual((c.sav, c.sched), (t.save, townmenu.sched_path(ch)), ch)
            if ch == 7:
                self.assertEqual(c.dead, deadsave.Dead(t.save, t.slot, (3, 8)))
            else:
                self.assertIsNone(c.dead, ch)
        self.assertEqual(sorted(p.name for p in townmenu.OUT_DIR.glob("*.sched")),
                         ["ch%02d.sched" % ch for ch in townmenu.chapters()])


class DeadSave(unittest.TestCase):
    SAV = TOWN_SAVES / "ch06-09.sav"

    def test_parse(self):
        self.assertIsNone(deadsave.parse("tests/saves/town/ch06-09.sav"))
        d = deadsave.parse("tests/saves/town/ch06-09.sav#dead=1:3,8")
        self.assertEqual(d, deadsave.Dead(self.SAV, 1, (3, 8)))
        self.assertEqual(d.cell(), "tests/saves/town/ch06-09.sav#dead=1:3,8")
        for bad in ("x.sav#dead=1", "x.sav#dead=1:", "x.sav#dead=:3", "x.sav#kill=1:3",
                    "x.sav#dead=1:3,3", "x.sav#dead=1:3;8", "#dead=1:3"):
            with self.assertRaises(ValueError, msg=bad):
                deadsave.parse(bad)

    def test_derive(self):
        before = gs.crypt(self.SAV.read_bytes())
        out = deadsave.derive(deadsave.Dead(self.SAV, 1, (3, 8)))
        self.assertTrue(gs.validate(out)[0])
        after = gs.crypt(out)
        base = gs.OFF_SLOTS + gs.SLOT_SIZE
        changed = set()
        for i in (3, 8):
            m = base + i * 0x50
            self.assertNotEqual(before[m + CHAR_ID], 0)
            self.assertEqual(after[m + FLAGS], 1)
            self.assertEqual(after[m + HP:m + HP + 2], b"\0\0")
            changed |= {m + FLAGS, m + HP, m + HP + 1}
        changed |= set(range(gs.OFF_CKSUM, gs.OFF_CKSUM + 4))
        for o in range(len(before)):
            if o not in changed:
                self.assertEqual(before[o], after[o], hex(o))

    def test_refusals(self):
        plain = gs.crypt(self.SAV.read_bytes())
        base = gs.OFF_SLOTS + gs.SLOT_SIZE
        count = plain[base + gs.SLOT_CHAPTER + 1]
        hero = [i for i in range(count) if plain[base + i * 0x50 + CHAR_ID] == 0]
        self.assertEqual(hero, [0])
        for members in ((0,), (count,), (3, count + 2)):
            with self.assertRaises(ValueError, msg=members):
                deadsave.derive(deadsave.Dead(self.SAV, 1, members))
        with self.assertRaises(ValueError):
            deadsave.derive(deadsave.Dead(self.SAV, 4, (3,)))

    def test_case_writes_into_the_work_dir(self):
        c = cases.read_cases()["ch07_town_menu"]
        with tempfile.TemporaryDirectory() as d:
            p = c.save_for_run(Path(d))
            self.assertEqual(p, Path(d) / "ch07_town_menu" / "derived.sav")
            self.assertEqual(p.read_bytes(), deadsave.derive(c.dead))
        plain = cases.read_cases()["ch02_town_menu"]
        self.assertEqual(plain.save_for_run(Path("unused")), plain.sav)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "OUT.SAV"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(deadsave.main(["tests/saves/town/ch06-09.sav#dead=1:3,8",
                                                "-o", str(out)]), 0)
            self.assertEqual(out.read_bytes(), deadsave.derive(deadsave.Dead(self.SAV, 1, (3, 8))))


class Live(unittest.TestCase):
    def check_case(self, name: str):
        self.assertEqual(LIVE[name], 0, LIVE["out"])
        c = cases.read_cases()[name]
        ch = int(name[2:4])
        d = TEST / name
        res = json.loads((d / "compare_orig_rebuild.json").read_text(encoding="utf-8"))
        sched = keyinj.parse(c.sched.read_text(encoding="utf-8"))
        for tag in ("orig", "rebuild"):
            run = json.loads((d / tag / "run.json").read_text(encoding="utf-8"))
            self.assertEqual((run["ended"], run["keylog"]["keys_read"]), ("done", len(sched.keys)))
            self.assertFalse((d / tag / "game").exists())
        cps = json.loads((d / "orig" / "checkpoints.json").read_text(
            encoding="utf-8"))["checkpoints"]
        self.assertEqual(sorted(int(k) for k in cps), sched.checkpoints())
        self.assertEqual(res["judged"], len(cps))
        states = {}
        for k in sched.checkpoints():
            st = wgd.from_json(cps[str(k)]["state"])
            # every checkpoint is the place menu: runtime_char pointer 0, play-active 0
            self.assertEqual((st[S.RUNCHAR_ALLOC], st[S.CHAPTER], st[S.ACTIVE]), (0, ch - 1, 0), k)
            self.assertEqual(res["excepted"][str(k)], {"CONSUMED": "town-consumed-flags.md"})
            states[k] = st
        return [states[k] for k in sched.checkpoints()]

    def test_ch02(self):
        states = self.check_case("ch02_town_menu")
        self.assertGreater(len({st[GOLD] for st in states}), 1, "the shops moved no gold")

    def test_ch07_revives_and_promotes(self):
        states = self.check_case("ch07_town_menu")
        plain = gs.crypt(LIVE["ch07_town_menu:sav"].read_bytes())
        base = gs.OFF_SLOTS + gs.SLOT_SIZE
        count = plain[base + gs.SLOT_CHAPTER + 1]
        first, last = states[0], states[-1]
        self.assertEqual(first[MENU_COUNT], count)
        self.assertEqual(first["ROSTER"][:count * 0x50], plain[base:base + count * 0x50])
        roster = last["ROSTER"]
        for i in range(count):
            self.assertEqual(roster[i * 0x50 + CHAR_ID], plain[base + i * 0x50 + CHAR_ID], i)
        for i in (3, 8):
            m = i * 0x50
            self.assertEqual(roster[m + FLAGS] & 1, 0, "member %d not revived" % i)
            self.assertEqual(roster[m + HP:m + HP + 2], roster[m + HP_MAX:m + HP_MAX + 2], i)
        promoted = [i for i in range(count)
                    if roster[i * 0x50 + LEVEL] == 1 and plain[base + i * 0x50 + LEVEL] >= 0x14]
        self.assertTrue(promoted, "no member was promoted")
        self.assertNotEqual(first[GOLD], last[GOLD])
        LIVE["promoted"] = promoted


if __name__ == "__main__":
    unittest.main(verbosity=2)
