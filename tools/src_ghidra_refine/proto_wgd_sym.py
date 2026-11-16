#!/usr/bin/env python3
"""proto_wgd_sym.py -- PROTOTYPE (src-ghidra-refine 04): symmetric open-loop differential.

The original FD2.EXE and a rebuild FD2.EXE both ran the same in-guest key-injector schedule
(proto_keyinj_run.py, --guest orig / --guest exe:PATH). This reads both runs' autosave
snapshots and compares the state at every turn's player-input wait.

Original snapshots: decoded by proto_wgd_orig.read_snapshot (src/include/ vaddrs + FD2.LE
object3 signature). Rebuild snapshots: its link map (build_fd2.py --map) gives each
symbol's DGROUP offset; DGROUP's physical base is found by 64-byte signatures of the
rebuild's own read-only CONST/CONST2 bytes (read from its LE image, spans from the map),
which must all vote for one placement; heap blocks are read through the same pointer
globals as extract_state.py.

Checkpoint per turn: every snapshot with play_active_flag == 1 for that turn; all of them
must agree on one side (the idle wait draws no random numbers), and the two sides must
agree with each other on seed + every runtime_char byte (+ chapter / end code).

With --by-sent, snapshots are instead grouped by keys-sent (the injector's progress word):
a group taken in a quiet gap of the schedule is a checkpoint "after k keys, at rest". Each
side's group must be internally stable and the two sides must agree; a group whose state
moves inside one side (an enemy phase running through the gap) is reported, not judged.
With --sched / --rest-min only groups whose next key waits >= rest-min ticks count as
checkpoints (others are snapshots caught mid-action at different instants).

Usage:
  python tools/src_ghidra_refine/proto_wgd_sym.py --orig sym_o --rebuild sym_r \
      --exe workspace/src_ghidra_refine/rb_FD2.EXE --map workspace/src_ghidra_refine/rb_FD2.MAP
"""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
import proto_wgd_orig as wo          # noqa: E402
import extract_state as es           # noqa: E402  (path set by proto_wgd_orig)
from expect import LEImage           # noqa: E402

STALL = ROOT / "workspace" / "src_ghidra_refine" / "stall"
SCALARS = {"chapter": ("data_fd2_chapter_current_chapter_id", 4),
           "turn": ("data_fd2_battle_turn_counter", 4),
           "active": ("data_fd2_ui_play_active_flag", 1),
           "end": ("data_fd2_chapter_event_or_battle_end_code", 4),
           "seed": ("data_fd2_shared_rng_seed", 2)}


def read_map(path):
    """symbol -> DGROUP offset, and the [lo, hi) DGROUP span of CONST + CONST2."""
    text = Path(path).read_text(encoding="latin-1")
    syms = {}
    for m in re.finditer(r"^0002:([0-9a-f]{8})[+* ]\s*(\w+)", text, re.M):
        syms[m.group(2)] = int(m.group(1), 16)
    span = []
    for seg in ("CONST", "CONST2"):
        m = re.search(r"^%s\s+DATA\s+DGROUP\s+0002:([0-9a-f]{8})\s+([0-9a-f]{8})" % seg,
                      text, re.M)
        if not m:
            raise SystemExit("%s segment not in map" % seg)
        span.append((int(m.group(1), 16), int(m.group(1), 16) + int(m.group(2), 16)))
    return syms, (min(a for a, _ in span), max(b for _, b in span))


_DB = {}


def dgroup_base(mem, le, ro):
    """physical offset of DGROUP offset 0 (= LE object 2 start)."""
    vbase = le.objs[1][0]
    hit = _DB.get("db")
    if hit is not None and mem[hit + _DB["off"]:hit + _DB["off"] + 64] == _DB["sig"]:
        return hit
    votes = {}
    for off in range(ro[0], ro[1] - 64, 0x100):
        sig = le.read(vbase + off, 64)
        if len(set(sig)) < 6:
            continue
        i = mem.find(sig)
        if i >= 0 and mem.find(sig, i + 1) < 0:
            votes[i - off] = votes.get(i - off, 0) + 1
    if not votes:
        raise SystemExit("rebuild DGROUP not located")
    best = max(votes, key=votes.get)
    if len(votes) > 1 and sorted(votes.values())[-2] * 4 > votes[best]:
        raise SystemExit("rebuild DGROUP ambiguous: %s" % votes)
    _DB.update(db=best, off=ro[0] + 0x100, sig=le.read(vbase + ro[0] + 0x100, 64))
    return best


def read_rebuild(path, syms, le, ro):
    mem = zipfile.ZipFile(path).read("Memory")
    db = dgroup_base(mem, le, ro)

    def val(sym, n):
        return int.from_bytes(mem[db + syms[sym]:db + syms[sym] + n], "little")
    out = {k: val(s, n) for k, (s, n) in SCALARS.items()}
    hdr = db & 0xFFF
    p, cnt = val(es.PTR_GLOBALS["RUNCHAR"], 4), val(es.PTR_GLOBALS["COUNT"], 4)
    out["runchar"] = bytes(mem[hdr + p:hdr + p + cnt * es.RUNTIME_CHAR_SIZE]) if p else b""
    return out


def collect(tag, reader):
    tl = json.loads((STALL / tag / "timeline.json").read_text(encoding="utf-8"))
    rows = []
    for ent in tl["snapshots"]:
        if "error" in ent:
            continue
        try:
            st = reader(STALL / tag / "snap" / ent["snap"])
        except (SystemExit, Exception) as e:
            rows.append({"snap": ent["snap"], "err": str(e)[:60]})
            continue
        st.update(snap=ent["snap"], tick=ent.get("bios_tick"), sent=ent.get("sent"))
        rows.append(st)
    return rows


def checkpoints(rows):
    per = {}
    for r in rows:
        if "err" in r or r["active"] != 1 or r["turn"] < 1:
            continue
        per.setdefault(r["turn"], []).append(r)
    return per


def key(r):
    return (r["chapter"], r["end"], r["seed"], r["runchar"])


def by_sent(orows, rrows, rest=None):
    def group(rows):
        g = {}
        for x in rows:
            if "err" not in x:
                g.setdefault(x["sent"], []).append(x)
        return g
    go, gr = group(orows), group(rrows)
    first_diff, n_cmp, n_moving = None, 0, 0
    for k in sorted(set(go) & set(gr)):
        if rest is not None and k not in rest:
            continue
        so, sr = {key(x) for x in go[k]}, {key(x) for x in gr[k]}
        if len(so) > 1 or len(sr) > 1:
            n_moving += 1
            print("sent=%4d  moving (orig %d states, rebuild %d states)" % (k, len(so), len(sr)))
            continue
        n_cmp += 1
        a, b = go[k][0], gr[k][0]
        same = key(a) == key(b)
        print("sent=%4d  turn %d/%d  seed %04x/%04x  ch %d/%d end %d/%d  %s" % (
            k, a["turn"], b["turn"], a["seed"], b["seed"], a["chapter"], b["chapter"],
            a["end"], b["end"], "MATCH" if same else "DIFF"))
        if not same and first_diff is None:
            first_diff = k
    print("compared %d rest checkpoints, %d moving groups skipped; first diff: %s" % (
        n_cmp, n_moving, first_diff))
    return 0 if first_diff is None else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig", required=True)
    ap.add_argument("--rebuild", required=True)
    ap.add_argument("--by-sent", action="store_true")
    ap.add_argument("--sched", help="schedule file, to keep only rest checkpoints")
    ap.add_argument("--gap", type=int, default=9)
    ap.add_argument("--rest-min", type=int, default=100)
    ap.add_argument("--exe", required=True, help="the rebuild FD2.EXE that ran")
    ap.add_argument("--map", required=True, help="its wlink map")
    args = ap.parse_args()
    le = LEImage(wo.LE)
    syms, ro = read_map(args.map)
    rle = LEImage(args.exe)
    orows = collect(args.orig, lambda p: wo.read_snapshot(p, le))
    rrows = collect(args.rebuild, lambda p: read_rebuild(p, syms, rle, ro))
    if args.by_sent:
        rest = None
        if args.sched:
            import proto_keyinj_run as kr
            sc = kr.parse_sched(Path(args.sched).read_text(), args.gap)
            rest = {k for k in range(len(sc) + 1)
                    if k == len(sc) or sc[k][0] >= args.rest_min}
        return by_sent(orows, rrows, rest)
    o, r = checkpoints(orows), checkpoints(rrows)
    ok = True
    for t in sorted(set(o) | set(r)):
        line = ["turn %d" % t]
        for side, d in (("orig", o), ("rebuild", r)):
            snaps = d.get(t, [])
            keys = {key(x) for x in snaps}
            stable = len(keys) == 1
            line.append("%s: %d snaps %s%s" % (
                side, len(snaps), "stable" if stable else "UNSTABLE(%d)" % len(keys),
                (" seed=%04x" % snaps[0]["seed"]) if snaps else ""))
            ok &= stable
        if t in o and t in r:
            same = key(o[t][0]) == key(r[t][0])
            line.append("MATCH" if same else "DIFF")
            ok &= same
            if not same:
                a, b = o[t][0]["runchar"], r[t][0]["runchar"]
                n = sum(1 for i in range(min(len(a), len(b))) if a[i] != b[i])
                line.append("runchar len %d/%d, %d bytes differ" % (len(a), len(b), n))
        else:
            ok = False
            line.append("MISSING")
        print("  ".join(line))
    print("ALL MATCH" if ok else "NOT ALL MATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
