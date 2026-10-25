#!/usr/bin/env python3
"""proto_wgd_rebuild.py -- whole-game differential prototype, rebuild side.

Runs the replay build (FD2RP.EXE) on a battle-start save: load it from the
title menu, UNTILMAIN, pin the RNG seed to the original's battle-start value,
CAP, then N x ("end turn" keys, WAITTURN, CAP). Each CAP's ST header (turn,
seed) and runtime_char array are compared with the original run's settled
player-turn snapshots read by proto_wgd_orig.py (workspace json + .runchar).

Usage:
  python tools/src_ghidra_refine/proto_wgd_rebuild.py --sav tests/saves/battle/ch00.sav \
      --orig wgd_a --seed 5885 --turns 2 --turn-keys "4D;1C 0D;50;1C 0D;1C 0D"
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WS = ROOT / "workspace" / "src_ghidra_refine" / "wgd"
PLAY_RUN = ROOT / "workspace" / "fd2_play" / "run"
ST_HDR_WORDS = 16
HDR_TURN, HDR_SEED, HDR_COUNT = 2, 11, 3      # capture.c header order
RC = 0x50


def read_st(path):
    b = path.read_bytes()
    hdr = [int.from_bytes(b[i * 4:i * 4 + 4], "little", signed=True)
           for i in range(ST_HDR_WORDS)]
    n = hdr[HDR_COUNT]
    return hdr, b[ST_HDR_WORDS * 4:ST_HDR_WORDS * 4 + n * RC]


def settled_original(name):
    """First snapshot of each turn taken at the player input wait (active=1):
    later ones may already show the next end-turn menu's RNG draw."""
    rows = json.loads((WS / ("%s.json" % name)).read_text(encoding="utf-8"))
    per_turn = {}
    for r in rows:
        if r["active"] == 1 and r["turn"] >= 1 and r["turn"] not in per_turn:
            per_turn[r["turn"]] = r
    out = {}
    for t, r in per_turn.items():
        out[t] = (r, (WS / ("%s_%s.runchar" % (name, r["snap"][:3]))).read_bytes())
    return out


def diff_chars(a, b):
    out = []
    for i in range(max(len(a), len(b)) // RC):
        x, y = a[i * RC:(i + 1) * RC], b[i * RC:(i + 1) * RC]
        if x != y:
            out.append({"unit": i, "offsets": ["+0x%02X:%02x/%02x" % (k, x[k], y[k])
                                                for k in range(min(len(x), len(y))) if x[k] != y[k]]})
    return out


AT_PACE = 0.2                       # autotype -p for the generated list
AT_NAME = {0x1C: "enter", 0x48: "up", 0x50: "down", 0x4B: "left", 0x4D: "right",
           0x01: "esc", 0x22: "g"}
LOAD_KEYS = 6                       # KEY 1C x3 (attract) + 50 50 1C (3rd entry)


def autotype_from_keylog(path, spam_sec):
    """Original-side autotype list for the same session. The replay's own
    title/load keys are replaced by the original's (Enter skips the attract,
    then Down Down Enter); every later key is typed 1 s apart, except that the
    run of 'g' WAITTURN injected becomes spam_sec seconds of 'g' every pace."""
    pause = lambda sec: [","] * int(round(sec / AT_PACE))
    log = [int(l.split()[1], 16) for l in path.read_text().splitlines() if l.startswith("KEY")]
    out = ["enter"] + pause(3) + ["down"] + pause(3) + ["down"] + pause(3) + ["enter"] + pause(15)
    i = LOAD_KEYS
    while i < len(log):
        if log[i] == 0x22:
            while i < len(log) and log[i] == 0x22:
                i += 1
            out += ["g"] * int(round(spam_sec / AT_PACE))
            continue
        out += [AT_NAME[log[i]]] + pause(1)
        i += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sav", required=True)
    ap.add_argument("--orig", required=True, help="proto_wgd_orig.py --out name")
    ap.add_argument("--seed", required=True, help="hex seed at the battle-start wait")
    ap.add_argument("--turns", type=int, default=2)
    ap.add_argument("--turn-keys", default="4D;1C 0D;50;1C 0D;1C 0D")
    ap.add_argument("--name", default="")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--toempty", action="store_true",
                    help="start each end-turn with TOEMPTY instead of the first turn key")
    ap.add_argument("--spam-sec", type=float, default=60.0,
                    help="autotype: seconds of 'g' typed after each end-turn")
    args = ap.parse_args()
    name = args.name or ("wgdrb_" + args.orig)
    turn = ["KEY " + k.strip() for k in args.turn_keys.split(";")]
    if args.toempty:
        turn = ["TOEMPTY"] + turn[1:]
    script = (["KEY 1C 0D"] * 3 + ["KEY 50", "KEY 50", "KEY 1C 0D", "UNTILMAIN",
              "SEED %s" % args.seed, "CAP"])
    for _ in range(args.turns):
        script += turn + ["WAITTURN", "CAP"]
    script.append("END")
    WS.mkdir(parents=True, exist_ok=True)
    sp = WS / ("%s.json" % name)
    sp.write_text(json.dumps({"_desc": "wgd prototype", "sav": args.sav,
                              "script": script}, indent=1), encoding="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "tools/fd2_play/run_play.py"),
                        "--scenario", str(sp), "--timeout", str(args.timeout),
                        # WAITTURN writes no heartbeat while NPC/enemy phases run
                        "--hang-stall", "120"],
                       capture_output=True, text=True)
    rd = PLAY_RUN / name
    run = json.loads((rd / "run.json").read_text(encoding="utf-8"))
    print("rebuild:", run.get("failure_mode"), "wall %.0fs" % run.get("elapsed", 0)
          if isinstance(run.get("elapsed"), (int, float)) else "")
    orig = settled_original(args.orig)
    report = []
    for i in range(args.turns + 1):
        st = rd / ("ST%02d.BIN" % i)
        if not st.is_file():
            print("cap %d: missing" % i)
            break
        hdr, chars = read_st(st)
        t = hdr[HDR_TURN]
        o = orig.get(t)
        row = {"cap": i, "turn": t, "rb_seed": "%04x" % (hdr[HDR_SEED] & 0xFFFF)}
        if o is None:
            row["orig"] = "no settled original snapshot"
        else:
            row["orig_seed"] = "%04x" % o[0]["seed"]
            row["seed_ok"] = o[0]["seed"] == (hdr[HDR_SEED] & 0xFFFF)
            row["runchar_diff"] = diff_chars(o[1], chars)
        report.append(row)
        print(json.dumps(row))
    (WS / ("%s_report.json" % name)).write_text(json.dumps(report, indent=1), encoding="utf-8")
    keys = autotype_from_keylog(rd / "KEYLOG.TXT", args.spam_sec)
    (WS / ("%s_autotype.txt" % name)).write_text(" ".join(keys), encoding="utf-8")
    print("autotype keys for the original: %d tokens -> %s" % (
        len(keys), WS / ("%s_autotype.txt" % name)))


if __name__ == "__main__":
    main()
