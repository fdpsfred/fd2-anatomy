#!/usr/bin/env python3
"""proto_wgd_orig.py -- whole-game differential prototype, original side.

Runs the unmodified original FD2.EXE on a battle-start save with an autotype
key list (tools/fd2_diff/run_original.py), then reads every snapshot:
turn counter, play-active flag, RNG seed (object3), and a digest of the
runtime_char array. Prints one line per snapshot so the settle points
(player-turn input waits) can be picked out.

object3 (FAR_DATA, where data_fd2_shared_rng_seed lives) is located per run by
a signature of its initial bytes read from FD2.LE, like DGROUP's CONST anchor.

Usage:
  python tools/src_ghidra_refine/proto_wgd_orig.py --sav tests/saves/battle/ch01.sav \
      --out wgd_a --run 200 --keys enter down down enter , , right enter down enter enter
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fd2_diff"))
sys.path.insert(0, str(ROOT / "tools" / "fd2_play"))
import extract_state as es      # noqa: E402
from expect import LEImage      # noqa: E402

INCLUDE = ROOT / "src" / "include"


def header_text():
    """Text of every src/include/*.h; the subsystem headers hold the global declarations."""
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(INCLUDE.glob("*.h")))
LE = shared_cache.game_dir() / "FD2.LE"
OUT = ROOT / "workspace" / "src_ghidra_refine" / "wgd"


def gaddr(sym):
    m = re.search(r"\b%s\b[^\n]*?/\*\s*(0x[0-9A-Fa-f]+)" % re.escape(sym),
                  header_text())
    if not m:
        raise SystemExit("address of %s not in src/include/" % sym)
    return int(m.group(1), 16)


SEED = gaddr("data_fd2_shared_rng_seed")
TURN = gaddr("data_fd2_battle_turn_counter")
ACTIVE = gaddr("data_fd2_ui_play_active_flag")
CHAPTER = gaddr("data_fd2_chapter_current_chapter_id")
END = gaddr("data_fd2_battle_end_code")


def obj3_delta(le, mem):
    """mem offset - vaddr for object3, from several 64-byte signatures that
    must all agree (a mutated stretch simply misses)."""
    vbase, size, _ = [o for o in le.objs if o[0] <= SEED < o[0] + o[1]][0]
    votes = {}
    for va in range(vbase + 0x200, vbase + size - 64, 0x200):
        sig = le.read(va, 64)
        if len(set(sig)) < 6:
            continue
        i = mem.find(sig)
        if i >= 0 and mem.find(sig, i + 1) < 0:
            votes[i - va] = votes.get(i - va, 0) + 1
    if not votes:
        raise SystemExit("object3 not located")
    best = max(votes, key=votes.get)
    if len(votes) > 1 and sorted(votes.values())[-2] * 4 > votes[best]:
        raise SystemExit("object3 location ambiguous: %s" % votes)
    return best


_D3 = {}


def read_snapshot(path, le):
    mem = zipfile.ZipFile(path).read("Memory")
    db = es.find_dgroup_base(mem)
    # object3's placement is fixed for a run: reuse it once a 64-byte
    # signature confirms it, else search again
    d3 = _D3.get("d")
    if d3 is None or mem[d3 + _D3["va"]:d3 + _D3["va"] + 64] != _D3["sig"]:
        d3 = obj3_delta(le, mem)
        vbase = [o for o in le.objs if o[0] <= SEED < o[0] + o[1]][0][0]
        _D3.update(d=d3, va=vbase + 0x200, sig=le.read(vbase + 0x200, 64))

    def u32(va):
        return int.from_bytes(mem[db + va:db + va + 4], "little")
    blocks = es.heap_blocks(mem, db)
    return {"chapter": u32(CHAPTER), "turn": u32(TURN), "active": mem[db + ACTIVE],
            "end": u32(END),
            "seed": int.from_bytes(mem[d3 + SEED:d3 + SEED + 2], "little"),
            "runchar": blocks["RUNCHAR"],
            "digest": hashlib.sha1(blocks["RUNCHAR"]).hexdigest()[:10]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sav", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--keys", nargs="+", required=True)
    ap.add_argument("--wait", default="15")
    ap.add_argument("--pace", default="3")
    ap.add_argument("--interval", default="3")
    ap.add_argument("--run", default="120")
    ap.add_argument("--cycles", default="max")
    ap.add_argument("--turbo", action="store_true")
    ap.add_argument("--reuse", action="store_true", help="only re-read snapshots")
    args = ap.parse_args()
    run_dir = ROOT / "workspace" / "fd2_diff" / "run" / args.out
    if not args.reuse:
        subprocess.run([sys.executable, str(ROOT / "tools/fd2_diff/run_original.py"),
                        "--sav", args.sav, "--out", args.out, "--keys"] + args.keys +
                       ["--wait", args.wait, "--pace", args.pace,
                        "--interval", args.interval, "--run", args.run,
                        "--cycles", args.cycles] + (["--turbo"] if args.turbo else []),
                       check=False)
    le = LEImage(LE)
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for s in run["snapshots"]:
        if "screen_error" in s:
            continue
        try:
            st = read_snapshot(run_dir / "snap" / s["snap"], le)
        except (SystemExit, Exception) as e:      # snapshot before the game loaded
            print("%s t=%5.1f  (%s)" % (s["snap"], s["t"], e))
            continue
        rows.append({"snap": s["snap"], "t": s["t"], **{k: v for k, v in st.items() if k != "runchar"}})
        (OUT / ("%s_%s.runchar" % (args.out, s["snap"][:3]))).write_bytes(st["runchar"])
        print("%s t=%5.1f ch=%d turn=%d active=%d end=%d seed=%04x runchar=%s" % (
            s["snap"], s["t"], st["chapter"], st["turn"], st["active"], st["end"],
            st["seed"], st["digest"]))
    (OUT / ("%s.json" % args.out)).write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
