"""The gate of one applied data-object design: a clean start, the build grade, the Ghidra check.

    python tools/data_design/apply.py begin --unit U   # before editing: clean state, build HEAD, keep its map
    python tools/data_design/apply.py reset            # give up an apply: src/ back to HEAD, check Ghidra
    python tools/data_design/apply.py gate             # after editing src/: build and grade
    python tools/data_design/apply.py ghidra           # after editing Ghidra: what changed against HEAD

Stage 2 (vocabulary design) may change FD2.EXE only by names, or by uninitialised globals moving
within their own modules (rebuild_info/verification.md, the gate table; ticket 31's finding that
Watcom places them by the identifiers of the translation unit). This tool gives the applying agent
the facts for that decision and keeps one apply from leaking into the next; it decides nothing:

begin   refuses (exit 2) when src/, tests/ or tools/src_refine/data/ hold any change or untracked
        file against HEAD. Then checks that Ghidra is in the state HEAD describes and refuses
        (exit 3) when not: Ghidra holds changes no commit describes, and only the orchestrator can
        decide whose they are. The check exports the snapshot into ghidra_snapshot/ (an interrupted
        run is resumed by re-exporting, never by restoring the snapshot) and compares it with HEAD's,
        and compares the digest of Ghidra's references and equates (GhidraState.java; the snapshot
        leaves them out) with the one recorded for HEAD in workspace/data_design/ghidra_state.txt
        (written by unit.py commit; with none recorded for HEAD, a saved Ghidra whose snapshot equals
        HEAD's is recorded, unsaved changes are refused). When everything matches but Ghidra reports
        unsaved changes (an applier that reverted its edits by hand), saves, so the next save of a
        unit holds only that unit's edits. Builds (tools/fd2_build/build_fd2.py), keeps the map and
        the EXE as workspace/data_design/apply/before.map / before.exe and the unit in unit.txt.
reset   after begin: src/, tests/ and tools/src_refine/data/ back to HEAD (tracked files restored,
        untracked files removed; begin made sure there were none before), then the Ghidra check
        of begin (exit 3 when Ghidra differs from HEAD). tools/data_design/ghidra_apply.py rolls
        its own edits back when it fails; what it applied successfully and what the applier did by
        hand through MCP the applier reverts item by item, then runs reset again.
gate    builds again and grades the result:
          identical  FD2.EXE is byte-identical to before.exe
          eqcheck    tools/src_refine/eqcheck.py prints PASS[STRICT] or PASS[RELOC]
          changed    neither: code or data changed; the applier finds the cause in the asm and
                     rewrites the change until it is one of the first two
        then compares the two maps: per module, the data symbols whose neighbours changed (moved),
        and the symbols only in one map; runs tools/oob_index_audit/ and tools/src_refine/
        hash_check.py (their exit codes and output are printed; a crash is a gate failure, not a
        verdict); and lists, for every moved global, the src/ lines that use its address: taking
        it (&), casting it, an array name used other than by indexing, and inline assembly naming
        it (the applier checks each against the adjacency invariant of
        rebuild_info/equivalence/rules.md). Writes gate.txt.
ghidra  exports the snapshot into workspace/data_design/apply/snapshot/ and compares it with HEAD's:
        the files that differ, every function line whose entry changed (old and new, for the
        calling-convention check against rebuild_info/equivalence/watcom_abi.md), whether the
        references and equates differ from HEAD's, and the error bookmarks (exit 1 when there is any).

Exit 0 when the step passed; gate exits 1 for changed or a failed build.
"""
from __future__ import annotations

import argparse
import collections
import difflib
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unit as U  # noqa: E402
sys.path.insert(0, str(U.REPO / "tools" / "fd2_build"))
import wlink_map  # noqa: E402  (the reader of the map's symbol lines)

REPO = U.REPO
WORK = REPO / "workspace" / "data_design" / "apply"
OUT = REPO / "workspace" / "fd2_build" / "exe" / "out"
CLEAN = ("src", "tests", "tools/src_refine/data")
SNAP = "ghidra_snapshot"
DATA_SEG = 2        # the map's segment number of the data object
ARRAY_DECL = re.compile(r"\b([A-Za-z_]\w*)\s*\[[^\]]*\]\s*(?:=|;|,|\[)")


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
    """module -> its data symbols (segment 0002) in address order; a module compiled from src/ is
    its path there (WPP386 writes the drive src/ is mounted as in front of it, WCC386 does not)."""
    mod, out = None, collections.defaultdict(list)
    for s, module in wlink_map.symbols(mp.read_text(encoding="latin-1")):
        if s.seg == DATA_SEG and module:
            out[re.sub(r"^[A-Za-z]:/", "", wlink_map.module_source(module))].append((s.off, s.name))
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


def strip_comments(t: str) -> str:
    t = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), t, flags=re.S)
    return re.sub(r"//[^\n]*", "", t)


def address_uses(names: list[str], src: Path | None = None) -> list[str]:
    """src/ lines that use the address of one of the names: '&name', a cast of it, an array name
    used other than by indexing ('name' not followed by '['; the declaring lines excluded), and a
    line of inline assembly naming it ('[name', 'offset name' or inside a '#pragma aux', whose
    lines continue with a backslash)."""
    src = src or REPO / "src"
    files = sorted(src.rglob("*.[ch]"))
    texts = {p: strip_comments(p.read_text(encoding="utf-8", errors="replace")) for p in files}
    arrays = {n for t in texts.values() for n in ARRAY_DECL.findall(t)} & set(names)
    pats = {}
    for n in names:
        e = re.escape(n)
        alts = [r"&\s*\(?\s*" + e + r"\b", r"\(\s*[A-Za-z_][\w ]*\*+\s*\)\s*&?\s*\(?\s*" + e + r"\b",
                r"\[\s*" + e + r"\b", r"\boffset\s+" + e + r"\b"]
        if n in arrays:
            alts.append(r"(?<![\w.>])" + e + r"\b(?!\s*\[)")
        pats[n] = re.compile("|".join(alts))
    rows = []
    for p, t in texts.items():
        in_asm = False
        for i, ln in enumerate(t.split("\n"), 1):
            if re.match(r"\s*#pragma\s+aux\b", ln):
                in_asm = True
            for n, pat in pats.items():
                hit = pat.search(ln)
                if hit and n in arrays and not re.search(r"[&(\[]|offset", hit.group(0)) \
                        and ARRAY_DECL.search(ln) and n in ARRAY_DECL.findall(ln):
                    hit = None                         # the declaration of the array itself
                if not hit and in_asm and re.search(r"\b" + re.escape(n) + r"\b", ln):
                    hit = True
                if hit:
                    rows.append(f"{n}: {p.relative_to(REPO).as_posix()}:{i}: {ln.strip()}")
            if in_asm and not ln.rstrip().endswith("\\"):
                in_asm = False                         # the last line of the #pragma aux
    return rows


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def dirty() -> str:
    return run("git", "status", "--porcelain", "--untracked-files=all", "--", *CLEAN, check=True).stdout.strip()


def head_snapshot() -> dict[str, str]:
    """HEAD's ghidra_snapshot/*.txt: file name -> content."""
    names = run("git", "ls-tree", "--name-only", "HEAD", f"{SNAP}/", check=True).stdout.split()
    return {n.rsplit("/", 1)[-1]: run("git", "show", f"HEAD:{n}", check=True).stdout
            for n in names if n.endswith(".txt")}


def snapshot_diff(d: Path) -> list[str]:
    """The snapshot files in d that differ from HEAD's (or exist on one side only)."""
    head = head_snapshot()
    now = {p.name: p.read_text(encoding="utf-8") for p in d.glob("*.txt")}
    return sorted(n for n in set(head) | set(now) if head.get(n) != now.get(n))


def ghidra_matches_head() -> tuple[bool, list[str]]:
    """Whether Ghidra is in the state HEAD describes: its snapshot, exported into ghidra_snapshot/
    (re-export, never restore), equals HEAD's, and the digest of its references and equates (which
    the snapshot leaves out) equals the one recorded for HEAD. With no digest recorded for HEAD (a
    fresh workspace/), a saved Ghidra whose snapshot equals HEAD's is taken as HEAD's state and its
    digest recorded; unsaved changes are then refused, since nothing vouches for them. When Ghidra
    matches but has unsaved changes (an applier reverted its edits by hand), it is saved, so the
    next save holds only the next unit's edits."""
    U.export_snapshot(REPO / SNAP)
    diff = snapshot_diff(REPO / SNAP)
    if diff:
        return False, diff
    s = U.ghidra_state(digest=True)
    head = U.head_commit()
    rec = U.recorded_state()
    if rec is None or rec[0] != head:
        if s["changed"]:
            return False, ["unsaved changes, and no digest of references and equates recorded for HEAD"]
        print(f"no digest recorded for HEAD: the saved state (snapshot equal to HEAD's) is recorded "
              f"({s['refs']} references, {s['equates']} equates)")
        U.record_state(head, s["digest"])
        return True, []
    if s["digest"] != rec[1]:
        return False, [f"references or equates (digest {s['digest'][:12]}, HEAD's {rec[1][:12]}; "
                       f"{s['refs']} references, {s['equates']} equates now)"]
    if s["changed"]:
        r = U.post("save_program", {})
        if not r.get("success"):
            raise SystemExit(f"save_program failed: {r}")
        print("Ghidra had unsaved changes whose snapshot, references and equates equal HEAD's: saved")
    return True, []


def refuse_ghidra(diff: list[str]) -> int:
    stat = run("git", "diff", "--stat", "--", SNAP).stdout.strip()
    print(f"REFUSED: Ghidra differs from HEAD in {'; '.join(diff)} (snapshot re-exported into {SNAP}/):\n{stat}\n"
          "Ghidra holds changes no commit describes. If they are this apply's own edits (labels, types, data, "
          "comments, deleted or added references, equates), revert them in Ghidra and run 'apply.py reset' again; "
          "otherwise stop and report (the orchestrator decides whose they are).")
    return 3


def cmd_begin(unit: str) -> int:
    if not U.UNIT_NAME.match(unit):
        raise SystemExit(f"malformed unit name {unit!r}")
    d = dirty()
    if d:
        print(f"REFUSED: these paths differ from HEAD; an earlier apply left them (run 'apply.py reset'):\n{d}")
        return 2
    ok, diff = ghidra_matches_head()
    if not ok:
        return refuse_ghidra(diff)
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    build()
    shutil.copyfile(OUT / "fd2.map", WORK / "before.map")
    shutil.copyfile(OUT / "FD2.EXE", WORK / "before.exe")
    (WORK / "unit.txt").write_text(unit + "\n", encoding="utf-8")
    print(f"begin {unit}: src/ and Ghidra equal HEAD; FD2.EXE sha256 {sha(WORK / 'before.exe')}; map kept in {WORK}")
    return 0


def cmd_reset() -> int:
    if not (WORK / "unit.txt").is_file():
        raise SystemExit("no apply in progress (no unit.txt): reset only undoes an apply that 'begin' started")
    run("git", "checkout", "HEAD", "--", *CLEAN, check=True)
    run("git", "clean", "-f", "-d", "-q", "--", *CLEAN, check=True)
    d = dirty()
    if d:
        raise SystemExit(f"still differing from HEAD after the reset:\n{d}")
    print("src/, tests/ and tools/src_refine/data/ equal HEAD")
    ok, diff = ghidra_matches_head()
    if not ok:
        return refuse_ghidra(diff)
    print("Ghidra equals HEAD")
    return 0


def tail(r: subprocess.CompletedProcess, n: int) -> str:
    out = (r.stdout.strip().split("\n") if r.stdout.strip() else []) + \
          (["stderr: " + x for x in r.stderr.strip().split("\n")] if r.stderr.strip() else [])
    return " | ".join(out[-n:]) or "(no output)"


def cmd_gate() -> int:
    if not (WORK / "before.map").is_file():
        raise SystemExit("no before.map: run 'apply.py begin' before editing src/")
    build()
    lines = []
    broken = []
    exe = OUT / "FD2.EXE"
    if sha(exe) == sha(WORK / "before.exe"):
        grade = "identical"
    else:
        r = run(sys.executable, "tools/src_refine/eqcheck.py")
        m = re.search(r"PASS\[(STRICT|RELOC)\]", r.stdout)
        grade = f"eqcheck PASS[{m.group(1)}]" if m and r.returncode == 0 else "changed"
        lines.append(f"eqcheck (exit {r.returncode}): {tail(r, 3)}")
    h = run(sys.executable, "tools/src_refine/hash_check.py")
    if not h.stdout.strip():
        broken.append("hash_check.py printed nothing")
    lines.append(f"hash_check against the committed baseline (exit {h.returncode}): {tail(h, 2)}")
    lines.append(f"FD2.EXE sha256 {sha(exe)} ({exe.stat().st_size} bytes)")
    mv, gone, new = moved(map_symbols(WORK / "before.map"), map_symbols(OUT / "fd2.map"))
    names = sorted({n for v in mv.values() for n in v})
    lines.append(f"moved data symbols {len(names)} in {len(mv)} modules")
    for mod, v in mv.items():
        lines.append(f"  {mod}: {' '.join(v)}")
    lines.append(f"only before: {' '.join(gone) or '-'}")
    lines.append(f"only after: {' '.join(new) or '-'}")
    o = run(sys.executable, "tools/oob_index_audit/scan_oob_index.py")
    if o.returncode not in (0, 1) or not o.stdout.strip():
        broken.append(f"oob_index_audit exit {o.returncode}")
    lines.append(f"oob_index_audit (exit {o.returncode}): {tail(o, 3)}")
    uses = address_uses(names)
    lines.append(f"address uses of moved globals {len(uses)}:")
    lines.extend("  " + u for u in uses)
    if broken:
        grade = "broken"
        lines.append("BROKEN: " + "; ".join(broken) + " -- a crashed check is no verdict; fix it before grading")
    lines.append(f"grade: {grade}")
    text = "\n".join(lines) + "\n"
    (WORK / "gate.txt").write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    return 0 if grade not in ("changed", "broken") else 1


def function_changes(head: str, now: str) -> list[str]:
    """Function lines (not their indented var lines) that differ between two functions.txt."""
    def entries(t: str) -> dict[str, str]:
        return {ln.split("|", 1)[0].strip(): ln for ln in t.split("\n") if ln and not ln.startswith(("#", " "))}
    a, b = entries(head), entries(now)
    out = []
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            out.append(f"  - {a.get(k, '(none)')}\n  + {b.get(k, '(none)')}")
    return out


def cmd_ghidra() -> int:
    d = WORK / "snapshot"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    U.export_snapshot(d)
    head = head_snapshot()
    diff = snapshot_diff(d)
    print(f"snapshot files differing from HEAD: {', '.join(diff) or '-'}")
    for n in diff:
        a = head.get(n, "").split("\n")
        b = (d / n).read_text(encoding="utf-8").split("\n") if (d / n).is_file() else []
        nd = sum(1 for x in difflib.unified_diff(a, b, lineterm="", n=0) if x[:1] in "+-" and x[:3] not in ("+++", "---"))
        print(f"  {n}: {nd} changed lines")
    fc = function_changes(head.get("functions.txt", ""), (d / "functions.txt").read_text(encoding="utf-8"))
    print(f"function entries changed {len(fc)} (check each calling convention against "
          f"rebuild_info/equivalence/watcom_abi.md):")
    for x in fc:
        print(x)
    s = U.ghidra_state(digest=True)
    rec = U.recorded_state()
    same = rec is not None and rec[0] == U.head_commit() and rec[1] == s["digest"]
    print(f"references and equates: {s['refs']} references, {s['equates']} equates; "
          + ("the same as HEAD's" if same else "differ from HEAD's (expected only when the apply list adds or "
             "deletes references or equates)" if rec and rec[0] == U.head_commit() else "no digest recorded for HEAD"))
    bad = U.error_bookmarks(d)
    print(f"error bookmarks {len(bad)}")
    for x in bad:
        print("  " + x)
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=("begin", "reset", "gate", "ghidra"))
    ap.add_argument("--unit", help="begin: the unit being applied")
    a = ap.parse_args(argv)
    if a.cmd == "begin":
        if not a.unit:
            ap.error("begin needs --unit")
        return cmd_begin(a.unit)
    return {"reset": cmd_reset, "gate": cmd_gate, "ghidra": cmd_ghidra}[a.cmd]()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
