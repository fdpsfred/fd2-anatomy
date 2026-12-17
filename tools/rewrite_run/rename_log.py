"""The log of renames made by vocabulary requests while the stage-3 rewrite runs.

A request may rename an identifier (a game function, a global, a constant) while units are being
rewritten or after they are done. tools/rewrite_run/rename.py changes the main checkout and Ghidra at
once and adds one row here (.scratch/src-ghidra-refine-run/phase3_renames.tsv, columns `old new`, in
the order the renames were made). What was made under the old name follows the log:

- a unit keeps the name it was planned under (first_name): its worktree, branch, work package and
  commit trailers carry it, only its member list has the names of today (plan.py, rewrite.wf.js);
- results a worktree's gates wrote before it was moved onto the rename are carried over when the
  unit is merged (renames_since; merge_queue.py);
- Ghidra is one program for every checkout, so a worktree not yet moved onto a rename reads facts
  from Ghidra that are ahead of its own records: tools/rollcall/ puts the names of the checkout back
  into the facts it collected (behind, translate_back).

A game function may also stop being one: asm evidence shows it is library code, it is given the
library's name and its records are removed (RETIRED, .scratch/src-ghidra-refine-run/phase3_retired.tsv,
columns `unit reason`). A unit committed under such a function's name is no unit of any later
worklist; the plans read the log to tell that from units that changed under committed work
(read_retired).

This module imports nothing of the repository (tools/rollcall/ loads it).
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

RENAMES = Path(".scratch/src-ghidra-refine-run/phase3_renames.tsv")
RENAME_COLS = ["old", "new"]
RETIRED = Path(".scratch/src-ghidra-refine-run/phase3_retired.tsv")
RETIRED_COLS = ["unit", "reason"]


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")


def parse_renames(text: str, where: str = str(RENAMES)) -> list[tuple[str, str]]:
    lines = text.split("\n")
    if lines[0].split("\t") != RENAME_COLS or lines[-1] != "":
        raise ValueError(f"{where}: columns must be {' '.join(RENAME_COLS)}, the file ends with a newline")
    rows = []
    for ln in lines[1:-1]:
        c = ln.split("\t")
        if len(c) != 2 or not all(c) or c[0] == c[1]:
            raise ValueError(f"{where}: bad row {ln!r}")
        rows.append((c[0], c[1]))
    return rows


def read_renames(repo: Path, ref: str | None = None) -> list[tuple[str, str]]:
    """The renames in the order they were made: of the checkout, or of commit `ref` (none when the
    commit has no log)."""
    if ref is None:
        p = repo / RENAMES
        # a checkout may have written the file with CRLF (core.autocrlf); the tools write LF
        text = p.read_bytes().decode("utf-8").replace("\r\n", "\n") if p.is_file() else None
        return parse_renames(text, str(p)) if text is not None else []
    r = _git(repo, "show", f"{ref}:{RENAMES.as_posix()}")
    return parse_renames(r.stdout, f"{ref}:{RENAMES.as_posix()}") if r.returncode == 0 else []


def parse_retired(text: str, where: str = str(RETIRED)) -> list[tuple[str, str]]:
    lines = text.split("\n")
    if lines[0].split("\t") != RETIRED_COLS or lines[-1] != "":
        raise ValueError(f"{where}: columns must be {' '.join(RETIRED_COLS)}, the file ends with a newline")
    rows = []
    for ln in lines[1:-1]:
        c = ln.split("\t")
        if len(c) != 2 or not all(x.strip() for x in c):
            raise ValueError(f"{where}: bad row {ln!r}")
        rows.append((c[0], c[1]))
    if len({u for u, _ in rows}) != len(rows):
        raise ValueError(f"{where}: a unit is listed twice")
    return rows


def read_retired(repo: Path) -> list[tuple[str, str]]:
    """(unit, reason) of every committed unit whose function is no longer a game function (none
    when the checkout has no log)."""
    p = repo / RETIRED
    if not p.is_file():
        return []
    return parse_retired(p.read_bytes().decode("utf-8").replace("\r\n", "\n"), str(p))


def log_rename(repo: Path, old: str, new: str) -> None:
    rows = read_renames(repo) + [(old, new)]
    p = repo / RENAMES
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\t".join(RENAME_COLS) + "\n" + "".join(f"{a}\t{b}\n" for a, b in rows),
                 encoding="utf-8", newline="\n")


def renamed(name: str, renames: list[tuple[str, str]]) -> str:
    """The name of today of what was called name before the first of these renames."""
    for old, new in renames:
        if name == old:
            name = new
    return name


def first_name(name: str, renames: list[tuple[str, str]]) -> str:
    """The name the thing called `name` now had before the first logged rename (a name freed by a
    rename may be given to something else later: the log is walked backwards from now)."""
    for old, new in reversed(renames):
        if new == name:
            name = old
    return name


def _after(had: list, now: list, what: str) -> list[tuple[str, str]]:
    if now[:len(had)] != had:
        raise ValueError(f"{RENAMES.as_posix()}: the log of {what} is not the start of the newer log")
    return now[len(had):]


def renames_since(repo: Path, base: str) -> list[tuple[str, str]]:
    """The renames logged in the checkout that commit `base` does not have yet."""
    return _after(read_renames(repo, base), read_renames(repo), base[:10])


def main_checkout(repo: Path) -> Path:
    """The main working tree of the repository `repo` is a working tree of."""
    r = _git(repo, "worktree", "list", "--porcelain")
    first = next((ln[len("worktree "):] for ln in r.stdout.split("\n") if ln.startswith("worktree ")), None)
    if r.returncode or first is None:
        raise RuntimeError(f"git worktree list failed in {repo}: {r.stderr.strip()}")
    return Path(first).resolve()


def behind(repo: Path) -> list[tuple[str, str]]:
    """The renames the main checkout has (in its files: a rename is in Ghidra before it is committed)
    and the checkout `repo` does not: what Ghidra is ahead of `repo` by. None in the main checkout, and
    none in a checkout whose log is the main checkout's with more rows (a rename tried out in a worktree:
    Ghidra is not ahead of it). Logs that each have rows the other lacks are refused."""
    main = main_checkout(repo)
    if main == repo.resolve():
        return []
    had, now = read_renames(repo), read_renames(main)
    if had[:len(now)] == now:
        return []
    return _after(had, now, str(repo))


def translate_back(directory: Path, renames: list[tuple[str, str]]) -> list[str]:
    """Puts the names from before `renames` back, as whole identifiers, into every .tsv under
    `directory` (facts collected from a Ghidra that is ahead by them). -> the files changed."""
    if not renames:
        return []
    changed = []
    for p in sorted(directory.rglob("*.tsv")):
        t = was = p.read_bytes().decode("utf-8")
        for old, new in reversed(renames):
            t = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(new)}(?![A-Za-z0-9_])", old, t)
        if t != was:
            p.write_bytes(t.encode("utf-8"))
            changed.append(p.relative_to(directory).as_posix())
    return changed
