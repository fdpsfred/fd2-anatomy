"""Roll call of the knowledge base: is every line of a document covered by a judge's check record?

    python tools/kb_rollcall/kb_rollcall.py scope [--list]
    python tools/kb_rollcall/kb_rollcall.py check <document>... | --ticket N | --all
    python tools/kb_rollcall/kb_rollcall.py stamp <document>...
    python tools/kb_rollcall/kb_rollcall.py update <document>... | --ticket N | --all
    python tools/kb_rollcall/kb_rollcall.py changes [<document>... | --ticket N | --all]

`scope` says which ticket answers for each .md of the repo. `check` is read-only and exits with 1
when a document does not pass. `stamp` writes the fingerprint of segments that have none; `update`
moves the ranges of segments whose text only moved. Neither touches a claim or a verdict, and stamp
never replaces a fingerprint. `changes` lists what the records say was corrected or deleted.
Needs Ghidra with FD2.LE open (check only). Usage: _index.md; what is checked: checks.md.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import refs  # noqa: E402
from compare_cli import RECORDS, doc_name, run_rule  # noqa: E402
from facts import OUT, REPO, Facts, code_only, defined, definition_lines  # noqa: E402
from kb_doc import Claim, Doc, Outcome, Record, Segment, read_record, relocate, runs  # noqa: E402

# (ticket or None for excluded, pattern of the path, what it is); each .md must match exactly one row
SCOPE = [
    (39, r"(resource_info|assets)/.*", "資源資訊與素材"),
    (42, r"program_info/.*", "程式資訊"),
    (43, r"cut_content/.*", "刪減與未用"),
    (46, r"chapters/.*", "章節"),
    (47, r"rebuild_info/(?!records/).*|(tools|tests|ghidra_snapshot)/.*", "重建資訊、工具、測試"),
    (48, r"[^/]+|docs/.*|\.claude/skills/[^/]+/(SKILL|README)\.md", "根目錄文件、docs/、skill 的說明檔"),
    (None, r"rebuild_info/records/.*", "判斷者紀錄"),
    (None, r"(legacy|workspace|\.scratch)/.*", "過時、暫存、議題"),
    (None, r"\.claude/skills/fd2-knowledge/data/.*", "攻略本原文"),
    (None, r"\.claude/skills/ghidra-usage/(?!(SKILL|README)\.md$).*", "Ghidra MCP 附的工作流程原文，不是本專案的說法"),
]
EVIDENCE_KINDS = ("src", "ghidra", "data", "repo", "commit", "run", "ext", "compare", "infer")
LINES = r"(\d+(?:-\d+)?(?:,\s*\d+(?:-\d+)?)*)"


def owners(path: str) -> list[tuple[int | None, str]]:
    return [(t, what) for t, rx, what in SCOPE if re.fullmatch(rx, path)]


def ticket_of(path: str) -> int | None:
    return next((t for t, _ in owners(path)), None)


def in_scope(facts: Facts, ticket: int | None = None) -> list[str]:
    return sorted(f for f in facts.files if f.endswith(".md")
                  and (t := ticket_of(f)) is not None and ticket in (None, t))


# ---------------------------------------------------------------- check ------------------------
@dataclass
class Result:
    doc: str
    fails: list[str] = field(default_factory=list)
    segments: int = 0
    claims: int = 0
    compared: list[str] = field(default_factory=list)


def check_evidence(kind: str, where: str, commit: str, facts: Facts, rules: dict) -> str | None:
    """Why this evidence does not hold, or None."""
    if kind not in EVIDENCE_KINDS:
        return f"證據種類 {kind!r} 不是 {'、'.join(EVIDENCE_KINDS)}"
    if not where:
        return f"證據 {kind} 沒有寫位置或內容"
    if kind in ("src", "repo"):
        m = re.fullmatch(r"([^\s:]+)(?::" + LINES + r")?(?:\s+(\w+))?", where)
        if not m or (kind == "src" and not (m.group(1).startswith("src/") and m.group(2))):
            return f"證據 {kind} 要寫成「{'src/檔案:行-行 [名稱]' if kind == 'src' else '檔案[:行-行]'}」：{where}"
        path, spans, name = m.groups()
        if path.startswith(("legacy/", "workspace/")):
            return f"不能以 {path} 當證據"
        if not spans:
            return None if (path in facts.files or path.rstrip("/") in facts.dirs
                            or facts.deleted_since(path)) else f"證據的檔案不存在：{path}"
        text = facts.at_commit(commit, path)
        if text is None and kind == "repo" and (last := facts.deleted_since(path)):
            text = facts.at_commit(last, path)
        if text is None:
            return f"{commit} 沒有 {path}"
        n = len(text.splitlines())
        for a, b in span_list(spans):
            if not 1 <= a <= b <= n:
                return f"{path} 在 {commit} 只有 {n} 行，沒有 {a}-{b}"
        if name:
            code = code_only(text)
            if name not in defined(path, code):
                return f"{path} 在 {commit} 沒有定義 {name}"
            at = definition_lines(path, code, name)
            if not any(at & set(range(a, b + 1)) for a, b in span_list(spans)):
                return f"{path}:{spans} 不在 {name} 之內；{commit} 中它在 {min(at)}-{max(at)}"
        return None
    if kind == "ghidra":
        g = facts.ghidra
        if where.startswith("/"):
            return None if where in g.types else f"Ghidra 沒有型別 {where}"
        m = re.fullmatch(r"(0[xX][0-9A-Fa-f]+(?:-0[xX][0-9A-Fa-f]+)?(?:,\s*0[xX][0-9A-Fa-f]+(?:-0[xX][0-9A-Fa-f]+)?)*)"
                         r"(?:\s+(\w+))?", where)
        if not m:
            return f"證據 ghidra 要寫成「0x位址[-0x位址] [名稱]」或型別的完整路徑：{where}"
        for part in re.split(r",\s*", m.group(1)):
            ends = [int(x, 16) for x in part.split("-")]
            if ends != sorted(ends) or not all(g.in_memory(a) for a in ends):
                return f"Ghidra 沒有這個位址範圍：{part}"
            if m.group(2) and not any(a in g.addresses.get(m.group(2), ()) or g.in_function(m.group(2), a)
                                      or g.in_item(m.group(2), a) for a in ends):
                return f"{part} 不在 {m.group(2)} 之內"
        return None
    if kind == "data":
        m = re.fullmatch(r"([\w.~-]+)(?:\[(0[xX][0-9A-Fa-f]+|\d+)\])?(?:\+(0[xX][0-9A-Fa-f]+)(?:-(0[xX][0-9A-Fa-f]+))?)?",
                         where)
        if not m or not (m.group(2) or m.group(3)):
            return f"證據 data 要寫成「檔名+0x位移[-0x位移]」、「檔名[筆]」或「檔名[筆]+0x位移」：{where}"
        name, entry, first, last = m.groups()
        if name.upper() not in facts.game_files:
            return f"遊戲檔資料夾沒有 {name}"
        size = facts.game_files[name.upper()].stat().st_size
        if entry:
            try:
                entries = facts.dat_entries(name)
            except ValueError:
                return f"{name} 不是 LLLLLL 格式，不能用 [筆]"
            if int(entry, 0) >= len(entries):
                return f"{name} 只有 {len(entries)} 筆"
            size = entries[int(entry, 0)][1] - entries[int(entry, 0)][0]
        ends = [int(x, 16) for x in (first, last) if x]
        return None if ends == sorted(ends) and all(e < size for e in ends) else f"{where} 超出範圍 0x{size:X}"
    if kind == "commit":
        return None if re.fullmatch(r"[0-9a-f]{7,40}", where) and facts.has_commit(where) else f"沒有 commit {where}"
    if kind == "compare":
        return None if where in rules else f"紀錄沒有「## 比對 {where}」"
    return None                                        # run, ext, infer: words for a reader, nothing to look up


def span_list(spans: str) -> list[tuple[int, int]]:
    out = []
    for p in re.split(r",\s*", spans):
        a, _, b = p.partition("-")
        out.append((int(a), int(b or a)))
    return out


def check_claims(claims: list[Claim], commit: str, facts: Facts, rec: Record, fail) -> None:
    for c in claims:
        for kind, where in c.evidence:
            if why := check_evidence(kind, where, commit, facts, rec.rules):
                fail(f"紀錄第 {c.line} 行：{why}")


def check_segment(path: str, doc: Doc, s: Segment, facts: Facts, outcomes: dict[str, Outcome], fail) -> None:
    lines = doc.lines[s.first - 1:s.last]
    content = [n for n in doc.content_lines() if s.first <= n <= s.last]
    kinds = {k for c in s.claims for k, _ in c.evidence}
    if "infer" in kinds and not any("推論" in l for l in lines):
        fail(f"{s.where}：證據是 infer 的說法，正文要明確標成「推論」")
    for c in s.claims:
        if c.verdict == "改成連結":
            originals = {w for k, w in c.evidence if k == "repo"}
            linked = refs.linked_files(path, lines, facts)
            if not originals:
                fail(f"{s.where}：結論是「改成連結」時，證據要有 repo <正本文件>")
            for o in sorted(originals - linked):
                fail(f"{s.where}：結論是「改成連結」，但這一段沒有指向 {o} 的 Markdown 連結")
    cited = {w for c in s.claims for k, w in c.evidence if k == "compare" and w in outcomes}
    if not cited:
        return
    compared = set().union(*(outcomes[w].lines for w in cited))
    if not compared & set(content):
        fail(f"{s.where}：證據寫 compare，但這一段沒有任何一行在比對的範圍內")
    if any(k != "compare" for c in s.claims for k, _ in c.evidence):
        return
    if rest := [n for n in content if n not in compared]:
        fail(f"{s.where}：只有 compare 一種證據，但 L{rest[0]} 等 {len(rest)} 行不在比對的範圍內")
    if by_hand := [x for w in sorted(cited) for x in outcomes[w].by_hand]:
        fail(f"{s.where}：{'、'.join(by_hand)}不由比對涵蓋，要另外寫說法與證據")


def check(path: str, facts: Facts, docs: Path = REPO, records: Path = RECORDS) -> Result:
    r = Result(path)
    fail = r.fails.append
    if ticket_of(path) is None:
        fail("不屬於 SCOPE 中任何一張票")
        return r
    if not (records / path).is_file():
        fail(f"沒有核對紀錄 {(records / path).as_posix()}")
        return r
    rec = read_record(records / path)
    r.fails += [f"紀錄格式 {e}" for e in rec.errors]
    if rec.title != path:
        fail(f"紀錄的標題是 {rec.title!r}，應為文件路徑 {path}")
    for commit in {rec.commit} | {s.commit for s in rec.segments if s.commit}:
        if commit and not facts.has_commit(commit):
            fail(f"沒有 commit {commit}")
            return r
    r.segments, r.claims = len(rec.segments), sum(len(s.claims) for s in rec.segments) + len(rec.deleted)
    check_claims(rec.deleted, rec.commit, facts, rec, fail)
    if not (docs / path).is_file():
        if rec.segments or not rec.deleted:
            fail("文件不存在；整份刪除的文件，紀錄只留「## 刪除」一節")
        return r
    doc = Doc.read(docs / path)

    # ranges and fingerprints
    stamped = [s for s in rec.segments if s.fingerprint]
    current = [s for s in rec.segments if s.last <= len(doc.lines)
               and (not s.fingerprint or doc.fingerprint(s.first, s.last) == s.fingerprint)]
    moved: set[int] = set()
    if len(current) < len(rec.segments):
        placed, _ = relocate(doc, stamped)
        moved = {id(stamped[k]) for k in placed}
    for s in rec.segments:
        if not s.fingerprint:
            fail(f"{s.where}：還沒有指紋；核對完成後執行 stamp")
        if any(s is c for c in current):
            continue
        fail(f"{s.where}：行範圍過期，文字沒變；執行 update" if id(s) in moved
             else f"{s.where}：這一段的文字改變了（或行範圍寫錯），要重新核對")
    covered: dict[int, Segment] = {}
    for s in sorted(current, key=lambda s: s.first):
        content = [n for n in doc.content_lines() if s.first <= n <= s.last]
        if not content:
            fail(f"{s.where}：這個範圍沒有內容")
        for n in content:
            if n in covered:
                fail(f"{s.where}：L{n} 已經在 {covered[n].where}")
                break
            covered[n] = s
    for a, b in runs([n for n in doc.content_lines() if n not in covered]):
        fail(f"L{a}-{b} 沒有被任何一段（現況相符的）涵蓋：{doc.line(a).strip()[:40]}")

    # comparisons, claims and references
    outcomes = {name: run_rule(doc, rule, facts) for name, rule in rec.rules.items()}
    for name, o in outcomes.items():
        r.compared.append(f"{name}：{o.summary or '無法比對'}")
        r.fails += [f"比對 {name}：{d}" for d in o.diffs]
        if not any(("compare", name) in c.evidence for s in rec.segments for c in s.claims):
            fail(f"比對 {name}：沒有任何一段以它當證據")
    for s in rec.segments:
        check_claims(s.claims, s.commit or rec.commit, facts, rec, fail)
    for s in current:
        check_segment(path, doc, s, facts, outcomes, fail)
    text = {n for name, o in outcomes.items() if rec.rules[name].spec.get("kind") == "text" for n in o.lines}
    used = set()
    for n, ref, why in refs.check(path, doc, facts, text):
        if ref in rec.exempt:
            used.add(ref)
        else:
            fail(f"引用 L{n} {ref}：{why}")
    for ref in rec.exempt:
        if ref not in used:
            fail(f"引用例外 {ref}：正文沒有這個不成立的引用，刪掉這一列")
    return r


# ---------------------------------------------------------------- the two edits a script may make
def rewrite_headings(record: Path, new: dict[int, str]) -> None:
    """Replace the segment heading at each given line; everything else stays byte for byte."""
    raw = record.read_bytes().decode("utf-8")
    lines = raw.split("\n")
    for n, text in new.items():
        lines[n - 1] = text + ("\r" if lines[n - 1].endswith("\r") else "")
    record.write_bytes("\n".join(lines).encode("utf-8"))


def stamp(path: str, docs: Path, records: Path) -> tuple[int, list[str]]:
    """(segments stamped, problems)."""
    rec, doc = read_record(records / path), Doc.read(docs / path)
    new = {}
    for s in rec.segments:
        if s.fingerprint is None:
            if s.last > len(doc.lines):
                return 0, [f"{s.where}：文件只有 {len(doc.lines)} 行，沒有寫入任何指紋"]
            new[s.line] = f"## {s.where} {doc.fingerprint(s.first, s.last)}"
    rewrite_headings(records / path, new)
    return len(new), []


def update(path: str, docs: Path, records: Path) -> tuple[int, list[str]]:
    """(ranges moved, segments left to the judge)."""
    rec, doc = read_record(records / path), Doc.read(docs / path)
    stamped = [s for s in rec.segments if s.fingerprint]
    if all(s.last <= len(doc.lines) and doc.fingerprint(s.first, s.last) == s.fingerprint for s in stamped):
        return 0, []
    placed, lost = relocate(doc, stamped)
    new = {}
    for k, (a, b) in placed.items():
        s = stamped[k]
        if (a, b) != (s.first, s.last):
            new[s.line] = f"## L{a}-{b} {s.fingerprint}"
    rewrite_headings(records / path, new)
    return len(new), [f"{stamped[k].where}（紀錄第 {stamped[k].line} 行）：文字改變了，或同樣的文字有好幾處而無法決定是哪一處，要重新核對"
                      for k in sorted(lost)]


def changes(paths: list[str], records: Path) -> str:
    """Every corrected, linked or deleted claim of the records, by document."""
    out = ["# 核對時修改、改成連結或刪除的說法", ""]
    for path in paths:
        if not (records / path).is_file():
            continue
        rec = read_record(records / path)
        rows = [(s.where, c) for s in rec.segments for c in s.claims if c.verdict != "保留"]
        rows += [("（已刪除）", c) for c in rec.deleted]
        if rows:
            cell = lambda x: x.replace("|", "\\|")  # noqa: E731
            out += [f"## {path}", "", "| 位置 | 結論 | 說法 | 說明 | 證據 |", "| --- | --- | --- | --- | --- |"]
            out += [f"| {where} | {c.verdict} | {cell(c.text)} | {cell(c.note)} | "
                    + cell("；".join(f"{k} {w}" for k, w in c.evidence)) + " |" for where, c in rows]
            out.append("")
    return "\n".join(out)


# ---------------------------------------------------------------- command line
def print_scope(facts: Facts, listing: bool) -> int:
    docs = sorted(f for f in facts.files if f.endswith(".md"))
    odd = [f for f in docs if len(owners(f)) != 1]
    for t, _, what in SCOPE:
        mine = [f for f in docs if owners(f) == [(t, what)]]
        n = sum(len(Doc.read(REPO / f).lines) for f in mine)
        print(f"{'第 %d 張' % t if t else '排除'}\t{len(mine)} 份\t{n} 行\t{what}")
        if listing:
            folders: dict[str, int] = {}
            for f in mine:
                if t:
                    print(f"\t{f}")
                else:
                    folders[f.rsplit("/", 1)[0]] = folders.get(f.rsplit("/", 1)[0], 0) + 1
            for d, k in folders.items():
                print(f"\t{d}/ {k} 份")
    print(f"共 {len(docs)} 份；不屬於任何一列或同時屬於兩列的 {len(odd)} 份")
    for f in odd:
        print(f"\t{f}")
    return 1 if odd else 0


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scope", help="範圍清單").add_argument("--list", action="store_true", help="列出每一份文件")
    for name, text in (("check", "點名，不改任何檔案"), ("stamp", "替還沒有指紋的段落寫入指紋"),
                       ("update", "文字沒變只搬了位置的段落，更新行範圍"), ("changes", "列出修改與刪除的說法")):
        p = sub.add_parser(name, help=text)
        p.add_argument("docs_", metavar="文件", nargs="*", help="從 repo 根目錄算起的路徑")
        if name != "stamp":
            p.add_argument("--ticket", type=int, choices=[t for t, _, _ in SCOPE if t], help="這張票範圍內的全部文件")
            p.add_argument("--all", action="store_true", help="範圍內的全部文件")
        p.add_argument("--docs", type=Path, default=REPO, help="從這個資料夾讀文件（測試用的複本）")
        p.add_argument("--records", type=Path, default=RECORDS, help="核對紀錄的資料夾")
    a = ap.parse_args(argv)
    facts = Facts()
    if a.cmd == "scope":
        return print_scope(facts, a.list)
    whole = getattr(a, "all", False) or getattr(a, "ticket", None) is not None
    if whole == bool(a.docs_) and not (a.cmd == "changes" and not whole):
        ap.error("要給文件路徑，或 --ticket、--all 其中一種")
    paths = [doc_name(d) for d in a.docs_]
    if not paths:
        ticket = getattr(a, "ticket", None)
        paths = in_scope(facts, ticket)
        # records of documents that are gone
        paths += sorted(p for x in a.records.rglob("*.md") if (p := x.relative_to(a.records).as_posix()) != "_index.md"
                        and p not in paths and p not in facts.files and ticket in (None, ticket_of(p)))
    if a.cmd == "changes":
        missing = [] if not a.docs_ else [p for p in paths if not (a.records / p).is_file()]
        text = changes(paths, a.records)
        print(text)
        if not a.docs_:
            OUT.mkdir(parents=True, exist_ok=True)
            name = f"changes-{a.ticket}.md" if a.ticket else "changes.md"
            (OUT / name).write_text(text, encoding="utf-8", newline="\n")
        print(*(f"沒有核對紀錄：{p}" for p in missing), sep="\n", file=sys.stderr, end="\n" if missing else "")
        return 1 if missing else 0
    failed = 0
    for k, path in enumerate(paths, 1):
        if a.cmd == "check":
            r = check(path, facts, a.docs, a.records)
            fails = r.fails
            lines = [f"[{k}/{len(paths)}] {path}: {'未通過，%d 項' % len(fails) if fails else '通過'}"
                     f"（{r.segments} 段、{r.claims} 筆說法）", *(f"  {c}" for c in r.compared), *(f"  FAIL {x}" for x in fails)]
            report = OUT / "check" / f"{path}.txt"
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
            print("\n".join(lines), flush=True)
        elif not (a.records / path).is_file() or not (a.docs / path).is_file():
            fails = [] if whole else ["沒有文件或核對紀錄"]
            print(*(f"{path}: {x}" for x in fails), sep="\n", end="\n" if fails else "")
        else:
            n, fails = (stamp if a.cmd == "stamp" else update)(path, a.docs, a.records)
            print(f"{path}: {'寫入 %d 段的指紋' % n if a.cmd == 'stamp' else '搬動 %d 段的行範圍' % n}")
            for x in fails:
                print(f"  {x}")
        failed += bool(fails)
    if len(paths) > 1:
        print(f"{len(paths) - failed} 份通過，{failed} 份未通過" if a.cmd == "check" else f"{failed} 份有要處理的段落")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
