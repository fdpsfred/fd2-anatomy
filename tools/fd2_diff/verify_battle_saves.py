#!/usr/bin/env python3
"""verify_battle_saves.py -- load each battle-start save in BOTH the original
FD2.EXE and the rebuild, and compare the loaded state.

Per chapter save (tests/saves/battle/chNN.sav, NN = chapter number CH01..CH30;
the game's chapter_id is NN - 1):

  rebuild   replay build: title -> 3rd menu entry (load the battle save)
            -> UNTILMAIN -> CAP (ST header + runtime_char) + DUMPMEM
  original  run_original.py: the key injector types Esc x6 (skip the intro),
            Up (START wraps to the 3rd entry), Enter; periodic save-state
            snapshots; the last snapshot is read with extract_state.py
            (DGROUP globals + heap blocks)

Checks:
  header   the 14 ST header globals except rng_seed (the replay build pins the
           RNG warm-up; the original warms it with rand()) and 'reserved'
  blocks   TILEEVT / ROSTER / RUNCHAR / CONSUMED / TILEMAP byte-identical
  save     the original's TILEEVT/ROSTER/RUNCHAR/CONSUMED equal the save file's
           own bytes (independent check of the pointer translation)
  settled  the last two original snapshots agree on header + blocks
  name     the chapter_id the original loaded equals the file's chapter number - 1
  screen   differing pixel count, reported only: the original is snapshotted
           mid idle animation (palette-cycled tiles, unit idle frames, cursor
           blink), so the two frames are not expected to be identical; a
           side-by-side PNG is written for inspection

Outputs: workspace/fd2_diff/battle_saves/{report.json, chNN_screen.png}

Usage:
  python tools/fd2_diff/verify_battle_saves.py [--only 1,8] [--dir tests/saves/battle]
  (--only takes chapter numbers)
"""
import argparse
import json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "tools" / "fd2_play"))
import extract_state as es   # noqa: E402
import run_original as ro    # noqa: E402
import snapshot              # noqa: E402  (tools/wgd, path set by run_original)
import gen_scenario as gs    # noqa: E402

OUT = ROOT / "workspace" / "fd2_diff" / "battle_saves"
PLAY_RUN = ROOT / "workspace" / "fd2_play" / "run"
ORIG_RUN = ROOT / "workspace" / "fd2_diff" / "run"
HDR_NAMES = [h[0] for h in es.HDR]
HDR_SKIP = {"shared_rng_seed", "reserved"}
# save-file location of each block the load copies verbatim (save_format.md)
SAVE_SPANS = {"TILEEVT": (0x0000, 0x8A3), "ROSTER": (0x08A3, 0xA00),
              "RUNCHAR": (0x12A3, None), "CONSUMED": (0x30A3, 0x20)}
OFF_UNITS = 0x30C4

# Esc skips the intro wherever it is read (the title menu ignores the rest), Up wraps the
# cursor from START to the third entry, Enter loads (tools/wgd/keyinj.py schedule syntax)
ORIG_SCHED = "gap=9 rest=100 +60 esc*6 up enter"


def run_rebuild(chapter_no, sav):
    scen = {"_desc": "load battle-start save ch%02d" % chapter_no, "sav": str(sav),
            "script": ["KEY 1C 0D"] * 3 + ["KEY 50", "KEY 50", "KEY 1C 0D",
                       "UNTILMAIN", "CAP", "DUMPMEM", "END"]}
    sp = OUT / ("load_ch%02d.json" % chapter_no)
    sp.write_text(json.dumps(scen, indent=1), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "tools/fd2_play/run_play.py"),
                    "--scenario", str(sp), "--timeout", "300"],
                   capture_output=True, text=True)
    rd = PLAY_RUN / sp.stem
    run = json.loads((rd / "run.json").read_text(encoding="utf-8"))
    if run.get("failure_mode") != "completed":
        return None, run.get("failure_mode")
    st = (rd / "ST00.BIN").read_bytes()
    # each word read with the signedness its global is declared with, as the original's side
    hdr = [int.from_bytes(st[i * 4:i * 4 + 4], "little", signed=es.HDR[i][3]) for i in range(16)]
    return {"hdr": hdr, "blocks": es.read_mem_bin(rd / "MEM.BIN"),
            "fb": (rd / "FB00.BIN").read_bytes()}, "completed"


def read_original(snap):
    mem = zipfile.ZipFile(snap).read("Memory")
    dbase, vals = es.extract(snap)
    return {"hdr": [v for _, v in vals], "blocks": es.heap_blocks(mem, dbase),
            "fb": snapshot.screen(snap)}


def run_orig(chapter_no, sav):
    out = "verify_ch%02d" % chapter_no
    ro.run(sav, out, ORIG_SCHED)
    return pick_snapshots(ORIG_RUN / out)


def pick_snapshots(run_dir):
    """The last snapshot and the latest earlier one at another emulated moment,
    both taken after every key was read (two copies of one moment can carry
    the same BIOS tick)."""
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    snaps = [s for s in run["snapshots"]
             if "error" not in s and "screen_error" not in s and s["keys_read"] == run["keys"]]
    if not snaps:
        return None, None
    last = snaps[-1]
    earlier = [s for s in snaps if s["tick"] < last["tick"]]
    if not earlier:
        return None, None
    return (read_original(run_dir / "snap" / last["snap"]),
            read_original(run_dir / "snap" / earlier[-1]["snap"]))


def save_side_by_side(a, b, path):
    rows = b"".join(a[y * 320:(y + 1) * 320] + b[y * 320:(y + 1) * 320] for y in range(200))
    snapshot.write_png(rows, 640, 200, path)


def verify(chapter_no, sav):
    full = sav.resolve()
    res = {"save": (full.relative_to(ROOT) if full.is_relative_to(ROOT) else full).as_posix()}
    rb, mode = run_rebuild(chapter_no, sav)
    if rb is None:
        res.update(ok=False, rebuild=mode)
        return res
    og, og_prev = run_orig(chapter_no, sav)
    if og is None:
        res.update(ok=False, original="no snapshots")
        return res
    plain = gs.crypt(sav.read_bytes())

    hdr_diff = {n: [og["hdr"][i], rb["hdr"][i]] for i, n in enumerate(HDR_NAMES)
                if n not in HDR_SKIP and og["hdr"][i] != rb["hdr"][i]}
    blk_diff = {k: sum(x != y for x, y in zip(og["blocks"][k], rb["blocks"][k]))
                + abs(len(og["blocks"][k]) - len(rb["blocks"][k]))
                for k in rb["blocks"] if og["blocks"].get(k) != rb["blocks"][k]}
    save_bad = []
    for k, (off, n) in SAVE_SPANS.items():
        n = n if n is not None else plain[OFF_UNITS] * es.RUNTIME_CHAR_SIZE
        if og["blocks"][k] != plain[off:off + n]:
            save_bad.append(k)
    settled = og["hdr"] == og_prev["hdr"] and og["blocks"] == og_prev["blocks"]
    px = sum(x != y for x, y in zip(og["fb"], rb["fb"]))
    save_side_by_side(rb["fb"], og["fb"], OUT / ("ch%02d_screen.png" % chapter_no))
    name_ok = og["hdr"][0] == chapter_no - 1
    res.update(chapter_id=og["hdr"][0], units=og["hdr"][3], chapter_matches_name=name_ok,
               block_bytes={k: len(v) for k, v in rb["blocks"].items()},
               header_diff=hdr_diff, block_diff=blk_diff, save_mismatch=save_bad,
               original_settled=settled, screen_diff_px=px)
    res["ok"] = not hdr_diff and not blk_diff and not save_bad and settled and name_ok
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT / "tests" / "saves" / "battle"))
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    saves = sorted(Path(args.dir).glob("ch*.sav"))
    if args.only:
        want = {int(c) for c in args.only.split(",")}
        saves = [s for s in saves if int(s.stem[2:]) in want]
    rp = OUT / "report.json"
    report = json.loads(rp.read_text(encoding="utf-8")) if rp.is_file() else {}
    for n, sav in enumerate(saves, 1):
        chapter_no = int(sav.stem[2:])
        r = verify(chapter_no, sav)
        report[str(chapter_no)] = r
        rp.write_text(json.dumps(report, indent=1), encoding="utf-8")
        print("[%d/%d] ch%02d %s header_diff=%s block_diff=%s save_mismatch=%s settled=%s screen_px=%s" % (
            n, len(saves), chapter_no, "OK  " if r["ok"] else "FAIL", r.get("header_diff"),
            r.get("block_diff"), r.get("save_mismatch"), r.get("original_settled"),
            r.get("screen_diff_px")), flush=True)
    bad = [s.stem for s in saves if not report[str(int(s.stem[2:]))]["ok"]]
    print("done: %d/%d ok%s" % (len(saves) - len(bad), len(saves),
                                 (", failed: %s" % bad) if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
