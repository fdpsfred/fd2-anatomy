"""Transcribe a rename approved by a vocabulary request into src/, the records, the lists and Ghidra.

    python tools/rewrite_run/rename.py OLD NEW [--repo DIR] [--ghidra apply|skip|probe] [--probe-out DIR]
    python tools/rewrite_run/rename.py --list FILE [the same options]

--list renames many names in one step, all or nothing: FILE has one `OLD NEW [text]` per line (blank
lines and # comments aside); `text` marks a name Ghidra does not have (a macro, a parameter, a local).
No name may be an OLD twice, a NEW twice, or both.

The reviewer changes the meaning; this script only carries one name to another, as a whole
identifier, everywhere it is written (it decides nothing, and refuses when NEW is already used):

- src/ (every file) and tests/ (every text file except the two function lists below; the file
  tests/emu/OLD.md, rebuild_info/records/kb/tests/emu/OLD.md are renamed too);
- rebuild_info/records/ (every file except requests/, whose records state both names of a rename
  and stay as written; the files named after a function, classify/OLD.tsv, functions/OLD.md,
  review/OLD.md, emulation/OLD.md, are renamed too);
- .scratch/src-ghidra-refine-run/phase3_renames.tsv (old new): one row, the log the plan, the
  workflow, the merge queue and the roll-call of worktrees follow (rename_log.py);
- the function lists keyed by name: tools/fd2_play/golden_cov.py rename and tools/wgd/cases.py
  rename (a name the lists do not have changes nothing there);
- Ghidra (tools/rewrite_run/GhidraSync.java, one transaction): every symbol, /fd2 data type, /fd2
  struct or union field and /fd2 enum member named OLD, and OLD in every comment. --ghidra skip leaves Ghidra; probe makes the
  change, collects tools/ghidra_align/AlignFacts.java facts of the changed program into --probe-out
  and rolls everything back (tests). Ghidra is changed only from the main checkout, inside the
  Ghidra queue's lock (workspace/rewrite_run/ghidra.lock). It is not saved here: whoever runs the
  rename saves it.

What it does not reach it lists: every other tracked file that still writes OLD as a whole
identifier (tools/ and their test data, pages outside the records), one `left FILE:LINES` line
each. Whether such a place is a live name to change or a fixture or a quotation to keep is the
reviewer's decision, place by place. Not listed: requests/, the function lists, .scratch/ and
ghidra_snapshot/ (re-exported from Ghidra).

Prints every file changed. Exit 0 when done, 2 when refused (nothing changed), 1 when a step
failed: after the files changed (the message says what to revert), or before that when Ghidra
cannot be reached (a traceback, nothing changed).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rewrite_common as C  # noqa: E402
import ghidra_sync as GS  # noqa: E402

REPO = C.REPO
IDENT = re.compile(r"^[A-Za-z_]\w*$")
NAMED_FILES = tuple("rebuild_info/records/" + f for f in
                    ("classify/{}.tsv", "functions/{}.md", "review/{}.md", "emulation/{}.md",
                     "kb/tests/emu/{}.md")) + ("tests/emu/{}.md",)
LIST_DIRS = ("tests/wgd/blocks", "tests/play/functions")
KEPT_DIRS = ("rebuild_info/records/requests/",)   # request records name the old and the new name
TEXT_SUFFIXES = {".c", ".h", ".md", ".tsv", ".txt", ".json", ".asm", ".inc", ".S", ".s", ".lnk", ".py", ""}


def files(repo: Path) -> list[Path]:
    out = []
    for top in ("src", "tests", "rebuild_info/records"):
        for p in sorted((repo / top).rglob("*")):
            rel = p.relative_to(repo).as_posix()
            if p.is_file() and p.suffix in TEXT_SUFFIXES and not rel.startswith(LIST_DIRS + KEPT_DIRS):
                out.append(p)
    return out


def word(name: str) -> re.Pattern:
    return re.compile(rf"(?<![A-Za-z0-9_]){re.escape(name)}(?![A-Za-z0-9_])")


def text_of(p: Path) -> str | None:
    try:
        return p.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        return None


class Refused(SystemExit):
    """Refused before anything changed (exit 2); any other SystemExit is a failure after the
    files changed (exit 1)."""


def rename_text(old: str, new: str, repo: Path) -> list[str]:
    return rename_text_all([(old, new)], repo)


def any_word(names) -> re.Pattern:
    return re.compile(r"(?<![A-Za-z0-9_])(?:" + "|".join(sorted(map(re.escape, names), key=len, reverse=True))
                      + r")(?![A-Za-z0-9_])")


def rename_text_all(pairs: list[tuple[str, str]], repo: Path) -> list[str]:
    """Whole-identifier replacement; refuses (before writing anything) when a new name is already
    written anywhere, the two function lists included, or a file named after a new name exists."""
    to = dict(pairs)
    w_old, w_new = any_word(to), any_word(to.values())
    for d in LIST_DIRS:
        for p in sorted((repo / d).rglob("*")) if (repo / d).is_dir() else []:
            if p.is_file() and (m := w_new.search(p.read_text(encoding="utf-8"))):
                raise Refused(f"refused: {m.group()} is already written in {p.relative_to(repo).as_posix()}")
    todo = []
    for p in files(repo):
        t = text_of(p)
        if t is None:
            continue
        if m := w_new.search(t):
            raise Refused(f"refused: {m.group()} is already written in {p.relative_to(repo).as_posix()}")
        if w_old.search(t):
            todo.append((p, w_old.sub(lambda m: to[m.group()], t)))
    moves = [(repo / f.format(old), repo / f.format(new)) for old, new in pairs for f in NAMED_FILES
             if (repo / f.format(old)).is_file()]
    for _, b in moves:
        if b.exists():
            raise Refused(f"refused: {b.relative_to(repo).as_posix()} exists")
    changed = []
    for p, t in todo:
        p.write_bytes(t.encode("utf-8"))
        changed.append(p.relative_to(repo).as_posix())
    for a, b in moves:
        C.git(repo, "mv", str(a), str(b))
        changed.append(f"{a.relative_to(repo).as_posix()} -> {b.relative_to(repo).as_posix()}")
    # units, worktrees and results made under the old name follow the log (rename_log.py)
    for old, new in pairs:
        C.log_rename(repo, old, new)
    changed.append(C.RENAMES.as_posix())
    return changed


LEFT_SKIP = KEPT_DIRS + tuple(d + "/" for d in LIST_DIRS) + (".scratch/", "ghidra_snapshot/")


def left(old: str, repo: Path) -> list[str]:
    return left_all([old], repo)


def left_all(olds: list[str], repo: Path) -> list[str]:
    """`file:lines` of every tracked file outside files(repo) that writes one of olds as a whole
    identifier (see the module docstring)."""
    mine = {p.relative_to(repo).as_posix() for p in files(repo)}
    w, out = any_word(olds), []
    for rel in C.git(repo, "ls-files", "-z").stdout.split("\0"):
        if not rel or rel in mine or rel.startswith(LEFT_SKIP) or not (repo / rel).is_file():
            continue
        t = text_of(repo / rel)
        if t is None or not w.search(t):
            continue
        lines = [str(k) for k, ln in enumerate(t.splitlines(), 1) if w.search(ln)]
        if lines:
            out.append(f"{rel}:{','.join(lines)}")
    return sorted(out)


def rename_lists(old: str, new: str, repo: Path) -> list[str]:
    out = []
    for script, lists in (("tools/fd2_play/golden_cov.py", "tests/play/functions"), ("tools/wgd/cases.py", "tests/wgd/blocks")):
        d = repo / lists
        if not d.is_dir() or not any(word(old).search(p.read_text(encoding="utf-8")) for p in d.rglob("*") if p.is_file()):
            continue
        r = subprocess.run([sys.executable, str(repo / script), "rename", old, new], cwd=repo, capture_output=True,
                           text=True, encoding="utf-8")
        if r.returncode:
            raise SystemExit(f"{script} rename failed: {(r.stdout + r.stderr)[-1500:]}")
        out.append(lists)
    return out


def rename(old: str, new: str, repo: Path = REPO, ghidra: str = "apply", probe_out: Path | None = None,
           probe_only: list[str] | None = None) -> dict:
    return rename_all([(old, new)], repo, ghidra, probe_out, probe_only)


def rename_all(pairs: list[tuple[str, str]], repo: Path = REPO, ghidra: str = "apply",
               probe_out: Path | None = None, probe_only: list[str] | None = None,
               text_only: frozenset[str] = frozenset()) -> dict:
    """probe_only: the functions whose facts the probe collects (types and globals always all).
    text_only: the old names Ghidra does not have. Ghidra is touched only inside the Ghidra queue's lock."""
    for old, new in pairs:
        if not (IDENT.match(old) and IDENT.match(new)) or old == new:
            raise Refused(f"refused: two different identifiers are needed: {old!r} {new!r}")
    names = [n for p in pairs for n in p]
    if not pairs or len(set(names)) != len(names):
        raise Refused("refused: a name is given twice: "
                      + ", ".join(sorted({n for n in names if names.count(n) > 1})))
    olds = [old for old, _ in pairs]

    def text() -> dict:
        return {"text": rename_text_all(pairs, repo), "lists": sorted({d for p in pairs for d in rename_lists(*p, repo)}),
                "left": left_all(olds, repo)}

    op = [{"op": "rename", "source": "rename.py", "old": old, "new": new} for old, new in pairs if old not in text_only]
    if ghidra == "skip" or not op:
        return {"ghidra": None, **text()}
    d = C.WORKSPACE / "rewrite_run" / "rename"
    with C.locked(f"rename:{olds[0]}", "ghidra-lock", C.WORKSPACE / "rewrite_run" / "ghidra.lock"):
        # Ghidra first: a name Ghidra does not have stops everything before any file changes
        res = GS.run_ops(op, "trial", d)
        if res["problems"]:
            raise Refused("refused by Ghidra: " + "; ".join(res["problems"]))
        out = text()
        mode = "probe" if ghidra == "probe" else "apply"
        res = GS.run_ops(op, mode, d, probe_out, probe_only)
        if res["problems"] or (mode == "apply" and not res["committed"]):
            raise SystemExit("Ghidra rename failed after the files changed (revert them): " + "; ".join(res["problems"]))
        out["ghidra"] = res["changes"]
    return out


def read_list(path: Path) -> tuple[list[tuple[str, str]], frozenset[str]]:
    pairs, text_only = [], set()
    for k, ln in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        c = ln.split()
        if not c or c[0].startswith("#"):
            continue
        if len(c) not in (2, 3) or c[2:] not in ([], ["text"]):
            raise Refused(f"refused: {path}:{k} is not `OLD NEW [text]`: {ln}")
        pairs.append((c[0], c[1]))
        if len(c) == 3:
            text_only.add(c[0])
    return pairs, frozenset(text_only)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("old", nargs="?")
    ap.add_argument("new", nargs="?")
    ap.add_argument("--list", type=Path)
    ap.add_argument("--repo", type=Path, default=REPO)
    ap.add_argument("--ghidra", choices=("apply", "skip", "probe"), default="apply")
    ap.add_argument("--probe-out", type=Path)
    a = ap.parse_args(argv)
    if a.ghidra == "probe" and not a.probe_out:
        ap.error("--ghidra probe needs --probe-out")
    if bool(a.list) == bool(a.old) or bool(a.old) != bool(a.new):
        ap.error("give OLD and NEW, or --list FILE")
    try:
        pairs, text_only = read_list(a.list) if a.list else ([(a.old, a.new)], frozenset())
        r = rename_all(pairs, a.repo.resolve(), a.ghidra, a.probe_out, text_only=text_only)
    except Refused as e:
        print(e)
        return 2
    except SystemExit as e:
        print(e)
        return 1
    for f in r["text"]:
        print(f"changed {f}")
    for f in r["lists"]:
        print(f"list {f}")
    for g in r["ghidra"] or []:
        print(f"ghidra {g}")
    for f in r["left"]:
        print(f"left {f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
