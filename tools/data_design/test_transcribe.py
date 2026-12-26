"""Tests of tools/data_design/transcribe.py against the running Ghidra (FD2.LE on 127.0.0.1:8089).

    python tools/data_design/test_transcribe.py

Output goes to workspace/data_design/test_transcribe/, emptied first; only what the tests wrote is
read back. The facts come from unit.py's cache under its lock (one collection at a time). Ghidra is
only read. rebuild_info/records/ is only read: the injected errors are made on copies in the test
directory, and the tests compare the records byte by byte before and after the dry runs.

The records the dry run is tested on are HEAD's with the transcription undone (every classification
row is given back the neutral target its note keeps: HEAD's records are transcribed, and every
vocabulary record is claimed) and with the data records of UNITS only: the other units' claims are
left out, so that their records are free for the injected claims. They are HEAD's, not those of a
commit from before the transcription, because the facts come from Ghidra of today. HEAD's own records
are tested for what must stay true of them: transcribing them again changes nothing.
"""
from __future__ import annotations

import contextlib
import io
import re
import shutil
import subprocess
import sys
import tarfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import transcribe as T  # noqa: E402
import unit as U  # noqa: E402

dr = T.dr
R = T.R
REPO = U.REPO
RECORDS = REPO / "rebuild_info" / "records"
TEST = REPO / "workspace" / "data_design" / "test_transcribe"
# the units committed when the dry run was built; each must transcribe with no failure
UNITS = ("runtime_char", "data_fd2_battle_spell_bit_mask_lookup_table", "consts_bgm_track")
NOTE = T.NOTE
MARKER = "【中性寫法】"
CLAIM_HEAD = "## 紀錄對應"
CLAIM_TABLE = CLAIM_HEAD + "\n\n| key | src/ 寫法 | 說明 |\n| --- | --- | --- |\n"
LITERAL = re.compile(r"`(?:0[xX][0-9a-fA-F]+|\d+)`")
NO_NAME = "NO_SUCH_NAME_XYZ"


def fresh(name: str) -> Path:
    d = TEST / name
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    return d


def files_under(d: Path) -> dict[str, bytes]:
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}


def neutral_records(d: Path) -> Path:
    """rebuild_info/records/ of HEAD under d, the transcription undone (without the tool) and with
    the data records of UNITS only. A row written after the transcription may hold its claim's
    writing from the start and keep no neutral target: it is given one."""
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    # the blobs as committed: no end-of-line conversion on the way out
    blob = subprocess.run(["git", "-c", "core.autocrlf=false", "archive", "--format=tar", "HEAD", "rebuild_info/records"], cwd=REPO,
                          capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
        tar.extractall(d, filter="data")
    rec = d / "rebuild_info" / "records"
    claims = {}
    for p in (rec / "data").glob("*.md"):
        claims.update((k, f"`{s}`") for k, s in claim_rows(p) if s != "-")
        if p.stem not in UNITS and p.name != "_index.md":
            p.unlink()
    for p in (rec / "classify").glob("*.tsv"):
        lines = p.read_bytes().decode("utf-8").split("\n")
        for i, l in enumerate(lines):
            cells = l.split("\t")
            if len(cells) > NOTE and MARKER in cells[NOTE]:
                note, cells[2] = cells[NOTE].split(MARKER, 1)
                cells[NOTE] = note.removesuffix(" ")
                lines[i] = "\t".join(cells)
            elif len(cells) > NOTE and cells[2] == claims.get(cells[0]):
                cells[2] += " 的值"
                lines[i] = "\t".join(cells)
        p.write_bytes("\n".join(lines).encode("utf-8"))
    return rec


def transcribed_cells(cells: list[str], src: str) -> list[str]:
    """A classification row after its target is transcribed to src, written without the tool."""
    out = list(cells)
    out[2] = f"`{src}`"
    out[NOTE] = (cells[NOTE] + " " if cells[NOTE].strip() else "") + MARKER + cells[2]
    return out


def claim_rows(md: Path) -> list[tuple[str, str]]:
    """(key, src/ writing) of every row under '## 紀錄對應', read without the tool's parser."""
    lines = md.read_text(encoding="utf-8").split("\n")
    if CLAIM_HEAD not in lines:
        return []
    out = []
    for l in lines[lines.index(CLAIM_HEAD) + 1:]:
        if l.startswith("## "):
            break
        if l.startswith("|") and not re.match(r"^\|\s*(key\s*\||-{3,})", l):
            cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", l.strip()[1:-1])]
            out.append((cells[0], cells[1]))
    return out


def classify_cells(rec: Path) -> dict[str, tuple[str, list[str]]]:
    """key -> (file, cells) of every classification row of a records directory."""
    out = {}
    for p in sorted((rec / "classify").glob("*.tsv")):
        for l in p.read_text(encoding="utf-8").split("\n")[1:]:
            if l:
                cells = l.split("\t")
                out.setdefault(cells[0], (p.name, cells))
    return out


def quiet_main(args: list[str]) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = T.main(args)
    return rc, buf.getvalue()


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if hasattr(Base, "_shared"):
            for k, v in Base._shared.items():
                setattr(cls, k, v)
            return
        shutil.rmtree(TEST, ignore_errors=True)
        TEST.mkdir(parents=True)
        repo_before = files_under(RECORDS)
        f = U.facts_for(TEST / "facts")
        head = neutral_records(TEST / "neutral")            # HEAD's records untranscribed, the claims of UNITS only
        head_before = files_under(head)
        headers = R.header_identifiers()
        base = R.rollcall(f.fx, head, set(), headers, overlap=True)
        res = T.dry_run(f.fx, head, TEST / "real", headers, base)
        listed = {k for p in sorted((head / "data").glob("*.md")) for k, _ in claim_rows(p)}
        Base._shared = {"f": f, "head": head, "headers": headers, "base": base, "res": res, "listed": listed,
                        "repo_before": repo_before, "head_before": head_before}
        for k, v in Base._shared.items():
            setattr(cls, k, v)

    def free(self, cls_name: str, n: int = 1) -> list[str]:
        """Classification keys of a class that no committed unit lists."""
        ks = sorted(k for k, r in self.base.recs.items() if r["class"] == cls_name and k not in self.listed)
        self.assertGreaterEqual(len(ks), n)
        return ks[:n]


class Real(Base):
    """The committed units."""

    def test_committed_units_transcribe_with_no_failure(self):
        done = set(U.committed_units())
        self.assertLessEqual(set(UNITS), done)
        self.assertEqual(self.res.failures(), [])
        self.assertEqual(self.res.skipped, [])
        self.assertEqual(self.res.new_fails, [])
        for u in UNITS:
            with self.subTest(unit=u):
                self.assertTrue(any(r["record"] == f"data/{u}.md" for r in self.res.rows))
                self.assertEqual(T.unit_failures(self.res, u), [])

    def test_every_claim_is_transcribed_and_nothing_else_changes(self):
        want, released = {}, []        # a key may be released by two records, each on its own row
        for p in sorted((self.head / "data").glob("*.md")):
            for key, src in claim_rows(p):
                if src == "-":
                    released.append(key)
                else:
                    self.assertNotIn(key, want)
                    want[key] = src
        self.assertTrue(want and released)
        self.assertEqual(self.res.released, len(released))
        self.assertEqual({r["key"]: r["new"] for r in self.res.rows}, {k: f"`{s}`" for k, s in want.items()})
        out = files_under(TEST / "real" / "records")
        self.assertEqual(sorted(out), sorted(self.head_before))
        changed = 0
        for name, data in self.head_before.items():
            if not name.startswith("classify/"):
                self.assertEqual(out[name], data, name)
                continue
            a, b = data.split(b"\n"), out[name].split(b"\n")
            self.assertEqual(len(a), len(b), name)
            for la, lb in zip(a, b):
                ca, cb = la.decode("utf-8").split("\t"), lb.decode("utf-8").split("\t")
                if ca[0] in want and la != a[0]:
                    self.assertEqual(cb, transcribed_cells(ca, want[ca[0]]), ca[0])
                    self.assertTrue(ca[2] and ca[2] != cb[2], ca[0])
                    self.assertTrue(cb[NOTE].endswith(T.NEUTRAL + ca[2]), ca[0])
                    changed += 1
                else:
                    self.assertEqual(lb, la, name)
        self.assertEqual(changed, len(want))
        self.assertEqual(T.NEUTRAL, MARKER)
        # both shapes of a note were met: empty (the marker starts the cell) and not empty
        notes = [classify_cells(TEST / "real" / "records")[k][1][NOTE] for k in want]
        self.assertTrue(any(n.startswith(T.NEUTRAL) for n in notes))
        self.assertTrue(any(not n.startswith(T.NEUTRAL) and f" {T.NEUTRAL}" in n for n in notes))
        self.assertTrue(all(n.count(T.NEUTRAL) == 1 for n in notes))

    def test_transcribing_again_changes_nothing(self):
        once = TEST / "real" / "records"
        res = T.dry_run(self.f.fx, once, fresh("again"), self.headers)
        self.assertEqual(res.failures(), [])
        self.assertEqual(files_under(TEST / "again" / "records"), files_under(once))
        self.assertEqual({r["key"] for r in res.rows}, {r["key"] for r in self.res.rows})
        self.assertTrue(all(r["old"] == r["new"] for r in res.rows))
        self.assertIn(f"already written so {len(res.rows)})", "\n".join(res.lines))
        self.assertIn("already written so 0)", "\n".join(self.res.lines))

    def test_a_changed_writing_replaces_the_target_and_keeps_the_one_marker(self):
        # after a transcription a judge renames what a claim writes: the target follows, the note stays
        d = fresh("renamed")
        rec = d / "in"
        shutil.copytree(TEST / "real" / "records", rec)
        row = next(r for r in self.res.rows if r["class"] == "named_const" and not LITERAL.fullmatch(r["new"]))
        md = rec / row["record"]
        lines = md.read_text(encoding="utf-8").split("\n")
        self.assertIn(row["key"], lines[row["line"] - 1])
        cells = lines[row["line"] - 1].split("|")
        cells[2] = " sizeof(runtime_char) "
        lines[row["line"] - 1] = "|".join(cells)
        md.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        res = T.dry_run(self.f.fx, rec, d / "out", self.headers)
        self.assertEqual(res.failures(), [])
        before, after = classify_cells(rec)[row["key"]][1], classify_cells(d / "out" / "records")[row["key"]][1]
        self.assertEqual(after[2], "`sizeof(runtime_char)`")
        self.assertEqual(after[:2] + after[3:], before[:2] + before[3:])
        self.assertEqual([r["key"] for r in res.rows if r["old"] != r["new"]], [row["key"]])

    def test_write_back(self):
        d = fresh("write")
        src, copy, dest = self.head / "classify", TEST / "real" / "records" / "classify", d / "dest"
        shutil.copytree(src, dest)
        changed = {r["func"] + ".tsv" for r in self.res.rows}
        untouched = sorted(set(p.name for p in src.glob("*.tsv")) - changed)
        self.assertTrue(changed and untouched)
        stamp = {n: (dest / n).stat().st_mtime_ns for n in untouched}
        names = T.write_back(src, copy, dest)
        self.assertEqual(set(names), changed)
        self.assertEqual(files_under(dest), files_under(copy))          # what is written is the dry run's copy
        self.assertEqual({n: (dest / n).stat().st_mtime_ns for n in untouched}, stamp)
        self.assertEqual(T.write_back(copy, copy, dest), [])            # nothing differs: nothing to write
        # a destination that is no longer what the dry run read: nothing at all is written
        shutil.rmtree(dest)
        shutil.copytree(src, dest)
        first, last = sorted(changed)[0], sorted(changed)[-1]
        (dest / last).write_bytes((dest / last).read_bytes() + b"\n")
        before = files_under(dest)
        with self.assertRaises(RuntimeError) as e:
            T.write_back(src, copy, dest)
        self.assertIn(last, str(e.exception))
        self.assertEqual(files_under(dest), before)
        self.assertEqual((dest / first).read_bytes(), (src / first).read_bytes())
        (dest / last).unlink()
        with self.assertRaises(RuntimeError):
            T.write_back(src, copy, dest)
        with self.assertRaises(ValueError):                             # the copy is a dry run's, inside workspace/
            T.write_back(src, RECORDS / "classify", dest)
        self.assertEqual(files_under(self.head), self.head_before)

    def test_head_is_transcribed_and_stays_so(self):
        """HEAD's records: every vocabulary record is claimed and written as its claim, so the
        dry run with --complete has no failure and changes no byte."""
        rc, out = quiet_main(["--complete", "--out", str(TEST / "cli_complete")])
        self.assertEqual(rc, 0, out)
        self.assertIn("\nfailures 0\n", out)
        m = re.search(r"transcribed (\d+) \(of them already written so (\d+)\)", out)
        self.assertTrue(m and int(m.group(1)) > 9000 and m.group(1) == m.group(2), out)
        m = re.search(r"every named_const record: required (\d+), written so (\d+)", out)
        self.assertTrue(m and int(m.group(1)) > 7000 and m.group(1) == m.group(2), out)
        self.assertEqual(files_under(TEST / "cli_complete" / "records"), files_under(TEST / "cli_complete" / "head" / "records"))
        self.assertEqual({k: v for k, v in files_under(TEST / "cli_complete" / "head" / "records").items()
                          if k.startswith("classify/")},
                         {k: v for k, v in self.repo_before.items() if k.startswith("classify/")})
        self.assertEqual(files_under(RECORDS), self.repo_before)

    def test_literals_the_judge_kept_are_transcribed_as_literals(self):
        lit = [r for r in self.res.rows if LITERAL.fullmatch(r["new"])]
        self.assertTrue(lit)
        self.assertTrue(all(r["class"] == "named_const" for r in lit))

    def test_the_records_are_never_written(self):
        rc, out = quiet_main(["--out", str(TEST / "cli")])
        self.assertEqual(rc, 0, out)
        self.assertIn("\nfailures 0\n", out)
        self.assertEqual((TEST / "cli" / "transcribed.tsv").read_text(encoding="utf-8").split("\n")[0].split("\t"),
                         list(T.ROW_COLS))
        self.assertTrue((TEST / "cli" / "report.txt").read_text(encoding="utf-8").rstrip().endswith("failures 0"))
        rc, out = quiet_main(["--unit", UNITS[0], "--out", str(TEST / "cli_unit")])
        self.assertEqual(rc, 0, out)
        self.assertIn(f"of them the unit {UNITS[0]}'s: 0", out)
        self.assertEqual(files_under(self.head), self.head_before)
        self.assertEqual(files_under(RECORDS), self.repo_before)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            T.main(["--write", "--unit", UNITS[0]])
        self.assertEqual(files_under(RECORDS), self.repo_before)

    def test_rollcall_option_before_and_after_the_transcription(self):
        fx = self.f.fx
        nc = {k for k, r in self.base.recs.items() if r["class"] == "named_const"}
        claimed = {r["key"] for r in self.res.rows if r["class"] == "named_const"}
        self.assertTrue(claimed and claimed < nc)
        # now: not one named_const target is a whole src/ writing
        before = R.rollcall(fx, self.head, set(), self.headers, overlap=True, transcribed=True)
        whole = [x for x in before.fails if "(--transcribed)" in x]
        self.assertEqual((before.whole_required, before.whole_written, len(whole)), (len(nc), 0, len(nc)))
        self.assertEqual([x for x in before.fails if "(--transcribed)" not in x], self.base.fails)
        self.assertFalse(any("(--transcribed)" in x for x in self.base.fails))
        # transcribed: the claimed ones conform, every other one still fails
        after = R.rollcall(fx, TEST / "real" / "records", set(), self.headers, overlap=True, transcribed=True)
        failing = {T.subject(x) for x in after.fails if "(--transcribed)" in x}
        self.assertEqual(failing, nc - claimed)
        self.assertEqual((after.whole_required, after.whole_written), (len(nc), len(claimed)))
        # the dry run's own rule covers the transcribed records only; --complete covers every one
        self.assertEqual((self.res.after.whole_required, self.res.after.whole_written), (len(claimed), len(claimed)))
        full = T.dry_run(fx, self.head, fresh("complete"), self.headers, self.base, complete=True)
        self.assertEqual({T.subject(x) for x in full.new_fails}, nc - claimed)
        self.assertEqual(len(full.new_fails), len(nc - claimed))
        self.assertTrue(all("(--transcribed)" in x for x in full.new_fails))
        self.assertIn(f"failures {len(nc - claimed)}", full.lines)


class Injected(Base):
    """Errors injected into a copy of HEAD's records: a unit t_unit with its own claim table."""

    def run_dry(self, name: str, claims: list[tuple[str, str]], edit=None, table: str = CLAIM_TABLE):
        d = fresh(name)
        rec = d / "in"
        shutil.copytree(self.head, rec)
        text = "# t_unit\n判斷者：agent\n\n" + table + "".join(f"| {k} | {s} | |\n" for k, s in claims)
        (rec / "data" / "t_unit.md").write_text(text, encoding="utf-8", newline="\n")
        if edit:
            edit(rec)
        before = files_under(rec)
        # an edited classification changes the roll-call of the input: let the dry run compute it
        res = T.dry_run(self.f.fx, rec, d / "out", self.headers, None if edit else self.base)
        self.assertEqual(files_under(rec), before)
        return res, d

    def cells(self, d: Path, key: str, side: str = "out") -> list[str]:
        return classify_cells(d / side if side == "in" else d / "out" / "records")[key][1]

    def test_identifier_missing_from_the_headers(self):
        k1, k2 = self.free("named_const", 2)
        res, d = self.run_dry("ident", [(k1, f"{NO_NAME} + 1"), (k2, f'"{NO_NAME}"')])
        self.assertEqual(res.skipped, [])
        self.assertEqual(len(res.new_fails), 2)
        for k in (k1, k2):
            hit = [x for x in res.new_fails if k in x]
            self.assertEqual(len(hit), 1)
            self.assertIn(f"identifier {NO_NAME}", hit[0])
            self.assertIn("is in no header of src/", hit[0])
        mine = T.unit_failures(res, "t_unit")
        self.assertEqual(len(mine), 2)
        self.assertTrue(all(x.startswith(T.PREFIX + "data/t_unit.md: after transcribing") for x in mine))
        for u in UNITS:
            self.assertEqual(T.unit_failures(res, u), [])

    def test_identifier_of_another_class_is_the_data_rollcalls(self):
        # check 4 reads named_const targets only: a struct_field writing with an unknown identifier
        # makes no roll-call failure; the data roll-call's check 10 is what refuses the claim
        (k,) = self.free("struct_field")
        res, d = self.run_dry("ident_field", [(k, f"runtime_char.{NO_NAME.lower()}")])
        self.assertEqual(res.failures(), [])
        self.assertEqual(self.cells(d, k)[T.TARGET], f"`runtime_char.{NO_NAME.lower()}`")
        fails: list[str] = []
        dr.check_claims(dr.read_claims(d / "in", fails), self.base.recs, self.headers, False, fails)
        self.assertEqual([x for x in fails if "data/t_unit.md" in x and k in x and NO_NAME.lower() in x
                          and "not in the headers of src/" in x].__len__(), 1)

    def test_rows_that_cannot_be_transcribed(self):
        self.assertIn("runtime_char", self.headers)
        ok = "sizeof(runtime_char)"
        tick, tab, cjk, empty, twice = self.free("named_const", 5)
        taken = next(r for r in self.res.rows if r["record"] == f"data/{UNITS[0]}.md")
        ghost = "I:ffffffff:0"
        self.assertNotIn(ghost, self.base.recs)
        res, d = self.run_dry("skipped", [(tick, f"`{ok}`"), (tab, f"sizeof(runtime_char)\t* 2"), (cjk, "隊伍編號"),
                                          (empty, ""), (ghost, "8"), (taken["key"], ok), (twice, "1"), (twice, "2")])
        mine = {s.key: s.reason for s in res.skipped if s.file == "data/t_unit.md"}
        self.assertIn("holds a backtick", mine[tick])
        self.assertIn("holds a tab", mine[tab])
        self.assertIn("outside printable ASCII", mine[cjk])
        self.assertEqual(mine[empty], "no src/ writing")
        self.assertEqual(mine[ghost], "not the key of a classification record")
        self.assertEqual(mine[taken["key"]], f"also claimed by {taken['record']} line {taken['line']}")
        self.assertIn("also claimed by data/t_unit.md line", mine[twice])
        self.assertEqual(sum(1 for s in res.skipped if s.key == twice), 2)
        theirs = [s for s in res.skipped if s.file != "data/t_unit.md"]
        self.assertEqual([(s.file, s.key) for s in theirs], [(taken["record"], taken["key"])])
        self.assertIn("also claimed by data/t_unit.md line", theirs[0].reason)
        self.assertEqual(len(res.skipped), 9)
        self.assertEqual(res.new_fails, [])
        # none of them was transcribed: the cells are the input's; every other claim was
        for k in (tick, tab, cjk, empty, twice, taken["key"]):
            self.assertEqual(self.cells(d, k), self.cells(d, k, "in"), k)
        self.assertEqual({r["key"] for r in res.rows}, {r["key"] for r in self.res.rows} - {taken["key"]})
        self.assertEqual(len(T.unit_failures(res, "t_unit")), 8)
        self.assertEqual(len(T.unit_failures(res, UNITS[0])), 1)
        self.assertEqual(T.unit_failures(res, UNITS[1]), [])

    def test_record_line_without_a_target_cell(self):
        (k,) = self.free("named_const")
        name = self.base.recs[k]["_file"]

        def edit(rec: Path) -> None:
            p = rec / "classify" / name
            lines = p.read_text(encoding="utf-8").split("\n")
            hit = [i for i, l in enumerate(lines) if l.split("\t")[0] == k]
            self.assertEqual(len(hit), 1)
            lines[hit[0]] = "\t".join(lines[hit[0]].split("\t")[:2])
            p.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        res, d = self.run_dry("no_cell", [(k, "8")], edit)
        self.assertEqual([(s.key, s.reason) for s in res.skipped], [(k, f"its record in classify/{name} has no target cell")])
        self.assertNotIn(k, {r["key"] for r in res.rows})
        self.assertEqual(self.cells(d, k), self.cells(d, k, "in"))

    def test_record_line_without_a_note_cell(self):
        (k,) = self.free("named_const")
        name = self.base.recs[k]["_file"]

        def edit(rec: Path) -> None:
            p = rec / "classify" / name
            lines = p.read_text(encoding="utf-8").split("\n")
            hit = [i for i, l in enumerate(lines) if l.split("\t")[0] == k]
            self.assertEqual(len(hit), 1)
            lines[hit[0]] = "\t".join(lines[hit[0]].split("\t")[:NOTE])
            p.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        res, d = self.run_dry("no_note", [(k, "8")], edit)
        self.assertEqual([(s.key, s.reason) for s in res.skipped], [(k, f"its record in classify/{name} has no note cell")])
        self.assertEqual(self.cells(d, k), self.cells(d, k, "in"))

    def overlap_case(self, name: str, writing) -> tuple:
        fx = self.f.fx
        k = next(k for k, v in self.base.closed.items() if v == "fact_direct_addr"
                 and (self.head / "classify" / f"{fx.keys[k].func}.tsv").is_file() and R.closed_fact_objects(fx, k))
        obj = sorted(R.closed_fact_objects(fx, k))[0]

        def edit(rec: Path) -> None:
            # the key's record after a data definition was fixed: its neutral target names the object
            p = rec / "classify" / f"{fx.keys[k].func}.tsv"
            row = {"key": k, "class": "global", "target": f"`{obj}` 的值", "basis": k.split(":")[1], "judge": "agent"}
            with p.open("a", encoding="utf-8", newline="\n") as fh:
                fh.write("\t".join(row.get(c, "") for c in R.CLASSIFY_COLS) + "\n")
        res, d = self.run_dry(name, [(k, writing(obj))], edit)
        # the input itself passes the overlap rule
        base = R.rollcall(fx, d / "in", set(), self.headers, overlap=True)
        self.assertEqual([o["named"] for o in base.overlaps if o["key"] == k], [obj])
        self.assertFalse(any(k in x for x in base.fails))
        return res, d, k, obj

    def test_overlap_writing_that_names_the_object_passes(self):
        res, d, k, obj = self.overlap_case("overlap_ok", lambda obj: f"{obj}[0]")
        self.assertEqual(res.failures(), [])
        self.assertEqual(self.cells(d, k)[T.TARGET], f"`{obj}[0]`")
        self.assertEqual([o["named"] for o in res.after.overlaps if o["key"] == k], [obj])

    def test_overlap_writing_that_no_longer_names_the_object_fails(self):
        res, d, k, obj = self.overlap_case("overlap_bad", lambda obj: "sizeof(runtime_char)")
        self.assertEqual(res.skipped, [])
        self.assertEqual(len(res.new_fails), 1)
        self.assertIn(k, res.new_fails[0])
        self.assertIn("overlaps the closed fact fact_direct_addr", res.new_fails[0])
        self.assertIn(obj, res.new_fails[0])
        self.assertEqual(len(T.unit_failures(res, "t_unit")), 1)

    def test_range_cells_and_their_length_keys_are_untouched(self):
        fx = self.f.fx
        pair = None
        for k, r in self.base.recs.items():
            m = R.RANGE.match(r["range"].strip())
            lk = m.group(2) if m else None
            if lk and lk in self.base.recs and self.base.recs[lk]["class"] == "named_const" and lk in fx.imm \
                    and not {k, lk} & self.listed and r["class"] != "named_const":
                pair = (k, lk)
                break
        self.assertIsNotNone(pair)
        k, lk = pair
        length = f"0x{int(fx.imm[lk]['value'], 16):x}"
        res, d = self.run_dry("range", [(k, "sizeof(runtime_char)"), (lk, length)])
        self.assertEqual(res.failures(), [])
        self.assertEqual(self.cells(d, lk)[T.TARGET], f"`{length}`")
        self.assertEqual(self.cells(d, k)[T.TARGET], "`sizeof(runtime_char)`")
        self.assertEqual(self.cells(d, k), transcribed_cells(self.cells(d, k, "in"), "sizeof(runtime_char)"))
        self.assertEqual(self.cells(d, k)[R.CLASSIFY_COLS.index("range")].strip(), self.base.recs[k]["range"].strip())
        self.assertEqual(res.after.ranges, self.base.ranges)

    def test_malformed_claim_table(self):
        res, d = self.run_dry("table", [], table=CLAIM_HEAD + "\n\n| key | 寫法 |\n| --- | --- |\n")
        self.assertEqual(len(res.table_fails), 1)
        self.assertIn("data/t_unit.md", res.table_fails[0])
        self.assertEqual(len(T.unit_failures(res, "t_unit")), 1)
        self.assertEqual(T.unit_failures(res, UNITS[0]), [])
        self.assertEqual(len(res.rows), len(self.res.rows))


class Guards(Base):
    def test_output_must_be_in_the_workspace_and_apart_from_the_records(self):
        outside = REPO / "tools" / "data_design" / "no_such_dir"
        with self.assertRaises(ValueError):
            T.dry_run(self.f.fx, self.head, outside, self.headers, self.base)
        self.assertFalse(outside.exists())
        with self.assertRaises(ValueError):
            T.dry_run(self.f.fx, self.head, self.head.parent, self.headers, self.base)   # the copy would be the input
        with self.assertRaises(ValueError):
            T.rewrite_classify(RECORDS / "classify", {}, {})
        self.assertEqual(files_under(self.head), self.head_before)
        with self.assertRaises(ValueError):
            T.main(["--out", str(outside)])

    def test_crlf_line_ends_are_kept(self):
        import types
        d = fresh("crlf") / "classify"
        d.mkdir()
        head = "TAB".join(R.CLASSIFY_COLS)
        rows = ["TAB".join(("I:00000001:0", "named_const", "old one", "00010000", "agent", "why")),
                "TAB".join(("I:00000002:0", "named_const", "old two", "00010000", "agent", "", "len=0x4"))]
        text = "CRLF".join([head] + rows) + "CRLF"
        (d / "fd2_f.tsv").write_bytes(text.replace("TAB", chr(9)).replace("CRLF", chr(13) + chr(10)).encode("utf-8"))
        claim = lambda k, s: types.SimpleNamespace(key=k, src=s, file="data/u.md", line=1)
        plan = {"I:00000001:0": claim("I:00000001:0", "A_NAME"), "I:00000002:0": claim("I:00000002:0", "8")}
        recs = {k: {"_file": "fd2_f.tsv"} for k in plan}
        got, skipped = T.rewrite_classify(d, plan, recs)
        self.assertEqual(skipped, [])
        self.assertEqual([(r["old"], r["new"]) for r in got], [("old one", "`A_NAME`"), ("old two", "`8`")])
        want = [head,
                "TAB".join(("I:00000001:0", "named_const", "`A_NAME`", "00010000", "agent", "why " + T.NEUTRAL + "old one")),
                "TAB".join(("I:00000002:0", "named_const", "`8`", "00010000", "agent", T.NEUTRAL + "old two", "len=0x4"))]
        self.assertEqual((d / "fd2_f.tsv").read_bytes(),
                         ("CRLF".join(want) + "CRLF").replace("TAB", chr(9)).replace("CRLF", chr(13) + chr(10)).encode("utf-8"))

    def test_unit_arguments(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            T.main(["--unit", "no such unit"])
        rc, out = quiet_main(["--unit", "no_such_unit_xyz", "--out", str(TEST / "cli_nounit")])
        self.assertEqual(rc, 1)
        self.assertIn("FAIL no record data/no_such_unit_xyz.md", out)

    def test_unsettled(self):
        rows = [{"key": "I:00000001:1", "record": "data/a.md", "line": 7, "func": "fd2_f",
                 "class": "named_const", "old": "`X`", "new": "`X`"},
                {"key": "I:00000002:1", "record": "data/a.md", "line": 8, "func": "fd2_g",
                 "class": "named_const", "old": "`Y - 1`", "new": "`Y`"}]
        self.assertEqual(T.unsettled(rows[:1]), [])
        self.assertEqual(T.unsettled(rows), ["data/a.md: I:00000002:1 (line 8) claims `Y`, "
                                             "classify/fd2_g.tsv has `Y - 1`"])
        with self.assertRaises(SystemExit):
            quiet_main(["--write", "--settled"])

    def test_unclaimed(self):
        # a record of a vocabulary class that no claim row names (transcribed or released) is reported;
        # the other classes need no claim
        recs = {"I:00000001:1": {"class": "named_const", "_func": "fd2_b"},
                "I:00000002:1": {"class": "named_const", "_func": "fd2_a"},
                "M:00000003:R": {"class": "struct_field", "_func": "fd2_a"},
                "I:00000004:1": {"class": "plain_value", "_func": "fd2_a"}}
        self.assertEqual(set(T.dr.VOCAB_CLASSES) & {"named_const", "struct_field", "plain_value"},
                         {"named_const", "struct_field"})
        self.assertEqual(T.unclaimed({"I:00000001:1", "M:00000003:R"}, recs),
                         ["I:00000002:1 (fd2_a, named_const): claimed by no data record"])
        self.assertEqual(T.unclaimed(set(recs), recs), [])
        self.assertEqual(len(T.unclaimed(set(), recs)), 3)

    def test_unwritable(self):
        for src in ("8", "0x13", "TEAM_PLAYER", "offsetof(runtime_char, hp_current)", "A | B", "~X", "a.b[c].d"):
            self.assertEqual(T.unwritable(src), "", src)
        for src in ("", "  ", "`X`", "X`", "a\tb", "a\nb", "隊伍", "A B"):
            self.assertTrue(T.unwritable(src), src)

    def test_failures_are_given_to_their_unit(self):
        res = T.Result(rows=[{"key": "I:00000001:0", "record": "data/a.md", "line": 3, "new": "`X`"},
                             {"key": "I:00000002:0", "record": "data/b.md", "line": 5, "new": "`Y`"}],
                       new_fails=["4. classify/f.tsv I:00000001:0: bad", "6. fd2_f: 1 keys unrecorded",
                                  "5. classify/f.tsv M:00000003:R: range length key I:00000002:0 pending",
                                  "3. classify/f.tsv I:00000002:0: bad, see I:00000001:0"])
        self.assertEqual([T.subject(x) for x in res.new_fails], ["I:00000001:0", "", "M:00000003:R", "I:00000002:0"])
        a, b, c = (T.unit_failures(res, u) for u in "abc")
        nobody = [x for x in a if "on no transcribed record: " in x]
        self.assertEqual([x.split("record: ", 1)[1] for x in nobody], res.new_fails[1:3])
        self.assertEqual(c, nobody)                 # only the failures that are nobody's in particular
        self.assertEqual(len(a), 3)
        self.assertIn("data/a.md: after transcribing I:00000001:0 (line 3, `X`)", a[0])
        self.assertEqual(len(b), 3)
        self.assertIn("data/b.md: after transcribing I:00000002:0 (line 5, `Y`)", b[2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
