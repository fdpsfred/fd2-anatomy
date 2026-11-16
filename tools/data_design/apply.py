"""The gate of one applied data-object design: build, grade the change, list moved globals.

    python tools/data_design/apply.py begin      # before editing src/: build HEAD, keep its map
    python tools/data_design/apply.py gate       # after editing src/: build and grade

Stage 2 (vocabulary design) may change FD2.EXE only by names, or by uninitialised globals moving
within their own modules (rebuild_info/verification.md, the gate table; ticket 31's finding that
Watcom places them by the identifiers of the translation unit). This tool gives the applying agent
the facts for that decision; it decides nothing:

begin  refuses when src/, tests/ or tools/src_refine/data/ differ from HEAD (the applier starts
       from a clean tree), builds (tools/fd2_build/build_fd2.py) and keeps the map and the EXE as
       workspace/data_design/apply/before.map / before.exe.
gate   builds again and grades the result:
         identical  FD2.EXE is byte-identical to before.exe (and hash_check.py's verdict is printed)
         eqcheck    tools/src_refine/eqcheck.py prints PASS[STRICT] or PASS[RELOC]
         changed    neither: code or data changed; the applier finds the cause in the asm and
                    rewrites the change until it is one of the first two
       then compares the two maps: per module, the data symbols whose neighbours changed (moved),
       and the symbols only in one map; runs tools/oob_index_audit/ and prints, for every moved
       global, the src/ lines that take its address or cast it (the applier checks each against
       the adjacency invariant of rebuild_info/equivalence/rules.md). Writes gate.txt.

Exit 0 for identical / eqcheck, 1 for changed or a failed build.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WORK = REPO / "workspace" / "data_design" / "apply"
OUT = REPO / "workspace" / "fd2_build" / "exe" / "out"
CLEAN = ("src", "tests", "tools/src_refine/data")
SYM = re.compile(r"^(0002):([0-9a-f]{8})[+s* ]*\s+(\S+)\s*$")


def run(*cmd: str, check: bool = False) -> subprocess.CompletedProcess:
    r = subprocess.run(list(cmd), cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        raise SystemExit(f"{' '.join(cmd)} failed ({r.returncode}):\n{r.stdout[-3000:]}{r.stderr[-3000:]}")
    return r


def build() -> None:
    r = run(sys.executable, "tools/fd2_build/build_fd2.py")
    if r.returncode:
        raise SystemExit(f"build failed ({r.returncode}):\n{r.stdout[-4000:]}{r.stderr[-2000:]}")


def map_symbols(mp: Path) -> dict[str, list[str]]:
    """module -> its data symbols (segment 0002) in address order."""
    mod, out = None, collections.defaultdict(list)
    for ln in mp.read_text(encoding="latin-1").split("\n"):
        m = re.match(r"Module: .*\((.*)\)\s*$", ln)
        if m:
            mod = m.group(1).replace("\\", "/")
            continue
        if ln.startswith("Module:"):
            mod = ln.split(":", 1)[1].strip()
            continue
        m = SYM.match(ln)
        if m and mod:
            out[mod].append((int(m.group(2), 16), m.group(3)))
    return {k: [n for _, n in sorted(v)] for k, v in out.items()}


def moved(before: dict[str, list[str]], after: dict[str, list[str]]) -> tuple[dict, list[str], list[str]]:
    """Per module, the symbols (common to both maps) whose neighbours changed; symbols only before;
    symbols only after."""
    out = {}
    nb = {n for v in before.values() for n in v}
    na = {n for v in after.values() for n in v}
    for mod in sorted(set(before) | set(after)):
        common = set(before.get(mod, [])) & set(after.get(mod, []))
        b = [n for n in before.get(mod, []) if n in common]
        a = [n for n in after.get(mod, []) if n in common]

        def nbrs(seq):
            return {n: (seq[i - 1] if i else None, seq[i + 1] if i + 1 < len(seq) else None) for i, n in enumerate(seq)}
        nbb, nba = nbrs(b), nbrs(a)
        m = [n for n in a if nbb[n] != nba[n]]
        if m:
            out[mod] = m
    return out, sorted(nb - na), sorted(na - nb)


def address_uses(names: list[str]) -> list[str]:
    """src/ lines that take the address of, or cast, one of the names."""
    rows = []
    pats = {n: re.compile(r"&\s*\(?\s*" + re.escape(n) + r"\b|\(\s*[A-Za-z_][\w ]*\*+\s*\)\s*&?\s*" + re.escape(n) + r"\b")
            for n in names}
    for p in sorted((REPO / "src").rglob("*.[ch]")):
        for i, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
            for n, pat in pats.items():
                if pat.search(ln):
                    rows.append(f"{n}: {p.relative_to(REPO).as_posix()}:{i}: {ln.strip()}")
    return rows


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def cmd_begin() -> int:
    dirty = run("git", "status", "--porcelain", "--", *CLEAN, check=True).stdout.strip()
    if dirty:
        raise SystemExit(f"these paths differ from HEAD; begin from a clean tree:\n{dirty}")
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    build()
    shutil.copyfile(OUT / "fd2.map", WORK / "before.map")
    shutil.copyfile(OUT / "FD2.EXE", WORK / "before.exe")
    print(f"before: FD2.EXE sha256 {sha(WORK / 'before.exe')}; map kept in {WORK}")
    return 0


def cmd_gate() -> int:
    if not (WORK / "before.map").is_file():
        raise SystemExit("no before.map: run 'apply.py begin' before editing src/")
    build()
    lines = []
    exe = OUT / "FD2.EXE"
    if sha(exe) == sha(WORK / "before.exe"):
        grade = "identical"
    else:
        r = run(sys.executable, "tools/src_refine/eqcheck.py")
        m = re.search(r"PASS\[(STRICT|RELOC)\]", r.stdout)
        grade = f"eqcheck PASS[{m.group(1)}]" if m and r.returncode == 0 else "changed"
        lines.append("eqcheck: " + r.stdout.strip().split("\n")[-1])
    h = run(sys.executable, "tools/src_refine/hash_check.py")
    lines.append("hash_check (against the committed baseline): " + (h.stdout.strip().split("\n") or [""])[-1])
    lines.append(f"FD2.EXE sha256 {sha(exe)} ({exe.stat().st_size} bytes)")
    mv, gone, new = moved(map_symbols(WORK / "before.map"), map_symbols(OUT / "fd2.map"))
    names = sorted({n for v in mv.values() for n in v})
    lines.append(f"moved data symbols {len(names)} in {len(mv)} modules")
    for mod, v in mv.items():
        lines.append(f"  {mod}: {' '.join(v)}")
    lines.append(f"only before: {' '.join(gone) or '-'}")
    lines.append(f"only after: {' '.join(new) or '-'}")
    o = run(sys.executable, "tools/oob_index_audit/scan_oob_index.py")
    lines.append("oob_index_audit: " + " | ".join(o.stdout.strip().split("\n")[-3:]))
    uses = address_uses(names)
    lines.append(f"address-taking or casting uses of moved globals {len(uses)}:")
    lines.extend("  " + u for u in uses)
    lines.append(f"grade: {grade}")
    text = "\n".join(lines) + "\n"
    (WORK / "gate.txt").write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    return 0 if grade != "changed" else 1


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("begin", "gate"))
    a = ap.parse_args(argv)
    return cmd_begin() if a.cmd == "begin" else cmd_gate()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
