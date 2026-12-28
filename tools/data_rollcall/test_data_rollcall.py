"""Tests for the data roll-call, run against the live Ghidra (Ghidra MCP's HTTP server).

    python tools/data_rollcall/test_data_rollcall.py

Needs Ghidra with FD2.LE open (in the state of the committed ghidra_snapshot/) and serving on
127.0.0.1:8089. Every run collects afresh into emptied directories under workspace/data_rollcall/test/
and only reads what it wrote itself.

The roll-call of the real records on the real state is checked for its counts against data the tool
does not use (the committed Ghidra snapshot, the real game file fd2_game_files/FD2.LE read by the
independent LE parser of tools/coverage/test_coverage.py, the raw text of src/); the tests assume
neither that it passes nor that it fails. Ghidra is never changed: what the vocabulary design does to
it (delete the fix_off32_ closed facts, name the DAT_ addresses, delete a label, split an array,
delete a reference), and the states before it did so, are simulated on a copy of the facts. A
complete set of records -- the real records plus, for whatever the real roll-call still fails on,
rows and exceptions generated here (judge "test") -- must pass on the simulated state; each injected
error (made on a copy) must be caught by the named check alone. The rows, claims, typed globals and
exceptions an injection changes are taken live from the real records and the real roll-call.
"""
from __future__ import annotations

import bisect
import collections
import contextlib
import copy
import io
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shared_cache"))
import shared_cache  # noqa: E402  (where the real game files are)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[0] / "coverage"))
import data_rollcall as D  # noqa: E402
from test_coverage import parse_le  # noqa: E402

R = D.rollcall
WORK = D.WORK / "test"
GAME_LE = shared_cache.game_dir() / "FD2.LE"
SNAP = D.REPO / "ghidra_snapshot"
TABLE = "| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |\n| --- | --- | --- | --- | --- |\n"
REVIEW = "審核者：test-review\n審核結果：通過\n"
CLAIMS = "\n## 紀錄對應\n\n| key | src/ 寫法 | 說明 |\n| --- | --- | --- |\n"
EXC = "- 判斷者：test\n\n## 資料定義缺陷\n\n| 缺陷 | 依據 |\n| --- | --- |\n"


def fresh(name: str) -> Path:
    d = WORK / name
    shutil.rmtree(d, ignore_errors=True)
    return d


def files_under(d: Path) -> dict[str, bytes]:
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}


def snapshot_rows(name: str) -> list[list[str]]:
    return [[c.strip() for c in l.split(" | ")] for l in (SNAP / name).read_text(encoding="utf-8").split("\n")
            if l and not l.startswith(("#", " "))]


def row_text(cells) -> str:
    """A Markdown table row of cells ('|' in a cell escaped, as rollcall.split_row reads it)."""
    return "| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |"


def untyped_base(res: D.Result) -> int:
    """How many globals of check 11's closed list --complete reports: no address in the base commit's
    snapshot, or neither a '## 全域型別' row nor a '對應' label row at it (rows may also type globals
    outside the list)."""
    return sum(1 for _n, a in D.uint32_base() if not a or (a not in res.gtypes and a not in res.gmapped))


def code_spans(text: str) -> list[tuple[int, int]]:
    """Spans of C code outside comments and string / character literals (a scanner written apart
    from the tool's regular expressions)."""
    out, i, start, n = [], 0, 0, len(text)
    while i < n:
        two = text[i:i + 2]
        if two in ("/*", "//") or text[i] in "\"'":
            out.append((start, i))
            if two == "/*":
                j = text.find("*/", i + 2)
                i = n if j < 0 else j + 2
            elif two == "//":
                j = text.find("\n", i)
                i = n if j < 0 else j
            else:
                q, i = text[i], i + 1
                while i < n and text[i] != q and text[i] != "\n":
                    i += 2 if text[i] == "\\" else 1
                i += 1
            start = i
        else:
            i += 1
    out.append((start, n))
    return out


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if hasattr(Base, "_shared"):
            for k, v in Base._shared.items():
                setattr(cls, k, v)
            return
        # the tests read the real records of the working tree: they must be those of HEAD
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "rebuild_info/records"], cwd=D.REPO,
                               capture_output=True, text=True, encoding="utf-8").stdout
        if dirty.strip():
            raise RuntimeError("rebuild_info/records/ differs from HEAD (uncommitted records, e.g. a workflow's); "
                               "commit or stash them before the test:\n" + dirty)
        a, b = fresh("run_a"), fresh("run_b")
        c = D.collect_fresh(a)
        f = D.load(a, c)
        src_ids, headers = R.code_identifiers(), R.header_identifiers()
        res = D.data_rollcall(f, D.RECORDS, src_ids, headers)
        D.write_all(res, f, a)
        with contextlib.redirect_stdout(io.StringIO()):
            rc_b = D.main(["--out", str(b)])
        _objs, le_fix = parse_le(GAME_LE.read_bytes())
        shared = {"a": a, "f": f, "res": res, "rc_b": rc_b, "files_a": files_under(a), "files_b": files_under(b),
                  "src_ids": src_ids, "headers": headers, "le_fix": le_fix}
        shared["sim"] = cls.simulate(f)
        shared["complete"] = cls.complete_records(f, shared["sim"], res)
        Base._shared = shared
        for k, v in shared.items():
            setattr(cls, k, v)

    # -- the simulated state and the complete records --------------------------------------------

    @staticmethod
    def simulate(f: D.Facts) -> D.Facts:
        """The facts as after the vocabulary design: the fix_off32_ closed facts deleted and every
        DAT_ address named test_named_<address> (a label in undefined bytes)."""
        df = copy.deepcopy(f.df)
        df["labels"] = [r for r in df["labels"] if not D.fixup_closed(r)]
        dats = sorted({r["to"] for r in df["refs"] if "::" not in r["to"] and r["to_dynamic"] == "yes"
                       and r["to_symbol"].startswith("DAT_") and r["to_where"] != "unmapped"})
        for a in dats:
            df["labels"].append({"addr": a, "name": f"test_named_{a}", "namespace": "Global", "source": "USER_DEFINED",
                                 "primary": "yes", "where": "undef", "item": "", "ioff": "", "fixup": "no"})
        for r in df["refs"]:
            if r["to"] in dats:
                r["to_symbol"], r["to_dynamic"] = f"test_named_{r['to']}", "no"
        return D.Facts(f.fx, f.dres, df, f.summary)

    @classmethod
    def complete_records(cls, f: D.Facts, sim: D.Facts, res: D.Result) -> Path:
        d = fresh("complete")
        shutil.copytree(D.RECORDS, d)
        for name in ("data/_unowned.md", "exceptions/test_data_defects.md"):
            if (d / name).exists():
                raise RuntimeError(f"the test would overwrite the real record {name}")
        basis = f"{f.fx.order[0]:08x}"
        rows = []
        for x in res.dests:
            if x["destination"] != "none":
                continue
            if x["kind"] == "label":
                rows.append((x["addr"], x["label"], "對應", "test", basis))
            elif x["kind"] == "dat":
                rows.append((x["addr"], x["label"], "取名", f"test_named_{x['addr']}", basis))
                rows.append((x["addr"], f"test_named_{x['addr']}", "對應", "test", basis))
            else:
                rows.append((x["addr"], x["label"], "保留引用", "", basis))
        text = "# _unowned\n\n判斷者：test\n" + REVIEW + "\n## Ghidra 標籤\n\n" + TABLE + "".join(
            "| " + " | ".join(r) + " |\n" for r in rows)
        (d / "data" / "_unowned.md").write_text(text, encoding="utf-8", newline="\n")
        (d / "exceptions" / "test_data_defects.md").write_text(
            "# test\n\n" + EXC + "".join(f"| {x['defect']} | {basis} |\n" for x in res.defects if not x["exception"]),
            encoding="utf-8", newline="\n")
        need = collections.defaultdict(list)
        for x in res.fails:
            m = re.match(r"9\. (M:([0-9a-f]{8}):[RW]) \((\S+)\)", x)
            if m:
                need[m.group(3)].append((m.group(1), m.group(2)))
        for func, keys in need.items():
            p = d / "classify" / f"{func}.tsv"
            text = p.read_text(encoding="utf-8") if p.exists() else "\t".join(R.CLASSIFY_COLS) + "\n"
            text += "".join(f"{k}\tglobal\ttest\t{i}\ttest\ttest\n" for k, i in keys)
            p.write_text(text, encoding="utf-8", newline="\n")
        return d

    # -- helpers -----------------------------------------------------------------------------------

    def copy_records(self, name: str) -> Path:
        d = fresh(name)
        shutil.copytree(self.complete, d)
        return d

    def roll(self, rec: Path, f: D.Facts | None = None) -> list[str]:
        return D.data_rollcall(f or self.sim, rec, self.src_ids, self.headers).fails

    def only(self, fails: list[str], n: str, needle: str) -> None:
        self.assertTrue(fails, "the injected error was not caught")
        self.assertTrue(all(x.startswith(f"{n}. ") for x in fails), fails[:5])
        self.assertTrue(any(needle in x for x in fails), fails[:5])

    def edit_unowned(self, rec: Path, fn) -> None:
        p = rec / "data" / "_unowned.md"
        p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")

    def add_rows(self, rec: Path, rows: list[tuple[str, ...]], name: str = "test_obj.md", extra: str = "") -> None:
        (rec / "data" / name).write_text("# test_obj\n\n判斷者：test\n" + REVIEW + "\n## Ghidra 標籤\n\n" + TABLE + "".join(
            row_text(r) + "\n" for r in rows) + extra, encoding="utf-8", newline="\n")

    def basis(self) -> str:
        return f"{self.f.fx.order[0]:08x}"

    def label_with(self, pred) -> dict:
        return next(r for r in self.sim.df["labels"] if r["where"] != "code" and pred(r))

    def without_label(self, r: dict) -> D.Facts:
        df = copy.deepcopy(self.sim.df)
        df["labels"] = [x for x in df["labels"] if not (x["addr"] == r["addr"] and x["name"] == r["name"])]
        return D.Facts(self.sim.fx, self.sim.dres, df, "")

    # -- rows of the real records, found through the real roll-call ------------------------------

    def recorded(self, pred, why: str) -> dict:
        """A destination of the real roll-call whose place is a record row, meeting pred."""
        x = next((x for x in self.res.dests if x["record"] and pred(x)), None)
        if x is None:
            self.fail(f"no record row in the real records for the test: {why}")
        return x

    def recorded_label(self, pred=lambda x: True, why: str = "a data label") -> dict:
        """A data label with a record row, whose name is in no code of src/ (so without the row it
        has no place), meeting pred."""
        return self.recorded(lambda x: x["kind"] == "label" and x["label"] not in self.src_ids and pred(x), why)

    def row_cells(self, rec: Path, x: dict) -> tuple[Path, int, list[str]]:
        """The record row of destination x in the record copy rec: file, line index, cells."""
        file, n = x["record"].rsplit(" line ", 1)
        p = rec / file
        lines = p.read_text(encoding="utf-8").split("\n")
        cells = R.split_row(lines[int(n) - 1])
        self.assertEqual(cells[:2], [x["addr"], x["label"]], x)
        return p, int(n) - 1, cells

    def edit_row(self, rec: Path, x: dict, **cells: str) -> list[str]:
        """Change cells of x's record row (disp, src, basis); the old cells are returned."""
        p, i, old = self.row_cells(rec, x)
        new = list(old)
        for k, v in cells.items():
            new[("addr", "label", "disp", "src", "basis").index(k)] = v
        lines = p.read_text(encoding="utf-8").split("\n")
        lines[i] = row_text(new)
        self.assertEqual(R.split_row(lines[i]), new)
        p.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        return old

    def drop_row(self, rec: Path, x: dict) -> list[str]:
        """Delete x's record row; its cells are returned."""
        p, i, old = self.row_cells(rec, x)
        lines = p.read_text(encoding="utf-8").split("\n")
        del lines[i]
        p.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        return old

    def drop_table_rows(self, rec: Path, head: str, first_cell: set[str]) -> int:
        """Delete from every data record the rows of the '## <head>' table whose first cell is in
        first_cell; the number deleted is returned."""
        gone = 0
        for p in sorted((rec / "data").glob("*.md")):
            lines = p.read_text(encoding="utf-8").split("\n")
            keep, inside = [], False
            for ln in lines:
                if ln.startswith("## "):
                    inside = ln.strip() == f"## {head}"
                if inside and ln.startswith("|") and (R.split_row(ln) or [""])[0] in first_cell:
                    gone += 1
                    continue
                keep.append(ln)
            if len(keep) != len(lines):
                p.write_text("\n".join(keep), encoding="utf-8", newline="\n")
        return gone

    def unclaim(self, rec: Path, keys) -> None:
        """The real records no longer claim keys ('## 紀錄對應' rows deleted)."""
        self.drop_table_rows(rec, "紀錄對應", set(keys))

    def untype(self, rec: Path, addr: str) -> None:
        """The real records no longer type the global at addr ('## 全域型別' rows deleted)."""
        self.drop_table_rows(rec, "全域型別", {addr})

    def mid_label_state(self, x: dict) -> D.Facts:
        """The simulated state with the data label of destination x moved to +0x1 of an item
        starting one byte earlier: the state before an array split gave it its own item."""
        df = copy.deepcopy(self.sim.df)
        r = next(r for r in df["labels"] if (r["addr"], r["name"]) == (x["addr"], x["label"]))
        r["item"], r["ioff"] = f"{int(r['addr'], 16) - 1:08x}", "0x1"
        return D.Facts(self.sim.fx, self.sim.dres, df, "")

    def at_item_start(self, x: dict) -> bool:
        r = next(r for r in self.sim.df["labels"] if (r["addr"], r["name"]) == (x["addr"], x["label"]))
        return r["where"] == "data" and int(r["ioff"], 16) == 0 and "::" not in r["addr"]


class RealState(Base):
    """The real records on the real (unchanged) Ghidra state: the baseline of the vocabulary design."""

    def test_deterministic_and_exit_code(self):
        self.assertEqual(self.rc_b, 1 if self.res.fails else 0)
        self.assertEqual(self.files_a.keys(), self.files_b.keys())
        for k in self.files_a:
            self.assertEqual(self.files_a[k], self.files_b[k], k)
        for k, v in self.files_a.items():
            v.decode("utf-8")
            self.assertNotIn(b"\r", v, k)
            self.assertTrue(v == b"" or v.endswith(b"\n"), k)      # failures.txt is empty with no failure
        self.assertEqual((self.a / "failures.txt").read_text(encoding="utf-8").split("\n")[:-1], self.res.fails)

    def test_columns_as_documented(self):
        doc = (HERE / "_index.md").read_text(encoding="utf-8")
        for name, cols in (("destinations.tsv", D.DEST_COLS), ("defects.tsv", D.DEFECT_COLS)):
            self.assertIn(f"| `{name}` | `{' '.join(cols)}` |", doc)
            self.assertEqual((self.a / name).read_text(encoding="utf-8").split("\n", 1)[0].split("\t"), list(cols))

    def test_only_upstream_free_checks_fail(self):
        by = {x.split(".")[0] for x in self.res.fails}
        self.assertNotIn("1", by)
        self.assertNotIn("2", by)
        self.assertNotIn("8", by)

    def test_every_data_label_has_one_destination_row(self):
        labels = [r for r in self.f.df["labels"] if r["where"] != "code"]
        dests = [x for x in self.res.dests if x["kind"] == "label"]
        self.assertEqual([(r["addr"], r["name"]) for r in labels], [(x["addr"], x["label"]) for x in dests])
        none = sum(1 for x in dests if x["destination"] == "none")
        self.assertEqual(none, sum(1 for x in self.res.fails if x.startswith("3. label")))

    def test_fixup_closed_facts_against_the_game_file(self):
        sites = {s for s, _t in self.le_fix}
        want = {(r["addr"], r["name"]) for r in self.f.df["labels"]
                if re.fullmatch(r"fix_off32_[0-9a-f]{8}", r["name"]) and r["source"] == "ANALYSIS"
                and int(r["addr"], 16) in sites}
        got = {(m.group(2), m.group(1)) for x in self.res.fails for m in [re.match(r"6\. (\S+) at (\S+):", x)] if m}
        self.assertEqual(got, want)
        counts = dict(l.split(" = ") for l in (SNAP / "program.txt").read_text(encoding="utf-8").split("\n") if " = " in l)
        self.assertEqual(len(got), int(counts["counts.excluded.loaderFixupLabels"]))

    def test_same_name_destinations_against_the_raw_source(self):
        code = []
        for p in sorted(D.REPO.joinpath("src").rglob("*")):
            if p.suffix in (".c", ".h"):
                t = p.read_text(encoding="utf-8", errors="replace")
                code.extend(t[lo:hi] for lo, hi in code_spans(t))
        words = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", "\n".join(code)))
        for x in self.res.dests:
            if x["kind"] != "label" or x["destination"] == "closed fact fix_off32_" or x["record"]:
                continue                               # a label with a record row has the row's place
            self.assertEqual(x["destination"] == "src/ same name", x["label"] in words, x)

    def test_defects_recomputed_from_the_snapshot(self):
        ak = D.de.addr_key
        items = collections.defaultdict(list)
        for r in snapshot_rows("data.txt"):
            sp, a = ak(r[0])
            items[sp].append((a, int(r[1], 16)))
        for v in items.values():
            v.sort()

        def item_of(sp, a):
            v = items.get(sp, [])
            k = bisect.bisect_right([s_ for s_, _ in v], a) - 1
            return v[k] if k >= 0 and v[k][0] <= a < v[k][0] + v[k][1] else None
        # stored symbols: the snapshot's labels and functions, and the loader's fix_off32_ labels
        # (the snapshot leaves them out) at the LE fixup sites of the game file
        sites = {s_ for s_, _t in self.le_fix}
        symbols = {ak(r[0]) for r in snapshot_rows("labels.txt")} | {ak(r[0]) for r in snapshot_rows("functions.txt")}
        symbols |= {ak(r["addr"]) for r in self.f.df["labels"]
                    if r["name"].startswith("fix_off32_") and ak(r["addr"])[1] in sites}
        want = set()
        for r in D.de.read_tsv(self.a / "rollcall" / "evidence" / "addr_raw.tsv"):
            if r["kind"] not in ("ABSR", "ABSW"):
                continue
            a, n = int(r["addr"], 16), int(r["size"])
            k = f"M:{r['instr']}:{'R' if r['kind'] == 'ABSR' else 'W'}"
            it = item_of("", a)
            if it is None and n > 1:
                want.add(f"undef:{k}")
            if it is not None and a + n > it[0] + it[1]:
                want.add(f"long:{k}")
            if any(("", a + j) in symbols for j in range(1, n)):
                want.add(f"cross:{k}")
        for r in snapshot_rows("labels.txt"):
            sp, a = ak(r[0])
            it = item_of(sp, a)
            if it is not None and it[0] != a:
                want.add(f"mid:{r[0]}:{r[4].rsplit('::', 1)[-1]}")
        self.assertEqual({x["defect"] for x in self.res.defects}, want)

    def test_unnamed_addresses_and_unsupported_references(self):
        refs = [r for r in self.f.df["refs"] if "::" not in r["to"]]
        dats = {r["to"] for r in refs if r["to_symbol"].startswith("DAT_") and r["to_dynamic"] == "yes"
                and r["to_where"] != "unmapped"}
        self.assertEqual({x["addr"] for x in self.res.dests if x["kind"] == "dat"}, dats)
        self.assertEqual({(x["addr"], x["label"]) for x in self.res.dests if x["kind"] == "ref"},
                         {(r["to"], f"ref:{r['from']}") for r in refs if r["fixup"] == "no"})
        # the fixup column of every instruction reference, against the LE fixups of the game file
        # inside the instruction (its length from RollcallFacts.java's instruction list)
        stored = collections.defaultdict(set)
        for s_, t in self.le_fix:
            stored[s_].add(t)
        checked = 0
        for r in refs:
            if r["from_kind"] != "insn":
                continue
            u = int(r["from_unit"], 16)
            n = int(self.f.fx.instrs[u]["len"])
            sup = any(int(r["to"], 16) in stored.get(s_, ()) for s_ in range(u, u + n))
            self.assertEqual(r["fixup"] == "yes", sup, r)
            checked += 1
        self.assertGreater(checked, 0)

    def test_missing_classification_records(self):
        direct = {k for k, r in self.f.fx.addr.items() if k.startswith("M:") and r["via"] == "direct"}
        want = {k for k in direct if k not in self.res.rres.closed and k not in self.res.rres.recs}
        got = {m.group(1) for x in self.res.fails for m in [re.match(r"9\. (\S+) ", x)] if m}
        self.assertEqual(got, want)
        self.assertEqual(len(want), len(direct)
                         - sum(1 for v in self.res.rres.closed.values() if v == "fact_direct_addr")
                         - sum(1 for k in direct if k in self.res.rres.recs and k not in self.res.rres.closed))


class Complete(Base):
    def test_complete_records_pass_on_the_simulated_state(self):
        self.assertEqual(self.roll(self.complete), [])

    def test_the_real_state_fails_only_where_ghidra_must_change(self):
        # the real Ghidra differs from the simulated state only by what the design still has to do:
        # DAT_ addresses not yet named (4) make the rows of their new names stale (3), and fix_off32_
        # closed facts not yet deleted fail (6); with nothing left to do the complete records pass
        fails = self.roll(self.complete, self.f)
        want = {"3", "4"} if any(x["kind"] == "dat" for x in self.res.dests) else set()
        want |= {"6"} if any(D.fixup_closed(r) for r in self.f.df["labels"]) else set()
        self.assertEqual({x.split(".")[0] for x in fails}, want)
        self.assertTrue(all("test_named_" in x for x in fails if x.startswith("3.")))


class RecordFormat(Base):
    def test_no_heading(self):
        rec = self.copy_records("no_heading")
        self.edit_unowned(rec, lambda t: t.replace("# _unowned\n", "", 1))
        self.only(self.roll(rec), "2", "first line")

    def test_script_judge(self):
        rec = self.copy_records("script_judge")
        self.edit_unowned(rec, lambda t: t.replace("判斷者：test", "判斷者：script", 1))
        self.only(self.roll(rec), "2", "judge 'script'")

    def test_no_table_section(self):
        rec = self.copy_records("no_table")
        self.add_rows(rec, [])
        p = rec / "data" / "test_obj.md"
        p.write_text(p.read_text(encoding="utf-8").replace("## Ghidra 標籤", "## 其他"), encoding="utf-8")
        self.only(self.roll(rec), "2", "no section")

    def test_wrong_columns(self):
        rec = self.copy_records("wrong_columns")
        self.edit_unowned(rec, lambda t: t.replace("| 位址 | 標籤 |", "| 地址 | 標籤 |", 1))
        fails = self.roll(rec)
        self.assertTrue(any("must hold a table" in x for x in fails))

    def test_bad_address(self):
        rec = self.copy_records("bad_address")
        self.add_rows(rec, [("0x1234", "x", "對應", "y", self.basis())])
        self.only(self.roll(rec), "2", "is not 8 lowercase hex")

    def test_unknown_disposition(self):
        rec = self.copy_records("unknown_disp")
        self.add_rows(rec, [("00050000", "x", "改名", "y", self.basis())])
        self.only(self.roll(rec), "2", "not in")

    def test_disposition_not_applicable(self):
        rec = self.copy_records("not_applicable")
        r = self.label_with(lambda r: True)
        self.add_rows(rec, [(r["addr"], r["name"], "取名", "y", self.basis())])
        self.only(self.roll(rec), "2", "does not apply")

    def test_dat_address_mismatch(self):
        rec = self.copy_records("dat_mismatch")
        self.add_rows(rec, [("00050000", "DAT_00050001", "取名", "y", self.basis())])
        self.only(self.roll(rec), "2", "is not the address")

    def test_missing_src_cell(self):
        rec = self.copy_records("missing_src")
        x = self.recorded(lambda x: x["kind"] == "label" and D.DISPOSITIONS[x["destination"]][1],
                          "a label row whose disposition needs the src/ cell")
        self.edit_row(rec, x, src="")
        self.only(self.roll(rec), "2", "needs the src/ cell")

    def test_basis_errors(self):
        x = self.recorded_label()
        for name, b, needle in (("empty_basis", "", "empty basis"), ("block_basis", "00070000", "no memory block"),
                                ("mid_basis", f"{self.f.fx.order[0] + 1:08x}", "inside the instruction"),
                                ("desc_basis", f"{self.f.fx.order[1]:08x}-{self.f.fx.order[0]:08x}", "descending")):
            with self.subTest(name):
                rec = self.copy_records(name)
                self.edit_row(rec, x, basis=b)
                self.only(self.roll(rec), "2", needle)

    def test_overlay_basis(self):
        rec = self.copy_records("overlay_basis")
        x = self.recorded_label(lambda x: "::" in x["addr"], "a label in an overlay space")
        self.edit_row(rec, x, basis=x["addr"])
        self.assertEqual(self.roll(rec), [])
        self.edit_row(rec, x, basis=x["addr"].split("::")[0] + "::7fffffff")
        self.only(self.roll(rec), "2", "is in no memory block")

    def test_duplicate_row(self):
        rec = self.copy_records("duplicate")
        _p, _i, cells = self.row_cells(rec, self.recorded_label())
        self.add_rows(rec, [tuple(cells)])
        self.only(self.roll(rec), "2", "already recorded")


class Labels(Base):
    def test_label_without_a_place(self):
        rec = self.copy_records("no_place")
        x = self.recorded_label()
        self.drop_row(rec, x)
        self.only(self.roll(rec), "3", f"label {x['label']} at {x['addr']}")

    def test_stale_row(self):
        rec = self.copy_records("stale")
        self.add_rows(rec, [("00050000", "no_such_label", "對應", "y", self.basis())])
        self.only(self.roll(rec), "3", "stale row")

    def test_delete_not_yet_done_and_done(self):
        rec = self.copy_records("delete")
        # a label no typed global names (deleting it must not leave a '## 全域型別' row without its label)
        x = self.recorded_label(lambda x: x["addr"] not in self.res.gtypes, "a label of no typed global")
        self.edit_row(rec, x, disp="刪除", src="")
        self.only(self.roll(rec), "3", "is still in Ghidra")
        r = self.label_with(lambda r: (r["addr"], r["name"]) == (x["addr"], x["label"]))
        self.assertEqual(self.roll(rec, self.without_label(r)), [])

    def test_same_name_not_in_src(self):
        rec = self.copy_records("same_name")
        self.edit_row(rec, self.recorded_label(), disp="同名", src="")
        self.only(self.roll(rec), "3", "in no code of src/")

    def test_closed_fact_recorded(self):
        rec = self.copy_records("closed_recorded")
        # the closed facts are deleted from Ghidra: one is rebuilt at a real LE fixup site in the data
        taken = {x["addr"] for x in self.f.df["labels"]}
        fx = next(x for x in self.f.df["fixups"] if x["where"] == "data" and x["site"] not in taken)
        r = {"addr": fx["site"], "name": f"fix_off32_{fx['site']}", "namespace": "Global", "source": "ANALYSIS",
             "primary": "yes", "where": "data", "item": fx["item"], "ioff": fx["ioff"], "fixup": "yes"}
        self.assertTrue(D.fixup_closed(r))
        self.add_rows(rec, [(r["addr"], r["name"], "刪除", "", self.basis())])
        fails = [x for x in self.roll(rec, self.f_closed_kept(r)) if x != f"6. {r['name']} at {r['addr']}: a fix_off32_ closed fact still in Ghidra"]
        self.only(fails, "3", "is a fix_off32_ closed fact")

    def f_closed_kept(self, r: dict) -> D.Facts:
        """The simulated state with this one fix_off32_ closed fact not yet deleted (check 6 for it
        is expected and dropped by the caller)."""
        df = copy.deepcopy(self.sim.df)
        df["labels"].append(r)
        return D.Facts(self.sim.fx, self.sim.dres, df, "")

    def test_same_name_without_a_row(self):
        r = self.label_with(lambda r: r["name"] in self.src_ids)
        self.assertFalse(any(r["name"] in x for x in self.roll(self.complete)))

    def test_split_not_yet_done_and_done(self):
        # before the split (simulated): the label is inside an item, a mid defect with its exception
        rec = self.copy_records("split")
        x = self.recorded_label(lambda x: self.at_item_start(x) and D.DISPOSITIONS[x["destination"]][1],
                                "a label at the start of a defined item, its row with a src/ cell")
        self.edit_row(rec, x, disp="拆開")
        (rec / "exceptions" / "split.md").write_text(
            "# x\n\n" + EXC + f"| mid:{x['addr']}:{x['label']} | {self.basis()} |\n", encoding="utf-8", newline="\n")
        self.only(self.roll(rec, self.mid_label_state(x)), "3", "still at +0x1")
        # after the split the label starts its own item: the defect is gone, so its exception goes stale
        self.only(self.roll(rec), "7", f"mid:{x['addr']}:{x['label']} is not a current defect")


class UnnamedAndReferences(Base):
    def named(self) -> tuple[str, str]:
        """A data label the design named (simulated: the only label at its address in the default
        space, with references to it, no typed global): (address, name)."""
        names_at = collections.defaultdict(list)
        for r in self.sim.df["labels"]:
            names_at[r["addr"]].append(r)
        refd = {r["to"] for r in self.sim.df["refs"] if "::" not in r["to"] and r["to_where"] != "unmapped"}
        r = next((rs[0] for a, rs in sorted(names_at.items()) if a in refd and len(rs) == 1
                  and rs[0]["where"] != "code" and a not in self.res.gtypes), None)
        if r is None:
            self.fail("no singly labelled, referenced data address for the DAT_ tests")
        return r["addr"], r["name"]

    def unnamed(self, a: str) -> D.Facts:
        """The simulated state before the design named a: its label gone, Ghidra shows DAT_<a>."""
        df = copy.deepcopy(self.sim.df)
        df["labels"] = [r for r in df["labels"] if r["addr"] != a]
        for r in df["refs"]:
            if r["to"] == a:
                r["to_symbol"], r["to_dynamic"] = f"DAT_{a}", "yes"
        return D.Facts(self.sim.fx, self.sim.dres, df, "")

    def drop_label_row(self, rec: Path, a: str, name: str) -> None:
        x = next(x for x in self.res.dests if x["kind"] == "label" and (x["addr"], x["label"]) == (a, name))
        if x["record"]:
            self.drop_row(rec, x)

    def test_dat_without_a_row(self):
        # Ghidra as simulated, except that one address is still unnamed; no row records it
        rec = self.copy_records("dat_missing")
        a, name = self.named()
        self.drop_label_row(rec, a, name)
        self.only(self.roll(rec, self.unnamed(a)), "4", f"DAT_{a}")

    def test_dat_named(self):
        rec = self.copy_records("dat_named")
        a, name = self.named()
        self.add_rows(rec, [(a, f"DAT_{a}", "取名", name, self.basis())])
        self.assertEqual(self.roll(rec), [])
        # before the naming: the label the row asks for is not there yet
        self.drop_label_row(rec, a, name)
        self.only(self.roll(rec, self.unnamed(a)), "4", f"is to be named {name!r}")

    def test_dat_named_otherwise(self):
        rec = self.copy_records("dat_named_otherwise")
        a, _name = self.named()
        self.add_rows(rec, [(a, f"DAT_{a}", "取名", "other", self.basis())])
        self.only(self.roll(rec), "4", "is to be named 'other'")

    def test_dat_references_to_delete(self):
        rec = self.copy_records("dat_delete")
        a, _name = self.named()
        self.add_rows(rec, [(a, f"DAT_{a}", "刪除引用", "", self.basis())])
        self.only(self.roll(rec), "4", "are to be deleted but")

    def recorded_ref(self) -> dict:
        return self.recorded(lambda x: x["kind"] == "ref" and x["destination"] == "保留引用",
                             "a reference without a supporting fixup, recorded as kept")

    def test_reference_without_a_row(self):
        rec = self.copy_records("ref_missing")
        x = self.recorded_ref()
        self.drop_row(rec, x)
        self.only(self.roll(rec), "5", f"reference {x['label'][4:]} -> {x['addr']}")

    def test_reference_delete_and_keep(self):
        rec = self.copy_records("ref_delete")
        x = self.recorded_ref()
        self.edit_row(rec, x, disp="刪除引用")
        self.only(self.roll(rec), "5", "is to be deleted but is still in Ghidra")
        df = copy.deepcopy(self.sim.df)
        df["refs"] = [r for r in df["refs"] if not (r["to"] == x["addr"] and f"ref:{r['from']}" == x["label"])]
        gone = D.Facts(self.sim.fx, self.sim.dres, df, "")
        self.assertEqual(self.roll(rec, gone), [])
        self.only(self.roll(self.complete, gone), "5", "stale row")


class Defects(Base):
    def exc_path(self, rec: Path) -> Path:
        return rec / "exceptions" / "test_data_defects.md"

    def test_defect_without_exception(self):
        # a new defect (simulated: a recorded label inside an item) that no record excepts
        rec = self.copy_records("no_exception")
        x = self.recorded_label(self.at_item_start, "a label at the start of a defined item")
        self.only(self.roll(rec, self.mid_label_state(x)), "7", f"defect mid:{x['addr']}:{x['label']}")
        # each real defect, its exception taken out of the record that holds it
        for d in self.res.defects:
            with self.subTest(d["defect"]):
                rec = self.copy_records("no_exception_real")
                p = rec / (d["exception"] or "exceptions/test_data_defects.md")   # or the one generated
                lines = p.read_text(encoding="utf-8").split("\n")
                keep = [l for l in lines if (R.split_row(l) or [""])[0] != d["defect"]]
                self.assertEqual(len(keep), len(lines) - 1)
                p.write_text("\n".join(keep), encoding="utf-8", newline="\n")
                self.only(self.roll(rec), "7", f"defect {d['defect']}")

    def test_stale_and_malformed_and_duplicate_exceptions(self):
        for name, extra, needle in (("stale_exc", "| long:M:00000000:R |", "not a current defect"),
                                    ("bad_exc", "| wide:M:00010034:W |", "is not undef|long|cross"),
                                    # a real defect is already excepted by its committed record
                                    ("dup_exc", f"| {self.res.defects[0]['defect']} |" if self.res.defects else
                                     f"| long:M:00000000:R | {self.basis()} |\n| long:M:00000000:R |",
                                     "already excepted"),
                                    ("overlay_mid", "| mid:.image::00000010:x |", "not a current defect")):
            with self.subTest(name):
                rec = self.copy_records(name)
                (rec / "exceptions" / "extra.md").write_text("# x\n\n" + EXC + f"{extra} {self.basis()} |\n",
                                                             encoding="utf-8")
                self.only(self.roll(rec), "7", needle)

    def test_exception_without_judge(self):
        rec = self.copy_records("exc_no_judge")
        p = self.exc_path(rec)
        p.write_text(p.read_text(encoding="utf-8").replace("- 判斷者：test\n", ""), encoding="utf-8")
        self.only(self.roll(rec), "7", "no '判斷者")

    def test_other_exception_files_are_ignored(self):
        rec = self.copy_records("other_exc")
        (rec / "exceptions" / "heap.md").write_text("# heap\n\n- 範圍：x\n", encoding="utf-8")
        self.assertEqual(self.roll(rec), [])


class OverlapAndMissing(Base):
    def closed_direct(self):
        k = next(k for k, v in self.res.rres.closed.items() if v == "fact_direct_addr")
        return k, self.f.fx.keys[k].func, sorted(R.closed_fact_objects(self.f.fx, k))

    def add_classify(self, rec: Path, func: str, key: str, target: str) -> None:
        p = rec / "classify" / f"{func}.tsv"
        text = p.read_text(encoding="utf-8") if p.exists() else "\t".join(R.CLASSIFY_COLS) + "\n"
        p.write_text(text + f"{key}\tglobal\t{target}\t{key[2:10]}\ttest\ttest\n", encoding="utf-8", newline="\n")

    def test_overlap_naming_the_object_passes(self):
        rec = self.copy_records("overlap_ok")
        k, func, objs = self.closed_direct()
        self.add_classify(rec, func, k, f"`{objs[0]}`")
        res = D.data_rollcall(self.sim, rec, self.src_ids, self.headers)
        self.assertEqual(res.fails, [])
        # the committed records may hold overlapping records already: the injected one is the one more
        base = D.data_rollcall(self.sim, self.complete, self.src_ids, self.headers).rres.overlaps
        got = [(o["key"], o["named"]) for o in res.rres.overlaps]
        self.assertEqual(collections.Counter(got) - collections.Counter((o["key"], o["named"]) for o in base),
                         collections.Counter([(k, objs[0])]))
        self.assertEqual(len(got), len(base) + 1)

    def test_overlap_naming_another_object_fails(self):
        rec = self.copy_records("overlap_bad")
        k, func, _objs = self.closed_direct()
        self.add_classify(rec, func, k, "`runtime_char` +0x3C")
        self.only(self.roll(rec), "8", "overlaps the closed fact")

    def test_missing_classification_record(self):
        rec = self.copy_records("classify_missing")
        # a direct-address key that is not a closed fact, and the classification file recording it
        open_direct = {k for k, r in self.f.fx.addr.items() if k.startswith("M:") and r["via"] == "direct"
                       and k not in self.res.rres.closed}
        p = next(q for q in sorted((rec / "classify").glob("*.tsv"))
                 if any(l.split("\t")[0] in open_direct for l in q.read_text(encoding="utf-8").split("\n")[1:]))
        lines = p.read_text(encoding="utf-8").split("\n")
        gone = next(l for l in lines[1:] if l.split("\t")[0] in open_direct)
        p.write_text("\n".join(l for l in lines if l != gone), encoding="utf-8", newline="\n")
        self.unclaim(rec, [gone.split("\t")[0]])        # a data record claiming it would name a missing key
        self.only(self.roll(rec), "9", gone.split("\t")[0])

    def test_closed_fact_that_no_longer_holds(self):
        # the data fix put a label inside the accessed bytes of a closed direct-address key
        k, _func, _objs = self.closed_direct()
        fx = copy.copy(self.f.fx)
        fx.direct = dict(fx.direct)
        fx.direct[k] = [dict(r, inner="test_label@+1") for r in fx.direct[k]]
        sim = D.Facts(fx, self.sim.dres, self.sim.df, "")
        fails = self.roll(self.complete, sim)
        self.assertEqual({x.split(".")[0] for x in fails}, {"7", "9"}, fails[:5])
        self.assertTrue(any(x.startswith(f"9. {k} ") for x in fails))
        self.assertTrue(any(f"cross:{k}" in x for x in fails))


class Review(Base):
    def test_review_lines(self):
        for name, new, needle in (
                ("no_review", "", "third and fourth lines"),
                ("script_reviewer", "審核者：script\n審核結果：通過\n", "a script is never a reviewer"),
                ("judge_reviews", "審核者：test\n審核結果：通過\n", "is the judge"),
                ("not_passed", "審核者：test-review\n審核結果：退回\n", "not 通過"),
                ("swapped", "審核結果：通過\n審核者：test-review\n", "third and fourth lines")):
            with self.subTest(name):
                rec = self.copy_records(name)
                self.edit_unowned(rec, lambda t: t.replace(REVIEW, new, 1))
                self.only(self.roll(rec), "2", needle)
                # a design still being written is checked without its review
                self.assertEqual(D.data_rollcall(self.sim, rec, self.src_ids, self.headers, reviewed=False).fails, [])


class Claims(Base):
    """Check 10: the '## 紀錄對應' rows."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # the keys the committed data records already claim (the injected claims avoid them)
        cls.base_claims = set(D.data_rollcall(cls.sim, cls.complete, cls.src_ids, cls.headers).claims)

    def keys_of(self, cls: str, n: int) -> list[str]:
        """n classification keys of class cls, those the committed records do not claim first."""
        keys = sorted((k for k, r in self.res.rres.recs.items() if r["class"] == cls),
                      key=lambda k: (k in self.base_claims, k))[:n]
        if len(keys) < n:
            self.fail(f"fewer than {n} classification records of class {cls}")
        return keys

    def claim(self, rec: Path, rows: list[tuple[str, str, str]], name: str = "test_obj.md",
              release: bool = True) -> None:
        """A data record name claiming the rows (key, src/ writing, note); with release, no other
        record (the committed ones) claims those keys any more."""
        if release:
            self.unclaim(rec, {k for k, _s, _n in rows})
        self.add_rows(rec, [], name, CLAIMS + "".join(f"| {k} | {s} | {n} |\n" for k, s, n in rows))

    def test_claims_pass_and_are_counted(self):
        rec = self.copy_records("claims_ok")
        k1, k2 = self.keys_of("named_const", 2)
        k3 = self.keys_of("struct_field", 1)[0]
        k4 = self.keys_of("local_var", 1)[0]
        self.claim(rec, [(k1, "sizeof(runtime_char)", ""), (k2, "0x13", "kept literal"),
                         (k3, "offsetof(runtime_char, team)", ""), (k4, "-", "a local")])
        res = D.data_rollcall(self.sim, rec, self.src_ids, self.headers)
        self.assertEqual(res.fails, [])
        # the release ("-") claims nothing; the other three are owned by the test record
        want = (self.base_claims - {k4}) | {k1, k2, k3}
        self.assertEqual(set(res.claims), want)
        self.assertEqual({res.claims[k].file for k in (k1, k2, k3)}, {"data/test_obj.md"})
        self.assertEqual(res.vocab_claimed, sum(1 for k in want if self.res.rres.recs[k]["class"] in D.VOCAB_CLASSES))

    def test_claim_errors(self):
        k = self.keys_of("named_const", 1)[0]
        for name, rows, needle in (
                ("unknown_key", [("I:00000000:0", "x", "")], "not the key of a classification record"),
                ("empty_src", [(k, "", "")], "has no src/ writing"),
                ("release_no_note", [(k, "-", "")], "without saying which object"),
                ("backtick", [(k, "`runtime_char`", "")], "holds a backtick"),
                ("unknown_ident", [(k, "NO_SUCH_NAME_XYZ", "")], "NO_SUCH_NAME_XYZ not in the headers"),
                ("twice_in_file", [(k, "0x1", ""), (k, "0x1", "")], "already listed on line")):
            with self.subTest(name):
                rec = self.copy_records(name)
                self.claim(rec, rows)
                self.only(self.roll(rec), "10", needle)

    def test_claimed_by_two_records(self):
        rec = self.copy_records("claims_twice")
        k = self.keys_of("named_const", 1)[0]
        self.claim(rec, [(k, "0x1", "")], "a.md")
        self.claim(rec, [(k, "0x1", "")], "b.md", release=False)
        self.only(self.roll(rec), "10", "is also claimed by data/a.md")
        # a release does not claim
        self.claim(rec, [(k, "-", "owned by a")], "b.md", release=False)
        self.assertEqual(self.roll(rec), [])

    def test_wrong_columns(self):
        rec = self.copy_records("claims_columns")
        self.add_rows(rec, [], extra=CLAIMS.replace("| key |", "| 鍵 |"))
        self.only(self.roll(rec), "10", "must hold a table")

    def test_complete_lists_every_unclaimed_vocabulary_key(self):
        rec = self.copy_records("claims_complete")
        k, k2 = self.keys_of("struct_field", 2)
        self.claim(rec, [(k, "0x1", "")])
        self.unclaim(rec, [k2])                        # at least one vocabulary key is left unclaimed
        res = D.data_rollcall(self.sim, rec, self.src_ids, self.headers, complete=True)
        # --complete also asks check 11 for every uint32 global of the closed list not yet typed
        other = [x for x in res.fails if not x.startswith("10. ")]
        self.assertTrue(all(x.startswith("11. uint32 global ") for x in other), other[:3])
        self.assertEqual(len(other), untyped_base(res))
        fails = [x for x in res.fails if x.startswith("10. ")]
        got = {x.split(" ")[1] for x in fails}
        want = {kk for kk, r in self.res.rres.recs.items() if r["class"] in D.VOCAB_CLASSES} - {k} - (self.base_claims - {k2})
        self.assertIn(k2, want)
        self.assertEqual(got, want)
        self.assertEqual(len(fails), len(want))


GTYPES = "\n## 全域型別\n\n| 位址 | 全域 | 型別 | 依據 |\n| --- | --- | --- | --- |\n"


class GlobalTypes(Base):
    """Check 11: the '## 全域型別' rows and the closed list of uint32 globals."""

    def test_closed_list_against_git_grep(self):
        base = D.uint32_base()
        # an independent reading, without the tool's pattern: every line of src/*.c at the base commit
        # that starts at column 0 outside comments, is no function (no parenthesis) and whose first
        # word after the qualifiers is uint32 declares the next word
        names = set()
        files = subprocess.run(["git", "ls-tree", "-r", "--name-only", D.UINT32_BASE, "src"], capture_output=True,
                               text=True, cwd=D.REPO).stdout.split()
        for path in (x for x in files if x.endswith(".c")):
            t = subprocess.run(["git", "show", f"{D.UINT32_BASE}:{path}"], capture_output=True, text=True,
                               encoding="utf-8", cwd=D.REPO).stdout
            in_comment = False
            for ln in t.split("\n"):
                was = in_comment
                if "/*" in ln and "*/" not in ln.split("/*", 1)[1]:
                    in_comment = True
                if "*/" in ln:
                    in_comment = False
                if was or not ln or ln[0] in " \t#/*" or "(" in ln:
                    continue
                words = ln.replace(";", " ; ").replace("=", " = ").replace("[", " [ ").split()
                while words and words[0] in ("static", "const", "volatile"):
                    words.pop(0)
                if len(words) > 2 and words[0] == "uint32" and words[2] in (";", "=", "["):
                    names.add(words[1])
        self.assertEqual({n for n, _ in base}, names)
        # every address is the label of that name in the base commit's snapshot
        snap = subprocess.run(["git", "show", f"{D.UINT32_BASE}:ghidra_snapshot/labels.txt"], capture_output=True,
                              text=True, encoding="utf-8", cwd=D.REPO).stdout
        for n, a in base:
            self.assertIn(f"{a} | Label | ", snap)
            self.assertTrue(re.search(rf"^{a} \| Label \| \w+ \| \w+ \| (?:\w+::)?{n}$", snap, re.M), (n, a))

    def gtype_row(self, addr: str, name: str, ctype: str = "uint8") -> str:
        return f"| {addr} | {name} | {ctype} | {self.basis()} |\n"

    def test_rows(self):
        # a global of the closed list whose current name is in src/ and is Ghidra's label at its
        # address (designs may rename some: any one that still holds will do)
        at = collections.defaultdict(set)
        for r in self.sim.df["labels"]:
            at[r["addr"]].add(r["name"])
        name, addr = next(((n, a) for n, a in D.uint32_base() if n in self.src_ids and n in at[a]), (None, None))
        if name is None:
            self.fail("no global of the closed list keeps its name in src/ and as Ghidra's label")

        def copy_untyped(case: str) -> Path:
            # the committed design that typed this global is taken out, so the test row is the only one
            rec = self.copy_records(case)
            self.untype(rec, addr)
            return rec
        rec = copy_untyped("gtypes_ok")
        self.add_rows(rec, [], extra=GTYPES + self.gtype_row(addr, name))
        res = D.data_rollcall(self.sim, rec, self.src_ids, self.headers)
        self.assertEqual(res.fails, [])
        self.assertIn(addr, res.gtypes)
        res = D.data_rollcall(self.sim, rec, self.src_ids, self.headers, complete=True)
        self.assertFalse([x for x in res.fails if f"uint32 global {name} " in x])
        self.assertEqual(len([x for x in res.fails if x.startswith("11. ")]), untyped_base(res))
        for case, extra, needle in (
                ("bad_addr", self.gtype_row("51a0c", name), "not 8 lowercase hex digits"),
                ("no_type", self.gtype_row(addr, name, ""), "needs the global's src/ name and its C type"),
                ("unknown_name", self.gtype_row(addr, "no_such_global_xyz"), "no_such_global_xyz not in the code of src/"),
                ("not_the_label", self.gtype_row(addr, "fd2_load_save_and_init_engine"), "Ghidra has no label")):
            with self.subTest(case):
                rec = copy_untyped(case)
                self.add_rows(rec, [], extra=GTYPES + extra)
                self.only(self.roll(rec), "11", needle)
        # the same address twice over two records; a design being written skips the src/ and label checks
        rec = copy_untyped("gtypes_twice")
        self.add_rows(rec, [], "a.md", GTYPES + self.gtype_row(addr, name))
        self.add_rows(rec, [], "b.md", GTYPES + self.gtype_row(addr, name))
        self.only(self.roll(rec), "11", "already typed in data/a.md")
        rec = copy_untyped("gtypes_design")
        self.add_rows(rec, [], extra=GTYPES + self.gtype_row(addr, "renamed_later"))
        self.assertEqual(D.data_rollcall(self.sim, rec, self.src_ids, self.headers, reviewed=False).fails, [])

    def test_a_global_written_another_way_in_src_is_decided(self):
        """A global of the closed list that src/ no longer has as a global: its label's '對應' row
        decides it; without that row --complete reports it."""
        at = collections.defaultdict(set)
        for r in self.sim.df["labels"]:
            at[r["addr"]].add(r["name"])
        gone = [(n, a) for n, a in D.uint32_base() if a and n not in self.src_ids and n in at[a]]
        res = D.data_rollcall(self.sim, self.complete, self.src_ids, self.headers, complete=True)
        mapped = [(n, a) for n, a in gone if a in res.gmapped]
        if not mapped:
            self.skipTest("no global of the closed list is written another way in src/")
        for n, a in mapped:
            self.assertNotIn(a, res.gtypes)
            self.assertFalse([x for x in res.fails if f"uint32 global {n} " in x])
        name, addr = mapped[0]
        rec = self.copy_records("gtypes_mapped")
        self.drop_table_rows(rec, "Ghidra 標籤", {addr})
        res = D.data_rollcall(self.sim, rec, self.src_ids, self.headers, complete=True)
        self.assertNotIn(addr, res.gmapped)
        self.assertTrue([x for x in res.fails if x.startswith(f"11. uint32 global {name} at {addr} ")], res.fails[:5])


class Guards(unittest.TestCase):
    def test_output_outside_workspace(self):
        with self.assertRaises(ValueError):
            D.collect_fresh(D.REPO / "tools")

    def test_facts_of_a_ghidra_ahead_by_a_rename_get_the_old_name_back(self):
        """In a worktree without the main checkout's newest rename, DataFacts.java's names are put
        back like those of the roll call's own facts."""
        out = D.WORKSPACE / "data_rollcall" / "test_rename"

        def run_facts(directory):
            directory.mkdir(parents=True)
            (directory / "refs.tsv").write_text("addr\tfunc\n00010000\tfd2_new\n", encoding="utf-8")
            return "facts"
        with mock.patch.object(D.rollcall, "collect_fresh", return_value=([], "e", "f")), \
                mock.patch.object(D.de, "run_facts", side_effect=run_facts), \
                mock.patch.object(D.rollcall.rename_log, "behind", return_value=[("fd2_old", "fd2_new")]):
            D.collect_fresh(out)
        self.assertIn("\tfd2_old\n", (out / "facts" / "refs.tsv").read_text(encoding="utf-8"))
        shutil.rmtree(out)


if __name__ == "__main__":
    unittest.main()
