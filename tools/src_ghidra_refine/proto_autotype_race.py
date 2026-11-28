#!/usr/bin/env python3
"""proto_autotype_race.py -- PROTOTYPE (src-ghidra-refine 13): reproduce the "original stalls
after ~100 unhandled keys" symptom and pin it on DOSBox-X's autotype.

DOSBox-X `autotype` types from a separate host thread (Typer::Callback in sdl_mapper.cpp)
that calls KEYBOARD_AddKey -> PIC_AddEvent with no lock while the emulation thread runs the
same PIC event list. Autosave lives inside the VGA_VerticalTimer PIC event, so a lost event
shows up as autosave stopping. This runner drives a guest with autotype and records, on the
host clock, every autosave slot write and (for the heartbeat guest) the guest's own HB.BIN
heartbeat, so a stall can be told apart: guest CPU / BIOS tick (IRQ0) / keys (IRQ1) / VGA.

Guests:
  hb       tools/src_ghidra_refine/proto_kbd_heartbeat.S built to HB.COM (no FD2 at all)
  orig     the original FD2.EXE on --sav (keys usually start with the load-game sequence)
  exe:PATH another FD2.EXE (e.g. the rebuild) on --sav

Output: workspace/src_ghidra_refine/stall/<tag>/ (run.conf, game/, timeline.json)

Usage:
  python tools/src_ghidra_refine/proto_autotype_race.py --guest hb --tag hb1 \
      --keys "j*2000" --wait 3 --pace 0.05 --run 300
"""
import argparse
import json
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

ROOT = Path(__file__).resolve().parents[2]
OUT_BASE = ROOT / "workspace" / "src_ghidra_refine" / "stall"
GAME_DIR = shared_cache.game_dir()
LLVM = Path(r"C:\Program Files\LLVM\bin")
SLOTS = 99


def expand_keys(spec):
    """'enter , , down j*3' -> ['enter', ',', ',', 'down', 'j', 'j', 'j']"""
    out = []
    for tok in spec.split():
        if "*" in tok and tok != "*":
            k, n = tok.rsplit("*", 1)
            out += [k] * int(n)
        else:
            out.append(tok)
    return out


def build_hb(dst):
    src = ROOT / "tools" / "src_ghidra_refine" / "proto_kbd_heartbeat.S"
    obj = dst.with_suffix(".o")
    ld = dst.with_suffix(".ld")
    ld.write_text("SECTIONS { . = 0x100; .text : { *(.text) *(.data) *(.bss) } }\n")
    subprocess.run([str(LLVM / "clang.exe"), "-target", "i386-unknown-none", "-c", str(src),
                    "-o", str(obj)], check=True)
    subprocess.run([str(LLVM / "ld.lld.exe"), "-T", str(ld), "--oformat", "binary", str(obj),
                    "-o", str(dst)], check=True)
    obj.unlink()
    ld.unlink()


def sample_threads(pid, rounds=40, gap=0.02):
    """Where is every thread of the stalled DOSBox-X? Suspend each thread, read RIP/RSP with
    GetThreadContext, resume; repeat. Returns module base and per-thread RIP samples (as RVA
    when inside dosbox-x.exe). Windows x64 only."""
    import ctypes
    from ctypes import wintypes as wt
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)

    class THREADENTRY32(ctypes.Structure):
        _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ThreadID", wt.DWORD),
                    ("th32OwnerProcessID", wt.DWORD), ("tpBasePri", wt.LONG),
                    ("tpDeltaPri", wt.LONG), ("dwFlags", wt.DWORD)]

    class MODULEENTRY32W(ctypes.Structure):
        _fields_ = [("dwSize", wt.DWORD), ("th32ModuleID", wt.DWORD),
                    ("th32ProcessID", wt.DWORD), ("GlblcntUsage", wt.DWORD),
                    ("ProccntUsage", wt.DWORD), ("modBaseAddr", ctypes.c_void_p),
                    ("modBaseSize", wt.DWORD), ("hModule", wt.HMODULE),
                    ("szModule", ctypes.c_wchar * 256), ("szExePath", ctypes.c_wchar * 260)]

    k32.CreateToolhelp32Snapshot.restype = wt.HANDLE
    k32.OpenThread.restype = wt.HANDLE
    snap = k32.CreateToolhelp32Snapshot(0x8 | 0x10, pid)       # MODULE | MODULE32
    me = MODULEENTRY32W()
    me.dwSize = ctypes.sizeof(me)
    base = size = None
    ok = k32.Module32FirstW(wt.HANDLE(snap), ctypes.byref(me))
    while ok:
        if me.szModule.lower() == "dosbox-x.exe":
            base, size = me.modBaseAddr, me.modBaseSize
        ok = k32.Module32NextW(wt.HANDLE(snap), ctypes.byref(me))
    k32.CloseHandle(wt.HANDLE(snap))
    snap = k32.CreateToolhelp32Snapshot(0x4, 0)                 # THREAD
    te = THREADENTRY32()
    te.dwSize = ctypes.sizeof(te)
    tids = []
    ok = k32.Thread32First(wt.HANDLE(snap), ctypes.byref(te))
    while ok:
        if te.th32OwnerProcessID == pid:
            tids.append(te.th32ThreadID)
        ok = k32.Thread32Next(wt.HANDLE(snap), ctypes.byref(te))
    k32.CloseHandle(wt.HANDLE(snap))
    buf = ctypes.create_string_buffer(1232 + 16)                # CONTEXT, 16-byte aligned
    addr = (ctypes.addressof(buf) + 15) & ~15
    out = {}
    for tid in tids:
        h = k32.OpenThread(0x0002 | 0x0008 | 0x0040, False, tid)  # SUSPEND|GET_CONTEXT|QUERY
        if not h:
            continue
        rips = []
        for _ in range(rounds):
            if k32.SuspendThread(wt.HANDLE(h)) == 0xFFFFFFFF:
                break
            ctypes.memset(addr, 0, 1232)
            ctypes.c_uint32.from_address(addr + 0x30).value = 0x100001  # CONTEXT_CONTROL
            got = k32.GetThreadContext(wt.HANDLE(h), ctypes.c_void_p(addr))
            k32.ResumeThread(wt.HANDLE(h))
            if got:
                rip = ctypes.c_uint64.from_address(addr + 0xF8).value
                rips.append(rip - base if base and base <= rip < base + size else -rip)
            time.sleep(gap)
        k32.CloseHandle(wt.HANDLE(h))
        out[str(tid)] = rips
    return {"module_base": base, "module_size": size, "threads": out}


def resolve_dosbox():
    p = shutil.which("dosbox-x")
    if p:
        return p
    fb = Path(r"C:\DOSBox-X\dosbox-x.exe")
    if fb.exists():
        return str(fb)
    raise SystemExit("dosbox-x not found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--guest", required=True, help="hb | orig | exe:PATH")
    ap.add_argument("--sav", help="FD2.SAV for the orig / exe guests")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--keys", required=True, help="autotype keys, 'k*N' repeats")
    ap.add_argument("--wait", default="3")
    ap.add_argument("--pace", default="0.5")
    ap.add_argument("--interval", type=int, default=3, help="autosave interval (s)")
    ap.add_argument("--run", type=int, default=120, help="wall seconds before kill")
    ap.add_argument("--cycles", default="max")
    ap.add_argument("--turbo", action="store_true")
    ap.add_argument("--sample", action="store_true",
                    help="on a stall, sample every DOSBox-X thread's RIP before killing it")
    args = ap.parse_args()

    run_dir = OUT_BASE / args.tag
    if run_dir.exists():
        shutil.rmtree(run_dir)
    game = run_dir / "game"
    game.mkdir(parents=True)
    if args.guest == "hb":
        build_hb(game / "HB.COM")
        cmd = "HB.COM"
    else:
        for f in GAME_DIR.iterdir():
            if f.is_file():
                shutil.copyfile(f, game / f.name)
        if args.guest.startswith("exe:"):
            shutil.copyfile(args.guest[4:], game / "FD2.EXE")
        else:
            assert args.guest == "orig", args.guest
        shutil.copyfile(args.sav, game / "FD2.SAV")
        cmd = "FD2.EXE"
    keys = expand_keys(args.keys)
    save_dir = run_dir / "save"
    conf = run_dir / "run.conf"
    # [cpu] / [sdl] mirror tools/fd2_diff/run_original.py so the repro matches 04's runs
    conf.write_text("\n".join([
        "[sdl]", "output=surface", "",
        "[dosbox]", "captures=%s" % (run_dir / "cap"),
        "autosave=%d 1-%d" % (args.interval, SLOTS), "",
        "[cpu]", "core=auto", "cputype=pentium_mmx", "cycles=%s" % args.cycles,
        "turbo=%s" % ("true" if args.turbo else "false"), "stop turbo on key=false", "",
        "[autoexec]",
        "mount c \"%s\"" % game, "c:",
        "autotype -w %s -p %s %s" % (args.wait, args.pace, " ".join(keys)),
        cmd, ""]), encoding="latin-1")
    (run_dir / "cap").mkdir()

    # autosave slots land in a 'save' dir next to the working directory DOSBox-X runs in
    proc = subprocess.Popen([resolve_dosbox(), "-silent", "-conf", str(conf)],
                            cwd=str(run_dir), stdout=subprocess.DEVNULL,
                            stderr=subprocess.STDOUT)
    start = time.time()
    saves, beats = [], []
    samples = None
    seen = {}
    last_hb = None
    try:
        while time.time() - start < args.run and proc.poll() is None:
            time.sleep(0.25)
            t = round(time.time() - start, 2)
            # one autosave touches its slot file more than once, so autosave_times holds
            # every observed write (stall detection only needs the last one)
            if save_dir.exists():
                for f in save_dir.glob("*.sav"):
                    try:
                        m = f.stat().st_mtime_ns
                    except OSError:             # slot being replaced right now
                        continue
                    if seen.get(f.name) != m:
                        seen[f.name] = m
                        saves.append(t)
            hb = game / "HB.BIN"
            if hb.exists():
                try:
                    raw = hb.read_bytes()
                except OSError:
                    raw = b""
                if len(raw) == 12 and raw != last_hb:
                    last_hb = raw
                    it, tick, nkeys = struct.unpack("<III", raw)
                    beats.append({"t": t, "iter": it, "tick": tick, "keys": nkeys})
            if args.sample and saves and t - saves[-1] > 3 * args.interval and samples is None:
                samples = sample_threads(proc.pid)
                break
    finally:
        alive = proc.poll() is None
        if alive:
            proc.kill()
            proc.wait()
    end = round(time.time() - start, 2)
    last_save = saves[-1] if saves else None
    stalled = alive and last_save is not None and end - last_save > 3 * args.interval
    result = {"guest": args.guest, "keys": len(keys), "wait": args.wait, "pace": args.pace,
              "cycles": args.cycles, "turbo": args.turbo, "run": args.run, "end": end,
              "exited_early": not alive, "autosave_writes": len(saves), "last_autosave": last_save,
              "stalled": stalled, "autosave_times": saves, "heartbeat": beats,
              "thread_samples": samples}
    (run_dir / "timeline.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    summary = {k: result[k] for k in ("guest", "keys", "pace", "end", "exited_early",
                                      "autosave_writes", "last_autosave", "stalled")}
    if beats:
        summary["last_beat"] = beats[-1]
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
