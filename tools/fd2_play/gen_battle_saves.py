#!/usr/bin/env python3
"""gen_battle_saves.py -- produce one battle-start FD2.SAV per chapter.

Chapters are named by chapter number (CH01..CH30, GLOSSARY.md); the game's
chapter_id (the save's chapter byte) is the chapter number minus 1. File names,
--only, report keys and progress lines use the chapter number; the game-path
logic below works on chapter_id.

Each save is made by the replay build (FD2RP.EXE) playing the real game path,
not by editing bytes:

  CH01           title -> START (NEW GAME) -> prologue -> battlefield
  CH02..CH30     title -> LOAD -> pick the town-save slot holding that chapter
                 -> town menu, or save prompt -> sortie screen -> chapter init
                 -> battlefield

then, on the battlefield at turn 1, the cursor is moved onto an empty tile and
the field menu writes the live-state battle save (Save/Load -> Save -> Yes).
The game itself writes FD2.SAV, so crypt, checksum and every field are the
game's own.

Town saves (one FD2.SAV per four chapters, see tests/saves/_index.md) are the
starting point for CH02..CH30. Which slot holds which chapter is read from
the slot's own chapter byte, never assumed from the file name.

Whether a chapter has a town (town menu) or none (save prompt + deployment
screen; chapters 23-25 and 28-30) is read live from the original
binary's data_fd2_chapter_no_town_flag_table (located through the
symbol's address comment in its src/include/ declaration, read from
fd2_game_files/FD2.LE).

Outputs (workspace/fd2_play/battle_saves/):
  chNN.sav        the battle-start save for chapter number NN
  chNN.keys.txt   every key the replay harness injected (KEYLOG.TXT)
  report.json     per-chapter result, keyed by chapter number

Usage:
  python tools/fd2_play/gen_battle_saves.py [--only 3,7] [--build]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_scenario as gs  # noqa: E402  (crypt / checksum / save offsets)
from expect import LEImage  # noqa: E402  (FD2.LE vaddr -> file offset)

TOWN_DIR = ROOT / "tests" / "saves" / "town"
OUT_DIR = ROOT / "workspace" / "fd2_play" / "battle_saves"
SCEN_DIR = OUT_DIR / "scenarios"
RUN_BASE = ROOT / "workspace" / "fd2_play" / "run"
FD2_LE = shared_cache.game_dir() / "FD2.LE"
INCLUDE = ROOT / "src" / "include"


def header_text():
    """Text of every src/include/*.h; the subsystem headers hold the global declarations."""
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(INCLUDE.glob("*.h")))

# live-state header fields written by the field-menu save
# (fd2_field_menu_status_save_load_quit_dispatch, src/ui_menu/menufld.c)
OFF_TURN = 0x30C3
OFF_UNITS = 0x30C4
OFF_CHAPTER = gs.OFF_CHAPTER
RUNTIME_CHAR_SIZE = 0x50                 # src/include/common.h runtime_char
OFF_CHAR_ID = 0x08                       # runtime_char.char_id
MAX_ATTEMPTS = 3

ENTER = "KEY 1C 0D"
DOWN = "KEY 50"
LEFT = "KEY 4B"
RIGHT = "KEY 4D"
ESC = "KEY 01 1B"
SKIP_INTRO = [ENTER] * 3           # title attract -> main menu (START at top)

# Battlefield save: Enter on an empty tile opens the field command menu with
# the cursor on Save/Load (corner 0); Enter opens Status/Save/Load/Quit;
# Left selects corner 1 = Save (fd2_settings_menu_input_step); Enter asks
# "record the battle?"; Enter answers Yes (cursor 0) and writes FD2.SAV.
SAVE_ON_FIELD = ["TOEMPTY", "CAP", ENTER, ENTER, LEFT, ENTER, ENTER, "CAP"]

# Chapters without a town (category != 0) open with "save to slot 0?"; Yes enters
# fd2_save_current_state_to_slot, whose slot selector repeats until Esc, so
# the prompt is cancelled with Esc and the deployment screen follows.
#
# Deployment screen (fd2_run_recruitment_or_branch_screen): Enter-spam from
# UNTILMAIN selects members left to right. A chapter whose required member
# lies outside that run refuses and returns to the town; the replay harness
# logs the refusal's parameter (required char_id + 1) to PARAM.TXT, and the
# next attempt starts the run at that member (deploy_start).
#
# Town menu of the other chapters: Left steps the cursor 0 -> 1 -> 2 (exit to
# battle). The first key after the town fades in is discarded by the game's
# own fd2_clear_keyboard_buffer after the fade, hence three presses.
TOWN_TO_EXIT = [LEFT] * 3


def chapter_category_table():
    """30-byte per-chapter no-town flag table read from the original binary."""
    m = re.search(r"data_fd2_chapter_no_town_flag_table\b[^\n]*?/\*\s*(0x[0-9A-Fa-f]+)",
                  header_text())
    if not m:
        raise SystemExit("category table address not found in src/include/")
    return list(LEImage(FD2_LE).read(int(m.group(1), 16), 30))


def town_index():
    """chapter_id -> (town save path, slot index), from each slot's chapter byte."""
    idx = {}
    for f in sorted(TOWN_DIR.glob("*.sav")):
        plain = gs.crypt(f.read_bytes())
        if int.from_bytes(plain[gs.OFF_CKSUM:gs.OFF_CKSUM + 4], "little") != gs.checksum(plain):
            raise SystemExit("bad checksum: %s" % f)
        for slot in range(4):
            ch = plain[gs.OFF_SLOTS + slot * gs.SLOT_SIZE + gs.SLOT_CHAPTER]
            if ch != 0xFF and ch not in idx:
                idx[ch] = (f, slot)
    return idx


def slot_roster(sav, slot):
    """char_id (runtime_char +0x08) of each member in a town-save slot."""
    plain = gs.crypt(sav.read_bytes())
    base = gs.OFF_SLOTS + slot * gs.SLOT_SIZE
    count = plain[base + gs.SLOT_CHAPTER + 1]
    return [plain[base + i * RUNTIME_CHAR_SIZE + OFF_CHAR_ID] for i in range(count)]


def deploy_start(roster, required):
    """Grid position where Enter-spam must start on the deployment screen so
    that the contiguous run it selects covers every required member.

    The grid lists roster[1..] (grid i = roster[i + 1]); Enter toggles the
    member under the cursor and steps right, wrapping, and the screen commits
    as soon as the quota is reached -- so selection is the cyclic window of
    quota members starting at the cursor. With several required members the
    start is the one leaving the shortest cyclic span to the others."""
    n = len(roster) - 1
    pos = sorted(roster.index(c) - 1 for c in required)
    best = None
    for start in pos:
        span = max((q - start) % n for q in pos)
        if best is None or span < best[0]:
            best = (span, start)
    return best[1]


def chapter_no(chapter_id):
    """Chapter number (1..30) of a chapter_id (0..29)."""
    return chapter_id + 1


def chapter_label(chapter_id):
    """Chapter number label (CHnn) of a chapter_id."""
    return "CH%02d" % chapter_no(chapter_id)


def script_for(ch, category, slot, roster, required):
    rights = []
    if required:
        rights = [RIGHT] * deploy_start(roster, required)
    if ch == 0:
        body = SKIP_INTRO + [ENTER, "UNTILMAIN"]        # START = NEW GAME
    else:
        body = SKIP_INTRO + [DOWN, ENTER] + [DOWN] * slot + [ENTER]
        if category[ch] == 0:
            body += TOWN_TO_EXIT
            if required:
                body += [ENTER, ENTER]       # exit -> "set out?" -> Yes
        else:
            body += [ESC]                    # "save to slot?" -> cancel
        body += rights + ["UNTILMAIN"]
    return body + ["CAP"] + SAVE_ON_FIELD + ["END"]


def decode_live(path):
    plain = gs.crypt(path.read_bytes())
    ok = int.from_bytes(plain[gs.OFF_CKSUM:gs.OFF_CKSUM + 4], "little") == gs.checksum(plain)
    return ok, plain[OFF_CHAPTER], plain[OFF_TURN], plain[OFF_UNITS]


def run_chapter(ch, category, sav, slot, roster, required, timeout):
    scen = {"_desc": "battle-start save for %s" % chapter_label(ch),
            "script": script_for(ch, category, slot, roster, required)}
    if sav is not None:
        scen["sav"] = str(sav.relative_to(ROOT)).replace("\\", "/")
    sp = SCEN_DIR / ("bs_ch%02d.json" % chapter_no(ch))
    sp.write_text(json.dumps(scen, indent=1), encoding="utf-8")

    r = subprocess.run([sys.executable, str(ROOT / "tools/fd2_play/run_play.py"),
                        "--scenario", str(sp), "--timeout", str(timeout)],
                       capture_output=True, text=True)
    run_dir = RUN_BASE / sp.stem
    try:
        run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        run = {"failure_mode": "no run.json", "stderr": r.stderr[-2000:]}
    entry = {"source": scen.get("sav", "NEW GAME"), "slot": slot,
             "category": category[ch], "required_char_ids": list(required),
             "run": run.get("failure_mode"), "script_fail": run.get("script_fail"),
             "elapsed_sec": run.get("elapsed_sec"), "ok": False}
    out_sav = run_dir / "FD2.SAV"
    if run.get("failure_mode") == "completed" and out_sav.is_file():
        ok, live_ch, turn, units = decode_live(out_sav)
        entry.update(checksum_ok=ok, live_chapter=live_ch, turn=turn, units=units)
        entry["ok"] = ok and live_ch == ch and turn == 1
        if entry["ok"]:
            shutil.copyfile(out_sav, OUT_DIR / ("ch%02d.sav" % chapter_no(ch)))
            shutil.copyfile(run_dir / "KEYLOG.TXT", OUT_DIR / ("ch%02d.keys.txt" % chapter_no(ch)))
    elif run.get("script_fail") and (run_dir / "PARAM.TXT").is_file():
        # a refused deployment: the last logged dialog parameter that names a
        # roster member is that member's char_id + 1
        vals = [int(l.split()[1], 16) for l in
                (run_dir / "PARAM.TXT").read_text(encoding="latin-1").splitlines()
                if l.strip()]
        named = [v - 1 for v in vals if v >= 1 and (v - 1) in roster]
        if named:
            entry["refused_char_id"] = named[-1]
    return entry


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="comma list of chapter numbers (1..30)")
    ap.add_argument("--build", action="store_true", help="rebuild FD2RP.EXE first")
    ap.add_argument("--timeout", type=int, default=600)
    args = ap.parse_args()

    if args.build:
        subprocess.check_call([sys.executable, str(ROOT / "tools/fd2_play/build_replay.py")])
    category = chapter_category_table()
    towns = town_index()
    numbers = [int(c) for c in args.only.split(",")] if args.only else list(range(1, 31))
    if any(not 1 <= n <= 30 for n in numbers):
        raise SystemExit("--only takes chapter numbers 1..30: %s" % args.only)
    chapters = [n - 1 for n in numbers]          # chapter_id
    SCEN_DIR.mkdir(parents=True, exist_ok=True)
    report_path = OUT_DIR / "report.json"
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.is_file() else {}

    for n, ch in enumerate(chapters, 1):
        if ch == 0:
            sav, slot, roster = None, 0, []
        elif ch in towns:
            sav, slot = towns[ch]
            roster = slot_roster(sav, slot)
        else:
            raise SystemExit("no town save holds %s" % chapter_label(ch))
        required = []
        for attempt in range(1, MAX_ATTEMPTS + 1):
            entry = run_chapter(ch, category, sav, slot, roster, required, args.timeout)
            entry["attempt"] = attempt
            if entry["ok"] or not entry.get("refused_char_id"):
                break
            if entry["refused_char_id"] in required:
                break                        # same refusal again: give up
            required = required + [entry["refused_char_id"]]
        report[str(chapter_no(ch))] = entry
        report_path.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
        print("[%d/%d] %s %s run=%s units=%s turn=%s required=%s attempt=%d%s" % (
            n, len(chapters), chapter_label(ch), "OK  " if entry["ok"] else "FAIL", entry["run"],
            entry.get("units"), entry.get("turn"),
            ["0x%02X" % c for c in entry["required_char_ids"]], entry["attempt"],
            (" (%s)" % entry["script_fail"]) if entry.get("script_fail") else ""), flush=True)

    bad = [chapter_label(c) for c in chapters if not report[str(chapter_no(c))]["ok"]]
    print("done: %d/%d ok%s" % (len(chapters) - len(bad), len(chapters),
                                 (", failed: %s" % bad) if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
