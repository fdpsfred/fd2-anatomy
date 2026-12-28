#!/usr/bin/env python3
"""key_timing.py -- per-key timing of a whole-game case: the original FD2.EXE and a rebuild run
the same save and the same logical key stream (tools/wgd/) at a low fixed cycle count, and the
time the game takes to come back for each key is compared key by key.

  run      one side of one case
  compare  two runs of one case: list every key whose wait differs
  diff     run the sides of one or more cases, then compare each with the first
  slowest  the keys of one run that waited longest

The wait of key k is the number of BIOS ticks from the tick the injector typed it for the first
time to the tick that saw it read. Key k is typed a fixed delay after key k-1 was read
(keyinj.S), so its wait is what the game still needed, past that delay, to finish handling key
k-1 (the input before it) and poll the keyboard again. Everything is measured in the guest on
BIOS ticks; no host clock is involved, and the ticks leave the guest through the debug port
(readlog.S), because taking a save-state shifts the emulated time after it.

The k-th key does the same thing on both sides only while the two games agree; that is what the
whole-game differential (tools/wgd/) of the same case proves, not this tool.

Exit code of compare and diff: 0 no key differs, 1 some key differs, 2 not comparable (no result,
a run that failed or did not read every key, a schedule edited after the run, runs that differ in
schedule, save or cycles, an unknown case, a rebuild that does not build).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "wgd"))
sys.path.insert(0, str(REPO / "tools" / "dosbox_slots"))
import cases  # noqa: E402
import dosbox_slots  # noqa: E402
import dosrun  # noqa: E402
import keyinj  # noqa: E402

WORK = REPO / "workspace" / "key_timing"
CYCLES = "fixed 7800"
SIDES = ("orig", "orig2", "rebuild")
NAMES = {word: name for name, word in keyinj.KEYS.items()}


class NotComparable(Exception):
    pass


@dataclass(frozen=True)
class Key:
    typed: int          # BIOS tick the key was typed for the first time
    read: int           # BIOS tick that saw it read

    @property
    def wait(self) -> int:
        return self.read - self.typed


def key_name(word: int) -> str:
    return NAMES.get(word, "sc_%02x" % (word >> 8))


LINE = re.compile(r"FD2KEY ([0-9a-f]{4}) ([0-9a-f]{8})\s*$")


def reads(log_text: str) -> list[int]:
    """The BIOS tick each key was read on, in order, from DOSBox-X's log (readlog.S). Only whole
    lines count: the last one may still be on its way to the file."""
    ticks = []
    for line in log_text.splitlines(keepends=True):
        m = LINE.search(line) if line.endswith("\n") else None
        if not m:
            continue
        count, tick = int(m.group(1), 16), int(m.group(2), 16)
        if count != len(ticks) + 1 or (ticks and tick < ticks[-1]):
            raise NotComparable("key %d reported after key %d" % (count, len(ticks)))
        ticks.append(tick)
    return ticks


def waits(ticks: list[int], sched: keyinj.Schedule) -> list[Key]:
    """One Key per key of the schedule. The injector types key k on the delay-th tick counting the
    one that saw key k-1 read as the first (0 behaves like 1); the first key goes in on tick
    `delay` (keyinj.S)."""
    if len(ticks) != len(sched.keys):
        raise NotComparable("%d of %d keys read" % (len(ticks), len(sched.keys)))
    keys = []
    for k, tick in enumerate(ticks):
        delay = max(sched.keys[k][0], 1)
        typed = ticks[k - 1] + delay - 1 if k else delay
        if tick < typed:
            raise NotComparable("key %d was read on tick %d, before the schedule types it (%d): "
                                "not a run of this schedule" % (k, tick, typed))
        keys.append(Key(typed, tick))
    return keys


def schedule_lines(text: str) -> list[int]:
    """The 1-based line of the schedule text each key is on."""
    total, out, lines = len(keyinj.parse(text).keys), [], text.splitlines()
    head = "rest=1\n"
    for i in range(len(lines)):
        try:
            n = len(keyinj.parse(head + "\n".join(lines[:i + 1])).keys)
        except keyinj.ScheduleError:        # no key yet, or a +N whose key is on a later line
            continue
        out += [i + 1] * (n - len(out))
    assert len(out) == total
    return out


# --- runs --------------------------------------------------------------------------------------

def assemble(dst: Path) -> None:
    """readlog.S -> a .COM image, the way keyinj.assemble makes KEYINJ.COM."""
    obj, script = dst.with_suffix(".o"), dst.with_suffix(".ld")
    script.write_text("SECTIONS { . = 0x100; .text : { *(.text) } }\n")
    subprocess.run([keyinj._llvm_tool("clang"), "-target", "i386-unknown-none", "-c",
                    str(HERE / "readlog.S"), "-o", str(obj)], check=True)
    subprocess.run([keyinj._llvm_tool("ld.lld"), "-T", str(script), "--oformat", "binary",
                    str(obj), "-o", str(dst)], check=True)
    obj.unlink()
    script.unlink()


def write_conf(run_dir: Path, cycles: str, turbo: bool) -> Path:
    """dosrun's configuration without autosaves, with port E9h copied to dosbox.log and
    READLOG.COM loaded before the injector."""
    conf = dosrun.write_conf(run_dir, cycles, turbo, 1, True)
    text = conf.read_text(encoding="latin-1")
    for old, new in (("autosave=1 1-%d" % dosrun.SLOTS, "bochs debug port e9=true"),
                     ("KEYINJ.COM", "READLOG.COM\nKEYINJ.COM"),
                     ("[cpu]", "[log]\nlogfile=%s\n\n[cpu]" % (run_dir / "dosbox.log"))):
        if text.count(old) != 1:
            raise RuntimeError("dosrun.write_conf no longer writes %r once" % old)
        text = text.replace(old, new)
    conf.write_text(text, encoding="latin-1")
    return conf


def run_side(case: cases.Case, tag: str, exe: Path, cycles: str = CYCLES, turbo: bool = True,
             timeout: int | None = None) -> dict:
    """One side of a case into WORK/<case>/<tag>/: run.json (settings and the tick each key was
    read on). DOSBox-X is stopped once every key is read. No save-state is taken: taking one
    shifts the emulated time of what follows (measurement.md)."""
    if not cycles.startswith("fixed "):
        raise ValueError("cycles must be fixed (e.g. %r)" % CYCLES)
    run_dir = WORK / case.name / tag
    sched = keyinj.parse(case.sched.read_text(encoding="utf-8"))
    save = case.save_for_run(WORK / "saves" / tag)
    save_sha256 = hashlib.sha256(save.read_bytes()).hexdigest()
    dosrun.stage(run_dir, exe, save, sched)
    assemble(run_dir / "game" / "READLOG.COM")
    conf = write_conf(run_dir, cycles, turbo)
    log = run_dir / "dosbox.log"
    timeout = timeout or 2 * dosrun.default_timeout(len(sched.keys))
    ended, ticks = "timeout", []
    with dosbox_slots.slot("key_timing") as slot:
        proc = slot.popen(["-silent", "-conf", str(conf)], cwd=str(run_dir),
                          stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        start = time.time()
        while time.time() - start < timeout:
            exited = proc.poll() is not None
            if log.exists():
                ticks = reads(log.read_text(encoding="latin-1"))
            if len(ticks) >= len(sched.keys):
                ended = "done"
                break
            if exited:
                ended = "exited"
                break
            time.sleep(1)
        wall = time.time() - start
        if proc.poll() is None:
            proc.kill()
            proc.wait()
    meta = {"exe": str(exe), "exe_sha256": hashlib.sha256(exe.read_bytes()).hexdigest(),
            "schedule": str(case.sched), "keys_sha256": keys_digest(sched),
            "save_sha256": save_sha256, "cycles": cycles, "turbo": turbo, "ended": ended,
            "wall": round(wall, 1), "keys": len(sched.keys), "reads": ticks}
    (run_dir / "run.json").write_text(json.dumps(meta), encoding="utf-8")
    shutil.rmtree(run_dir / "game", ignore_errors=True)
    print("%s/%s: %s after %.0f s, %d of %d keys read" % (
        case.name, tag, ended, wall, len(ticks), len(sched.keys)), flush=True)
    return meta


def keys_digest(sched: keyinj.Schedule) -> str:
    """What the injector types and when: a change of a comment or of the layout does not count."""
    return hashlib.sha256(sched.payload()).hexdigest()


def load(case: str, tag: str) -> tuple[dict, list[Key], keyinj.Schedule]:
    path = WORK / case / tag / "run.json"
    if not path.is_file():
        raise NotComparable("%s/%s: no result (%s)" % (case, tag, path))
    meta = json.loads(path.read_text(encoding="utf-8"))
    if not {"keys_sha256", "save_sha256"} <= meta.keys():
        raise NotComparable("%s/%s does not record its schedule and save (run by an older version); "
                            "run it again" % (case, tag))
    if not Path(meta["schedule"]).is_file():
        raise NotComparable("%s/%s: no schedule %s" % (case, tag, meta["schedule"]))
    sched = keyinj.parse(Path(meta["schedule"]).read_text(encoding="utf-8"))
    if meta["keys_sha256"] != keys_digest(sched):
        raise NotComparable("%s/%s: the schedule was changed after the run (%s); run it again" % (
            case, tag, meta["schedule"]))
    try:
        return meta, waits(meta["reads"], sched), sched
    except NotComparable as e:
        raise NotComparable("%s/%s (%s): %s" % (case, tag, meta["ended"], e)) from None


def compare(case: str, a: str, b: str) -> int:
    """Print the keys whose wait differs; every key goes to WORK/<case>/keys_<a>_<b>.tsv and the
    totals to keys_<a>_<b>.json."""
    try:
        (ma, ka, sched), (mb, kb, _) = load(case, a), load(case, b)
        if ma["schedule"] != mb["schedule"]:
            raise NotComparable("%s and %s ran different schedules" % (a, b))
        if ma["save_sha256"] != mb["save_sha256"]:
            raise NotComparable("%s and %s ran different saves" % (a, b))
        if ma["cycles"] != mb["cycles"]:
            raise NotComparable("%s ran at %s, %s at %s" % (a, ma["cycles"], b, mb["cycles"]))
    except NotComparable as e:
        print("%s: %s / %s not comparable: %s" % (case, a, b, e), flush=True)
        return 2
    text = Path(ma["schedule"]).read_text(encoding="utf-8")
    lines = schedule_lines(text)
    source = text.splitlines()
    names = [key_name(w) for _, w in sched.keys]
    rows, diff = [], []
    for k, (x, y) in enumerate(zip(ka, kb)):
        rows.append((k, lines[k], names[k - 1] if k else "-", names[k], sched.keys[k][0], x.wait,
                     y.wait, y.wait - x.wait, x.read, y.read))
        if x.wait != y.wait:
            diff.append(k)
    header = ("key", "line", "handled", "name", "delay", "wait_" + a, "wait_" + b, "diff",
              "read_" + a, "read_" + b)
    out = WORK / case / ("keys_%s_%s" % (a, b))
    out.with_suffix(".tsv").write_text(
        "\n".join("\t".join(map(str, r)) for r in [header] + rows) + "\n", encoding="utf-8")
    slower = sum(kb[k].wait > ka[k].wait for k in diff)
    result = {"case": case, "a": a, "b": b, "cycles": ma["cycles"], "keys": len(ka),
              "differ": len(diff), "b_slower": slower, "b_faster": len(diff) - slower,
              "ticks": sum(kb[k].wait - ka[k].wait for k in diff),
              "length": [ka[-1].read, kb[-1].read], "differing_keys": diff}
    out.with_suffix(".json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    last = None
    for k in diff:
        if lines[k] != last:
            last = lines[k]
            print("  line %d: %s" % (last, source[last - 1][:110]))
        r = rows[k]
        print("    key %5d %-6s after %-6s wait %4d / %4d  %+d" % (k, r[3], r[2], r[5], r[6], r[7]))
    print("%s: %s / %s: %d of %d keys differ (%s slower on %d, faster on %d), %+d ticks; length "
          "%d / %d ticks" % (case, a, b, len(diff), len(ka), b, slower, len(diff) - slower,
                             result["ticks"], *result["length"]), flush=True)
    return 1 if diff else 0


def pick(names: list[str]) -> list[cases.Case]:
    table = cases.read_cases()
    unknown = [n for n in names if n not in table]
    if unknown:
        print("not in tests/wgd/cases.tsv: " + ", ".join(unknown), file=sys.stderr)
        raise SystemExit(2)
    return [table[n] for n in names]


def diff(names: list[str], sides: list[str], jobs: int, cycles: str = CYCLES) -> int:
    picked = pick(names)
    exe = None
    if "rebuild" in sides:
        log = io.StringIO()
        try:
            with contextlib.redirect_stdout(log):
                exe, _ = cases.build_rebuild()
        except (Exception, SystemExit) as e:
            print("%sthe rebuild was not built: %r" % (log.getvalue(), e), flush=True)
            return 2
    failed = set()
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        futures = {}
        for c in picked:
            for s in sides:
                side_exe = exe if s == "rebuild" else dosrun.ORIGINAL_EXE
                futures[pool.submit(run_side, c, s, side_exe, cycles)] = c.name
        for f in concurrent.futures.as_completed(futures):
            if f.exception():
                print("%s failed: %r" % (futures[f], f.exception()), flush=True)
                failed.add(futures[f])
    code = 2 if failed else 0
    for c in picked:
        if c.name not in failed:
            for s in sides[1:]:
                code = max(code, compare(c.name, sides[0], s))
    return code


def slowest(case: str, tag: str, count: int) -> int:
    try:
        _, keys, sched = load(case, tag)
    except NotComparable as e:
        print(e, flush=True)
        return 2
    for k in sorted(range(len(keys)), key=lambda k: -keys[k].wait)[:count]:
        print("key %5d %-6s after %-6s wait %4d, read on tick %d" % (
            k, key_name(sched.keys[k][1]), key_name(sched.keys[k - 1][1]) if k else "-",
            keys[k].wait, keys[k].read))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="one side of one case")
    p.add_argument("case")
    p.add_argument("--tag", required=True)
    p.add_argument("--exe", type=Path, help="a rebuild; default the original")
    p.add_argument("--cycles", default=CYCLES)
    p = sub.add_parser("compare", help="two runs of one case")
    p.add_argument("case")
    p.add_argument("--a", default="orig")
    p.add_argument("--b", default="rebuild")
    p = sub.add_parser("diff", help="run the sides and compare each with the first")
    p.add_argument("cases", nargs="+")
    p.add_argument("--sides", default="orig,rebuild",
                   help="comma list of %s (orig2: a second run of the original)" % ", ".join(SIDES))
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--cycles", default=CYCLES)
    p = sub.add_parser("slowest", help="the longest waits of one run")
    p.add_argument("case")
    p.add_argument("--tag", default="orig")
    p.add_argument("--count", type=int, default=20)
    args = ap.parse_args(argv)
    if args.cmd == "run":
        meta = run_side(pick([args.case])[0], args.tag, args.exe or dosrun.ORIGINAL_EXE,
                        args.cycles)
        return 0 if meta["ended"] == "done" else 2
    if args.cmd == "compare":
        return compare(args.case, args.a, args.b)
    if args.cmd == "slowest":
        return slowest(args.case, args.tag, args.count)
    sides = args.sides.split(",")
    if len(sides) < 2 or len(set(sides)) != len(sides) or set(sides) - set(SIDES):
        ap.error("--sides needs two or more different ones of " + ", ".join(SIDES))
    return diff(args.cases, sides, args.jobs, args.cycles)


if __name__ == "__main__":
    sys.exit(main())
