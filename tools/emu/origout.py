"""origout.py -- the original's output of the emulation scripts (tools/emu/EmuRun.java,
tools/timing/CallCount.java, tools/func_io/FuncIo.java), produced once per input and kept in the
shared cache (tools/shared_cache/), so a comparison runs only the rebuild's side.

On one snapshot the output of EmuRun.java and FuncIo.java is the same byte for byte, and that of
CallCount.java the same but for the wall-clock milliseconds of each driver call (never compared).
The output is determined by the snapshot's RAM, the job and the Ghidra script, and by Ghidra
itself, whose emulator computes it. The fingerprint is therefore:
  ram     sha256 of the snapshot's guest RAM (decompressed)
  job     the job without its `ram` and `out` lines (paths of this working directory), in the
          caller's canonical form (canonical below)
  script  the Ghidra script's file
  ghidra  the Ghidra and Java versions the GhidraMCP server reports (GET /get_version)
The key only groups results (the snapshot's name); the fingerprint decides.

canonical(job body) -> (runnable body, fingerprint body, restore): a job may carry names that
are only labels echoed into the output (CallCount.java's function names, FuncIo.java's case and
global names). The caller replaces them with placeholders (made of the address or the order),
the script is run on that runnable body, and the output kept is the placeholder one; restore(output) puts in the names
of the current job, on the run that produced it and on every later lookup. So a renamed function
keeps its result. The fingerprint body differs from the runnable one where a line holds a path
of this working directory (FuncIo.java's input files: their content digest).

A result is kept only when Ghidra had no unsaved change before and after the run (GhidraState.java
of tools/data_design/): the emulator runs on the open program, and an unsaved, half-applied
change of another job must not be kept as the original's output.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "tools" / "shared_cache"))
import shared_cache  # noqa: E402

GHIDRA = "http://127.0.0.1:8089"
STATE_SCRIPT = REPO / "tools" / "data_design" / "GhidraState.java"
PAYLOAD = "out.tsv"
STATE_LINE = re.compile(r"^state changed=(true|false) mod=\S+ saved=\S+ ident=\S+$", re.M)


def ghidra_version(base: str = GHIDRA) -> str:
    """The Ghidra and Java versions of the running GhidraMCP server (asked every time: Ghidra may
    be restarted, or upgraded, while a long run goes on)."""
    with urllib.request.urlopen("%s/get_version" % base, timeout=60) as r:
        v = json.loads(r.read().decode("utf-8"))
    if not v.get("ghidra_version") or not v.get("java_version"):
        raise RuntimeError("GhidraMCP /get_version gave no Ghidra or Java version: %s" % v)
    return json.dumps({"ghidra": v["ghidra_version"], "java": v["java_version"]}, sort_keys=True)


def ghidra_state(post_script: Callable) -> str:
    """GhidraState.java's state line: unsaved changes, modification number, saved file, identity."""
    console = post_script(STATE_SCRIPT, "").replace("\r", "")
    m = STATE_LINE.search(console)
    if not m:
        raise RuntimeError("GhidraState.java did not report the state: %s" % console[-800:])
    return m.group(0)


def split_job(text: str) -> tuple:
    """(ram path, out path, the other lines) of a job."""
    ram = out = None
    body = []
    for line in text.splitlines():
        f = line.split(" ", 1)
        if f[0] == "ram":
            ram = f[1]
        elif f[0] == "out":
            out = f[1]
        elif line:
            body.append(line)
    if ram is None or out is None:
        raise ValueError("a job needs its ram and out lines")
    return ram, out, "\n".join(body) + "\n"


def identity(body: str) -> tuple:
    return body, body, lambda text: text


def run(script: Path, marker: str, namespace: str, key: str, ram: bytes, job: Path,
        post_script: Callable, canonical: Callable = identity, both: bool = False) -> str:
    """Run `script` on `job` (written with its ram and out lines) for the original's side, the
    output landing where the job's out line says. both: run it and neither read nor keep a
    result. Otherwise the kept result is used when there is one, else the script runs on the
    canonical job and the result is kept. -> 'run', 'cached' or 'produced'; 'produced unsaved'
    when Ghidra had unsaved changes and the result was not kept."""
    if both:
        run_script(post_script, script, job, marker)
        return "run"
    ram_path, out_path, body = split_job(job.read_text(encoding="utf-8"))
    runnable, fp_body, restore = canonical(body)
    # the script as text with LF line ends: a worktree's checkout (core.autocrlf) may write CRLF,
    # which is no change of what Ghidra compiles
    ins = {"ram": hashlib.sha256(ram).hexdigest(), "job": fp_body,
           "script": script.read_bytes().replace(b"\r\n", b"\n"), "ghidra": ghidra_version()}
    out = Path(out_path)
    entry = shared_cache.lookup(namespace, key, ins)
    if entry is not None:
        out.write_bytes(restore((entry / PAYLOAD).read_bytes().decode("utf-8")).encode("utf-8"))
        return "cached"
    cjob = job.with_name(job.stem + ".canonical.job")
    cout = out.with_name(out.stem + ".canonical" + out.suffix)
    cjob.write_bytes(("ram %s\nout %s\n%s" % (ram_path, cout.as_posix(), runnable)).encode("utf-8"))
    before = ghidra_state(post_script)
    run_script(post_script, script, cjob, marker)
    after = ghidra_state(post_script)
    text = cout.read_bytes().decode("utf-8")
    out.write_bytes(restore(text).encode("utf-8"))
    if before != after or "changed=true" in before:
        print("%s %s: Ghidra had unsaved changes (%s / %s); the original's output is not kept"
              % (namespace, key, before, after), flush=True)
        return "produced unsaved"
    shared_cache.store(namespace, key, ins,
                       lambda dest: (dest / PAYLOAD).write_bytes(text.encode("utf-8")))
    return "produced"


def run_script(post_script: Callable, script: Path, job: Path, marker: str) -> str:
    console = post_script(script, job.as_posix())
    if marker not in console:
        raise RuntimeError("%s did not complete: %s" % (script.name, console[-800:]))
    return console
