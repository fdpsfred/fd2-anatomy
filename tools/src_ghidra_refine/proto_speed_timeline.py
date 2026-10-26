#!/usr/bin/env python3
"""proto_speed_timeline.py -- PROTOTYPE (src-ghidra-refine 18): line up two mode-0 key
injector runs (proto_keyinj_run.py, no --stream) key by key and print every key whose fate
or fate tick differs, with the surrounding schedule as context, so a speed difference can be
tied to the input that started the slow segment.

Per key: index, name, inject tick, then per run the fate (read / clear) and the delay from
injection to that fate in ticks. Only facts from the TSR buffer log (proto_keylog.fates);
which game routine ran in that window is for the reader to work out.

--stream (both runs used proto_keyinj_run.py --stream): the k-th read is the k-th logical
key on both sides, so per key the duration from the previous key's read to this key's read
(the game's handling time of the previous key, quantized to ticks) is compared instead.

Usage:
  python tools/src_ghidra_refine/proto_speed_timeline.py --sched FILE --gap 9 \
      --a sp_r1_o --b sp_r1_r [--context 6] [--all]
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "src_ghidra_refine"))
import proto_keyinj_run as kr       # noqa: E402
import proto_keylog as kl           # noqa: E402


def row(i, sched, fa, fb, name):
    def side(f):
        if i >= len(f):
            return "%-14s" % "-"
        inj, fate, t = f[i]
        return "%-5s +%-4s" % (fate or "pend", "" if t is None else t - inj)
    inj = fa[i][0] if i < len(fa) else -1
    mark = "*" if i < len(fa) and i < len(fb) and fa[i] != fb[i] else " "
    return "%s %4d %-5s inj %6d  %s  %s" % (mark, i + 1, name.get(sched[i][1], "?"), inj,
                                         side(fa), side(fb))


def stream_reads(tag):
    """--stream runs: the tick each logical key was read. A cleared key is typed again by
    the injector (a new log entry), so the k-th READ is the k-th logical key."""
    return [t for _, fate, t in kl.fates(tag) if fate == "read"]


def stream_main(args, sched, name):
    ra, rb = stream_reads(args.a), stream_reads(args.b)
    n = min(len(ra), len(rb))
    if len(ra) != len(rb):
        print("keys read differ: %s %d, %s %d" % (args.a, len(ra), args.b, len(rb)))
    # duration of key k = ticks from the read of key k-1 to the read of key k: the game's
    # time to handle key k-1 and come back to an input poll (the injector types key k one
    # tick + its +N delay after key k-1 was read, identical on both sides)
    da = [ra[0]] + [ra[i] - ra[i - 1] for i in range(1, n)]
    db = [rb[0]] + [rb[i] - rb[i - 1] for i in range(1, n)]
    diff = [i for i in range(n) if da[i] != db[i]]
    tot = sum(db[i] - da[i] for i in diff)
    print("%d of %d logical keys differ in duration; sum of differences %+d ticks "
          "(final read %d vs %d)" % (len(diff), n, tot, ra[n - 1], rb[n - 1]))
    print("  key  name   dur %-8s dur %-8s  diff   read %s / %s" % (args.a, args.b, args.a, args.b))
    keep = set(range(n)) if args.all else set(diff)
    for i in sorted(keep):
        print("%s %4d %-5s  %8d     %8d   %+4d   %6d / %6d" % (
            "*" if da[i] != db[i] else " ", i + 1, name.get(sched[i][1], "?"), da[i], db[i],
            db[i] - da[i], ra[i], rb[i]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sched", required=True)
    ap.add_argument("--gap", type=int, default=9)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--context", type=int, default=6)
    ap.add_argument("--all", action="store_true", help="print every key")
    ap.add_argument("--stream", action="store_true",
                    help="runs used --stream: compare per-key durations (read to read)")
    args = ap.parse_args()
    sched = kr.parse_sched(Path(args.sched).read_text(), args.gap)
    name = {v: n for n, v in kr.KEYS.items()}
    if args.stream:
        return stream_main(args, sched, name)
    fa, fb = kl.fates(args.a), kl.fates(args.b)
    n = min(len(fa), len(fb))
    if len(fa) != len(fb):
        print("logged keys differ: %s %d, %s %d" % (args.a, len(fa), args.b, len(fb)))
    diff = [i for i in range(n) if fa[i] != fb[i]]
    print("%d of %d keys differ in fate or fate tick" % (len(diff), n))
    print("  key  name  inj tick  %-14s  %-14s" % (args.a, args.b))
    if args.all:
        show = range(n)
    else:
        keep = set()
        for i in diff:
            keep.update(range(max(0, i - args.context), min(n, i + 3)))
        show = sorted(keep)
    prev = None
    for i in show:
        if prev is not None and i != prev + 1:
            print("  ...")
        print(row(i, sched, fa, fb, name))
        prev = i


if __name__ == "__main__":
    main()
