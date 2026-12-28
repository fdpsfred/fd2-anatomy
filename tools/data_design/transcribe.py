"""The transcription that ends the vocabulary design (stage 2): a dry run, and with --write the records.

    python tools/data_design/transcribe.py [--unit U] [--complete] [--settled] [--out DIR]
    python tools/data_design/transcribe.py --write [--out DIR]

At the end of stage 2 the transcription replaces the neutral `target` of every classification record
(rebuild_info/records/classify/<func>.tsv) that a data object claims with the src/ writing of the
claim ('## 紀錄對應' of rebuild_info/records/data/<unit>.md), in backticks, and keeps the neutral
writing at the end of the record's note behind the marker 【中性寫法】. This tool does that on a copy
under workspace/ and runs the roll-call (tools/rollcall/) on the copy, so that a writing the
roll-call will not accept is found when its unit is committed. Without --write it never writes into
rebuild_info/records/. With --write (which implies --complete) the classification files the dry run
changed are copied over rebuild_info/records/classify/, and only when the dry run has no failure:
what is written is the dry run's copy, byte for byte. The tool never decides a writing: it copies
what the judges wrote.

Records read: the classification records of the working tree and the data records committed in
HEAD plus, with --unit, that unit's working files (unit.py's records_copy, the records unit.py
check reads). Ghidra with FD2.LE open, Ghidra MCP
on 127.0.0.1:8089; the facts come from unit.py's cache (facts_for).

Every claim row whose src/ writing is not '-' is transcribed: the whole target cell becomes
`<src/ writing>` (a literal the judge decided to keep, such as 8 or 0x13, included) and the target
it replaces is appended to the note cell as 【中性寫法】<old target> (after a space when the note is
not empty); no other byte of the copy changes. A record whose target already is that writing is
left as it is, and a note that already holds the marker is not given a second one (a claim whose
writing changed after a transcription), so transcribing transcribed records changes nothing.
Reported, and exit 1 when there is any:

- rows that cannot be transcribed: the key is not the key of a classification record, the key is
  claimed by more than one row, the writing is empty, holds a backtick, a tab or any character
  outside printable ASCII, or the record's line has no target or no note cell;
- the failures of the roll-call (with --overlap, as the data roll-call runs it) on the transcribed
  copy that the records did not have before, with the rule "the whole target is one src/ writing in
  backticks" (--transcribed) on the named_const records that were transcribed; --complete puts that
  rule on every named_const record, so that each one no object claims fails too (the state the end
  of stage 2 requires);
- '## 紀錄對應' tables that are not tables of the three columns.

What each roll-call check does with a transcribed record is in tools/rollcall/_index.md.

--settled is the state the records are kept in after the transcription: besides the above it
fails on a claimed record whose target is not the claimed writing, and on a record of a vocabulary
class (the data roll-call's VOCAB_CLASSES) that no claim row names.

Output (--out, default workspace/data_design/transcribe/<unit, or _head>/, emptied first):
head/records/ (the records read), facts/, records/ (the transcribed copy), transcribed.tsv
(key record line func class old new) and report.txt.

For unit.py check (final stage): dry_run(f.fx, rec, d / "transcribe", base=res.rres) and
unit_failures(result, unit).
"""
from __future__ import annotations

import argparse
import collections
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
for _d in ("universe", "evidence", "rollcall", "data_evidence", "data_rollcall"):
    sys.path.insert(0, str(REPO / "tools" / _d))
import data_rollcall as dr  # noqa: E402

# unit.py (records_copy, facts_for) is imported by main() only, so that unit.py can import this module
R = dr.rollcall
WORKSPACE = REPO / "workspace"
WORK = WORKSPACE / "data_design" / "transcribe"
HEAD_ONLY = "_head"                 # the output folder of a run without --unit
# the record a roll-call failure of checks 3 to 5 is about: "<check>. classify/<file> <key>: ..."
SUBJECT = re.compile(r"^\d+\. classify/\S+ ([MSID]:[0-9a-f]{8}:[RW0-9]+)[: ]")
ROW_COLS = ("key", "record", "line", "func", "class", "old", "new")
TARGET = R.CLASSIFY_COLS.index("target")
NOTE = R.CLASSIFY_COLS.index("note")
NEUTRAL = "【中性寫法】"            # in a note: what follows is the neutral target the transcription replaced
PREFIX = "transcription dry run: "


@dataclass
class Skip:
    """A claim row that cannot be transcribed."""
    file: str                       # data/<unit>.md
    line: int
    key: str
    reason: str

    def message(self) -> str:
        return f"{self.file} line {self.line}: {self.key}: {self.reason}"


@dataclass
class Result:
    rows: list[dict] = field(default_factory=list)        # the transcribed records (ROW_COLS)
    skipped: list[Skip] = field(default_factory=list)
    table_fails: list[str] = field(default_factory=list)  # malformed '## 紀錄對應' tables
    new_fails: list[str] = field(default_factory=list)    # roll-call failures the transcription makes
    released: int = 0
    after: "R.Result | None" = None                       # the roll-call of the transcribed copy
    claimed: set = field(default_factory=set)             # the keys of the claim rows
    recs: dict = field(default_factory=dict)              # the classification records read
    lines: list[str] = field(default_factory=list)

    def failures(self) -> list[str]:
        return [s.message() for s in self.skipped] + self.table_fails + self.new_fails


def inside_workspace(d: Path) -> Path:
    d = d.resolve()
    if not d.is_relative_to(WORKSPACE):
        raise ValueError(f"output directory must be inside {WORKSPACE}: {d}")
    return d


def unwritable(src: str) -> str:
    """Why a src/ writing cannot become a target cell in backticks ("" when it can). A writing is C
    code of src/: printable ASCII; a backtick would end the quoted writing early and a tab the cell."""
    if not src.strip():
        return "no src/ writing"
    if "`" in src:
        return f"the src/ writing {src!r} holds a backtick"
    if "\t" in src:
        return f"the src/ writing {src!r} holds a tab"
    bad = sorted({c for c in src if not " " <= c <= "~"})
    if bad:
        return (f"the src/ writing {src!r} holds characters outside printable ASCII ("
                + ", ".join(f"U+{ord(c):04X}" for c in bad) + "); a src/ writing is code of src/")
    return ""


def plan_of(claims: list, recs: dict[str, dict]) -> tuple[dict, list[Skip]]:
    """key -> the claim to transcribe, and the claim rows that cannot be transcribed. recs: the
    classification records the roll-call read (its Result.recs). A released row ('-') claims
    nothing. A key claimed by more than one row is transcribed from none of them."""
    rows = collections.defaultdict(list)
    for c in claims:
        if c.src != dr.RELEASE:
            rows[c.key].append(c)
    plan, skipped = {}, []
    for key, cs in rows.items():
        for c in cs:
            if key not in recs:
                skipped.append(Skip(c.file, c.line, key, "not the key of a classification record"))
            elif len(cs) > 1:
                others = ", ".join(f"{o.file} line {o.line}" for o in cs if o is not c)
                skipped.append(Skip(c.file, c.line, key, f"also claimed by {others}"))
            elif unwritable(c.src):
                skipped.append(Skip(c.file, c.line, key, unwritable(c.src)))
            else:
                plan[key] = c
    return plan, skipped


def rewrite_classify(classify: Path, plan: dict, recs: dict[str, dict]) -> tuple[list[dict], list[Skip]]:
    """Replaces, in the classification files under classify (a copy inside workspace/), the target
    cell of every planned key with its src/ writing in backticks and appends the replaced target to
    the note cell behind NEUTRAL (unless the note already holds the marker); every other byte
    stays, and a line whose target already is the writing stays whole. Returns the records of the
    planned keys (ROW_COLS; old equals new for the ones left as they are) and the rows whose line
    has no target or no note cell."""
    inside_workspace(classify)
    by_file = collections.defaultdict(dict)
    for key, c in plan.items():
        by_file[recs[key]["_file"]][key] = c
    rows, skipped = [], []
    for name in sorted(by_file):
        todo = dict(by_file[name])
        p = classify / name
        parts = p.read_bytes().decode("utf-8").split("\n")
        head_seen = False
        for i, line in enumerate(parts):
            if line == "":
                continue
            if not head_seen:                      # the first non-empty line is the column names
                head_seen = True
                continue
            body = line.rstrip("\r")
            cells = body.split("\t")
            c = todo.pop(cells[0], None)           # the first row of a key is the roll-call's record
            if c is None:
                continue
            if len(cells) <= NOTE:
                skipped.append(Skip(c.file, c.line, c.key, f"its record in classify/{name} has no "
                                    f"{'target' if len(cells) <= TARGET else 'note'} cell"))
                continue
            old, new = cells[TARGET], f"`{c.src}`"
            if old != new:
                cells[TARGET] = new
                if NEUTRAL not in cells[NOTE]:
                    cells[NOTE] = (cells[NOTE] + " " if cells[NOTE].strip() else "") + NEUTRAL + old
                parts[i] = "\t".join(cells) + line[len(body):]
            rows.append({"key": c.key, "record": c.file, "line": c.line, "func": p.stem,
                         "class": cells[R.CLASSIFY_COLS.index("class")], "old": old, "new": new})
        if todo:
            raise RuntimeError(f"classify/{name}: no row for {sorted(todo)} that the roll-call read there")
        p.write_bytes("\n".join(parts).encode("utf-8"))
    return rows, skipped


def dry_run(fx: "R.Facts", rec_dir: Path, out: Path, headers: set[str] | None = None,
            base: "R.Result | None" = None, complete: bool = False) -> Result:
    """Transcribes a copy of rec_dir into out/records (out inside workspace/; rec_dir is only read)
    and compares the roll-call of the copy with the roll-call of rec_dir. base: the roll-call of
    rec_dir with overlap=True when the caller already has it (the data roll-call's Result.rres).
    complete: the whole-writing rule on every named_const record, not only the transcribed ones.
    Writes out/transcribed.tsv and out/report.txt."""
    out = inside_workspace(out)
    rec_dir = rec_dir.resolve()
    copy = out / "records"
    if copy.is_relative_to(rec_dir) or rec_dir.is_relative_to(copy):
        raise ValueError(f"the copy {copy} and the records {rec_dir} must not hold one another")
    res = Result()
    if base is None:
        base = R.rollcall(fx, rec_dir, set(), headers, overlap=True)
    claims = dr.read_claims(rec_dir, res.table_fails)
    res.released = sum(1 for c in claims if c.src == dr.RELEASE)
    plan, res.skipped = plan_of(claims, base.recs)
    res.claimed, res.recs = {c.key for c in claims}, base.recs
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(rec_dir, copy)
    res.rows, no_cell = rewrite_classify(copy / "classify", plan, base.recs)
    res.skipped.extend(no_cell)
    res.skipped.sort(key=lambda s: (s.file, s.line))
    keys = {r["key"] for r in res.rows}
    res.after = R.rollcall(fx, copy, set(), headers, overlap=True, transcribed=True if complete else keys)
    had = set(base.fails)
    res.new_fails = [x for x in res.after.fails if x not in had]
    report(res, rec_dir, len(claims), complete)
    R.write_tsv(res.rows, ROW_COLS, out / "transcribed.tsv")
    (out / "report.txt").write_text("\n".join(res.lines) + "\n", encoding="utf-8", newline="\n")
    return res


def write_back(src: Path, copy: Path, dest: Path) -> list[str]:
    """Copies every classification file of copy (a dry run's transcribed records/classify) that
    differs from its input in src (the records/classify the dry run read) over the file of that name
    in dest, and returns the names. Nothing is written unless every one of those files in dest still
    holds the bytes the dry run read: the transcription was checked on those bytes only."""
    inside_workspace(copy)
    changed = [p.name for p in sorted(copy.glob("*.tsv")) if p.read_bytes() != (src / p.name).read_bytes()]
    moved = [n for n in changed if not (dest / n).is_file() or (dest / n).read_bytes() != (src / n).read_bytes()]
    if moved:
        raise RuntimeError(f"{dest}: {len(moved)} files are not the ones the dry run read "
                           f"({', '.join(moved[:5])}{', ...' if len(moved) > 5 else ''}); nothing written")
    for n in changed:
        (dest / n).write_bytes((copy / n).read_bytes())
    return changed


def subject(message: str) -> str:
    """The key of the classification record a roll-call failure is about ("" when it names none)."""
    m = SUBJECT.match(message)
    return m.group(1) if m else ""


def unit_failures(res: Result, unit: str) -> list[str]:
    """The failures of a dry run that are the unit's: its rows that cannot be transcribed, its
    malformed table, and the new roll-call failures about a record it transcribed. A new roll-call
    failure about no transcribed record is nobody's in particular and is returned for every unit
    rather than dropped."""
    file = f"data/{unit}.md"
    owner = {r["key"]: r for r in res.rows}
    out = [PREFIX + s.message() for s in res.skipped if s.file == file]
    out += [PREFIX + x for x in res.table_fails if file in x]
    for x in res.new_fails:
        r = owner.get(subject(x))
        if r is None:
            out.append(f"{PREFIX}the roll-call of the transcribed copy fails on no transcribed record: {x}")
        elif r["record"] == file:
            out.append(f"{PREFIX}{file}: after transcribing {r['key']} (line {r['line']}, {r['new']}) the "
                       f"roll-call fails: {x}")
    return out


def unsettled(rows: list[dict]) -> list[str]:
    """One message per transcribed record whose target is not yet its claimed writing: the
    records and the claim tables disagree (the src/ writing of a record was changed on one side
    only), and --write would replace the target."""
    return [f"{r['record']}: {r['key']} (line {r['line']}) claims {r['new']}, "
            f"classify/{r['func']}.tsv has {r['old']}" for r in rows if r["old"] != r["new"]]


def unclaimed(claimed: set, recs: dict[str, dict]) -> list[str]:
    """One message per classification record of a vocabulary class (the data roll-call's
    VOCAB_CLASSES) that no claim row names: a record whose class or target was changed by hand
    after the vocabulary design, with no data object taking it (check 10 of the data roll-call
    with --complete)."""
    return [f"{k} ({r['_func']}, {r['class']}): claimed by no data record"
            for k, r in sorted(recs.items(), key=lambda kv: (kv[1]["_func"], kv[0]))
            if r["class"] in dr.VOCAB_CLASSES and k not in claimed]


def report(res: Result, rec_dir: Path, claims: int, complete: bool) -> None:
    def out(s: str = "") -> None:
        res.lines.append(s)
    out(f"records: {rec_dir.relative_to(REPO).as_posix() if rec_dir.is_relative_to(REPO) else rec_dir.as_posix()}")
    out(f"claim rows {claims}: released {res.released}, transcribed {len(res.rows)} (of them already "
        f"written so {sum(1 for r in res.rows if r['old'] == r['new'])}), not transcribable "
        f"{len(res.skipped)}; malformed claim tables {len(res.table_fails)}")
    per = collections.Counter((r["record"], r["class"]) for r in res.rows)
    for (rec, cls), n in sorted(per.items()):
        out(f"  {rec}: {cls} {n}")
    out(f"whole-writing rule (roll-call --transcribed) on "
        f"{'every named_const record' if complete else 'the transcribed named_const records'}: required "
        f"{res.after.whole_required}, written so {res.after.whole_written}")
    out(f"roll-call failures the transcription makes {len(res.new_fails)} (of {len(res.after.fails)} on the copy)")
    out()
    fails = res.failures()
    out(f"failures {len(fails)}")
    for x in fails:
        out("  FAIL " + x)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--unit", help="also read this unit's working files (as unit.py check does)")
    ap.add_argument("--complete", action="store_true",
                    help="require every named_const record to be transcribed (the end of stage 2)")
    ap.add_argument("--write", action="store_true",
                    help="copy the transcribed classification files over rebuild_info/records/classify/ when "
                         "the dry run has no failure (implies --complete; not with --unit)")
    ap.add_argument("--settled", action="store_true",
                    help="fail when a claimed record's target is not already the claimed writing, or a "
                         "record of a vocabulary class has no claim row (the state rebuild_info/records/ "
                         "is kept in once transcribed; not with --write)")
    ap.add_argument("--out", type=Path, help="output directory inside workspace/ (emptied first)")
    a = ap.parse_args(argv)
    if a.write and a.settled:
        ap.error("--settled checks that nothing is left to write: not with --write")
    if a.write and a.unit is not None:
        ap.error("--write transcribes the committed records: not with --unit")
    sys.path.insert(0, str(HERE))
    import unit as U
    if a.unit is not None and not U.UNIT_NAME.match(a.unit):
        ap.error(f"malformed unit name {a.unit!r}")
    d = inside_workspace(a.out if a.out else WORK / (a.unit or HEAD_ONLY))
    shutil.rmtree(d, ignore_errors=True)
    # without a unit: HEAD's records alone (the empty name is no unit's, so no working file is added)
    rec = U.records_copy(a.unit or "", d / "head")
    if a.unit and not (rec / "data" / f"{a.unit}.md").is_file():
        print(f"FAIL no record data/{a.unit}.md")
        return 1
    f = U.facts_for(d / "facts")
    res = dry_run(f.fx, rec, d, complete=a.complete or a.write)
    sys.stdout.write("\n".join(res.lines) + "\n")
    if a.unit:
        print(f"of them the unit {a.unit}'s: {len(unit_failures(res, a.unit))}")
    print(f"wrote {d / 'report.txt'}, transcribed.tsv; the transcribed copy is {d / 'records'}")
    if res.failures():
        if a.write:
            print("nothing written to rebuild_info/records/: the dry run has failures")
        return 1
    if a.settled:
        left = unsettled(res.rows) + unclaimed(res.claimed, res.recs)
        for x in left:
            print("  FAIL " + x)
        print(f"not settled {len(left)}")
        if left:
            return 1
    if a.write:
        names = write_back(rec / "classify", d / "records" / "classify", U.REPO / U.RECORDS_REL / "classify")
        print(f"wrote {len(names)} files of rebuild_info/records/classify/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
