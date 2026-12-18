"""Names the vocabulary design (stage 2) renamed, in the judges' records written before it.

    python tools/data_design/renames.py [--base REV] [--write] [--out DIR]

The classification records (rebuild_info/records/classify/) and the function-level judgments
(rebuild_info/records/functions/) were written with the names src/ and Ghidra had before stage 2.
This tool finds the names stage 2 took away that those records still use, renames the ones whose
new name is a closed fact, and lists the rest for a judge. It decides no name.

Closed fact (the only renaming the tool does): an address that carries a label in the Ghidra
snapshot of REV (ghidra_snapshot/labels.txt as committed there; default: the commit stage 2
started from, data_rollcall.UINT32_BASE) and a label of another name in the snapshot of HEAD. The
old name is renamed to the new one when the address gained exactly one name, the old name is the
name of nothing today (no label, function or src/ identifier: a name that is in use again cannot
be told from its new use by its spelling) and no other address lost the same name to another new
name. Both snapshots are read from git, never from the working tree.

Text read: the target and note cells of every classification row, and the whole text of every
function-level judgment. A name is matched as a whole identifier, with or without backticks. A
line (for a classification row: its target and note together) that already holds the new name
next to the old one is left alone and listed (a sentence that names both on purpose is the judge's
to keep or change).

Stale identifiers (listed, never changed): every identifier written in backticks that was an
identifier of REV (src/ code, labels, functions, and the type, field and enum member names of the
snapshot) and is none today; a file path in backticks (FILE_PATH) is no identifier. After the label renames these are the names with no closed-fact
successor: fields of a struct that was laid out anew, constants and labels that were removed.

Output (--out, default workspace/data_design/renames/, emptied first):
  renames.tsv    addr old new status        status: rename | reused (old name is in use today)
                                            | ambiguous (the address gained more than one name, or
                                            the old name became different names at two addresses)
  applied.tsv    file line old new          every replacement (made in the files with --write)
  both.tsv       file line old new          lines left alone: they hold the old and the new name
  stale.tsv      file line column identifier context
  report.txt

Exit 1 when a replacement is still to be made (without --write), a line holds both names, or a
stale identifier remains; --write rewrites the files and exits by what remains afterwards.
"""
from __future__ import annotations

import argparse
import collections
import io
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
for _d in ("universe", "evidence", "rollcall", "data_evidence", "data_rollcall"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import data_rollcall as dr  # noqa: E402

R = dr.rollcall
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "data_design" / "renames"
RECORDS = REPO / "rebuild_info" / "records"
SNAPSHOT = "ghidra_snapshot"
CELLS = ("target", "note")           # the cells of a classification row that are text
BACKTICKED = re.compile(r"`([^`]*)`")
# A relative file path written in backticks: no space, at least one '/', every part a file or
# directory name, ending in a file with an extension or in '/'. Its parts are no identifiers. In the
# records a division is written with spaces around '/', and a bare file name (`foo.c`) is spelled
# like a field access (`h.ah`), so neither counts as a path and both are still read for identifiers.
FILE_PATH = re.compile(r"(?:[A-Za-z0-9_.-]+/)+(?:[A-Za-z0-9_.-]*\.[A-Za-z0-9]+)?")
RENAME_COLS = ("addr", "old", "new", "status")
HIT_COLS = ("file", "line", "old", "new")
STALE_COLS = ("file", "line", "column", "identifier", "context")


def git(*args: str, repo: Path = REPO) -> bytes:
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True)
    if r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


def snapshot_text(rev: str, name: str, repo: Path = REPO) -> str:
    return git("show", f"{rev}:{SNAPSHOT}/{name}", repo=repo).decode("utf-8")


def rows_of(text: str) -> list[list[str]]:
    """The ' | ' separated cells of every row of a snapshot file that is neither a comment nor an
    indented continuation."""
    return [[c.strip() for c in l.split(" | ")] for l in text.split("\n")
            if l and not l.startswith("#") and not l[0].isspace()]


def labels(text: str) -> dict[str, set[str]]:
    """address -> the label names on it (labels.txt: address | type | source | primary | name)."""
    out: dict[str, set[str]] = collections.defaultdict(set)
    for c in rows_of(text):
        if len(c) != 5:
            raise ValueError(f"labels.txt: {len(c)} cells in {' | '.join(c)!r}")
        out[c[0]].add(c[4].rsplit("::", 1)[-1])
    return dict(out)


FUNC_NAME = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(")


def function_names(text: str) -> set[str]:
    """The function names of functions.txt (the name before the parameter list of the prototype)."""
    out = set()
    for c in rows_of(text):
        m = FUNC_NAME.search(c[-1])
        if not m:
            raise ValueError(f"functions.txt: no function name in {c[-1]!r}")
        out.add(m.group(1))
    return out


def type_names(text: str) -> set[str]:
    """Type names, field names and enum member names of data_types.txt."""
    out = set()
    for l in text.split("\n"):
        if not l or l.startswith("#"):
            continue
        if not l[0].isspace():
            out.add(l.split(" | ")[0].split(" ", 1)[1].rsplit("/", 1)[-1])
        elif l.lstrip().startswith("+"):
            c = [x.strip() for x in l.split(" | ")]
            if len(c) > 3:
                out.add(c[3])
        elif " = " in l:
            out.add(l.split(" = ")[0].strip())
    return {n for n in out if R.IDENT.fullmatch(n)}


def snapshot_names(rev: str, repo: Path = REPO) -> set[str]:
    lab = labels(snapshot_text(rev, "labels.txt", repo))
    return ({n for ns in lab.values() for n in ns} | function_names(snapshot_text(rev, "functions.txt", repo))
            | type_names(snapshot_text(rev, "data_types.txt", repo)))


def src_identifiers(rev: str, d: Path, repo: Path = REPO) -> set[str]:
    """The identifiers of the code of src/ as committed in rev (extracted under d, inside workspace/)."""
    d = inside_workspace(d)
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", rev, "src", repo=repo))) as tar:
        tar.extractall(d, filter="data")
    return R.code_identifiers(d / "src")


def label_renames(base: dict[str, set[str]], head: dict[str, set[str]], in_use: set[str]) -> list[dict]:
    """One row for every label name of base that its address no longer carries while the address
    carries a name it did not: rename, reused or ambiguous. A name whose address has no new name
    was removed, not renamed, and gets no row."""
    out = []
    for addr in sorted(base):
        gone = sorted(base[addr] - head.get(addr, set()))
        came = sorted(head.get(addr, set()) - base[addr])
        if not gone or not came:
            continue
        for old in gone:
            status = "ambiguous" if len(came) > 1 else "reused" if old in in_use else "rename"
            out.append({"addr": addr, "old": old, "new": " ".join(came), "status": status})
    news = collections.defaultdict(set)
    for r in out:
        news[r["old"]].add(r["new"])
    for r in out:
        if len(news[r["old"]]) > 1:           # one old name, two successors: its spelling does not say which
            r["status"] = "ambiguous"
    return out


def is_file_path(text: str) -> bool:
    return bool(FILE_PATH.fullmatch(text))


def whole(name: str) -> re.Pattern:
    return re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])")


class Renamer:
    """Replaces whole identifiers by the map, all at once (a new name that is another row's old
    name is not renamed again)."""

    def __init__(self, mapping: dict[str, str]):
        self.mapping = mapping
        names = sorted(mapping, key=lambda n: (-len(n), n))
        self.any = re.compile(r"(?<![A-Za-z0-9_])(?:" + "|".join(map(re.escape, names)) + r")(?![A-Za-z0-9_])") \
            if names else None

    def line(self, text: str, around: str | None = None) -> tuple[str, list[tuple[str, str]], list[tuple[str, str]]]:
        """The text with every old name replaced, the (old, new) pairs replaced, and the pairs left
        alone because around (the text itself when not given: the whole of what the text is a part
        of) holds the new name too (then that old name is not replaced)."""
        if self.any is None or not self.any.search(text):
            return text, [], []
        found = sorted(set(self.any.findall(text)))
        both = [(o, self.mapping[o]) for o in found if whole(self.mapping[o]).search(text if around is None else around)]
        skip = {o for o, _ in both}
        done: list[tuple[str, str]] = []

        def sub(m: re.Match) -> str:
            o = m.group()
            if o in skip:
                return o
            done.append((o, self.mapping[o]))
            return self.mapping[o]
        return self.any.sub(sub, text), done, both


def inside_workspace(d: Path) -> Path:
    d = d.resolve()
    if not d.is_relative_to(WORKSPACE):
        raise ValueError(f"output directory must be inside {WORKSPACE}: {d}")
    return d


def record_texts(rec: Path) -> list[Path]:
    return ([p for p in sorted((rec / "classify").glob("*.tsv"))]
            + [p for p in sorted((rec / "functions").glob("*.md")) if p.name != "_index.md"])


def text_cells(path: Path, lines: list[str]):
    """(line index, cell index or None, text) of every piece of judge-written text of a record file:
    the target and note cells of the rows of a classification file (not its column names), every
    line of a function-level judgment."""
    if path.suffix != ".tsv":
        for i, l in enumerate(lines):
            yield i, None, l
        return
    cols = [R.CLASSIFY_COLS.index(c) for c in CELLS]
    head_seen = False
    for i, l in enumerate(lines):
        if l == "":
            continue
        if not head_seen:
            head_seen = True
            continue
        cells = l.rstrip("\r").split("\t")
        for c in cols:
            if c < len(cells):
                yield i, c, cells[c]


def put(lines: list[str], i: int, cell: int | None, text: str) -> None:
    if cell is None:
        lines[i] = text
        return
    body = lines[i].rstrip("\r")
    cells = body.split("\t")
    cells[cell] = text
    lines[i] = "\t".join(cells) + lines[i][len(body):]


def run(rec: Path, renames: list[dict], base_ids: set[str], head_ids: set[str], write: bool) -> dict:
    """Applies the rename rows of status rename to the record texts under rec (in memory; in the
    files with write) and lists the stale identifiers of the result."""
    ren = Renamer({r["old"]: r["new"] for r in renames if r["status"] == "rename"})
    applied, both, stale = [], [], []
    files = 0
    for p in record_texts(rec):
        rel = p.relative_to(rec).as_posix()
        raw = p.read_bytes().decode("utf-8")
        lines = raw.split("\n")
        cells = list(text_cells(p, lines))
        row_text = collections.defaultdict(list)          # a classification row is one line of text
        for i, cell, text in cells:
            row_text[i].append(text)
        for i, cell, text in cells:
            new, done, kept = ren.line(text, "\t".join(row_text[i]))
            applied += [{"file": rel, "line": i + 1, "old": o, "new": n} for o, n in done]
            both += [{"file": rel, "line": i + 1, "old": o, "new": n} for o, n in kept]
            if new != text:
                put(lines, i, cell, new)
            col = "" if cell is None else R.CLASSIFY_COLS[cell]
            for m in BACKTICKED.finditer(new):
                if is_file_path(m.group(1)):
                    continue
                for ident in sorted(set(R.IDENT.findall(R.NUMBER.sub(" ", m.group(1))))):
                    if ident in base_ids and ident not in head_ids:
                        s = max(0, m.start() - 30)
                        stale.append({"file": rel, "line": i + 1, "column": col, "identifier": ident,
                                      "context": new[s:m.end() + 30]})
        out = "\n".join(lines)
        if out != raw and write:
            p.write_bytes(out.encode("utf-8"))
            files += 1
    return {"applied": applied, "both": both, "stale": stale, "files": files}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default=dr.UINT32_BASE, help="the commit stage 2 started from")
    ap.add_argument("--write", action="store_true", help="rewrite the record files")
    ap.add_argument("--out", type=Path, default=WORK, help="output directory inside workspace/ (emptied first)")
    a = ap.parse_args(argv)
    out = inside_workspace(a.out)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    base_lab = labels(snapshot_text(a.base, "labels.txt"))
    head_lab = labels(snapshot_text("HEAD", "labels.txt"))
    head_ids = R.code_identifiers() | R.vendor_header_identifiers() | snapshot_names("HEAD")
    base_ids = src_identifiers(a.base, out / "base") | snapshot_names(a.base)
    renames = label_renames(base_lab, head_lab, head_ids)
    res = run(RECORDS, renames, base_ids, head_ids, a.write)
    R.write_tsv(renames, RENAME_COLS, out / "renames.tsv")
    R.write_tsv(res["applied"], HIT_COLS, out / "applied.tsv")
    R.write_tsv(res["both"], HIT_COLS, out / "both.tsv")
    R.write_tsv(res["stale"], STALE_COLS, out / "stale.tsv")
    status = collections.Counter(r["status"] for r in renames)
    lines = [f"base {a.base}; labels renamed at their address {len(renames)}: "
             + ", ".join(f"{k} {v}" for k, v in sorted(status.items())),
             f"replacements {len(res['applied'])} "
             + (f"written to {res['files']} files" if a.write else "to make (run with --write)"),
             f"lines holding the old and the new name, left alone {len(res['both'])}",
             f"stale identifiers in backticks {len(res['stale'])} "
             f"({len({s['identifier'] for s in res['stale']})} distinct)"]
    for ident, n in collections.Counter(s["identifier"] for s in res["stale"]).most_common():
        lines.append(f"  {n:5} {ident}")
    (out / "report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    sys.stdout.write("\n".join(lines) + "\n")
    print(f"wrote {out / 'report.txt'}, renames.tsv, applied.tsv, both.tsv, stale.tsv")
    pending = bool(res["applied"]) and not a.write
    return 1 if pending or res["both"] or res["stale"] else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
