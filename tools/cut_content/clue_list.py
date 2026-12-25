"""The clue list of the cut-content survey: collects the clues of every source and puts clues about the
same function or data object in one bucket. It never decides whether a clue is cut content; usage: _index.md.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from program import OUT, REPO  # noqa: E402
from survey import Survey  # noqa: E402

RECORDS = Path("rebuild_info/records")
RUN = Path(".scratch/src-ghidra-refine-run")
RECORD = "函式層級判斷"
LE_DATA = "FD2.LE 的資料物件"          # what the data survey files executable data under
FORM_NAME_BASE = 1          # fd2_render_mini_char_status_panel adds 1 with INC EAX, so no enum has it
MAX_BUCKETS, MAX_CLUES = 60, 75       # what one judge reads
# Data buckets in reading order: an item and its name page belong to the same judge, so do a form and its pictures.
DATA_ORDER = ("data_fd2_battle_item_effect_table", "data_fd2_battle_spell_effect_table",
              "data_fd2_battle_spell_learning_table", "FDTXT.DAT 的頁", "data_fd2_chapter_town_metadata_table",
              "FDFIELD.DAT 的 pickups", "單位形態（角色、敵兵、友軍）", "DATO.DAT 的頭像與表情", "FDICON.B24",
              "FIGANI.DAT 的畫格", "data_fd2_battle_class_promotion_data_table", "FDFIELD.DAT 的 char_spawn_record",
              "FDFIELD.DAT 的 turn_events", "FDFIELD.DAT 的地圖格事件編號", "data_fd2_chapter_event_handler_table")
SHOWN = 12                  # related clues printed below a clue
CANDIDATE, EXCLUDED = "候選", "排除"
CLASSES = ("殘留內容", "空殼", "被封住的內容", "否定性結論")      # GLOSSARY.md
ADDRESS = re.compile(r"0x[0-9a-fA-F]+")
PROGRAM_ADDRESS = re.compile(r"\b(?:0x|000)([0-9a-fA-F]{5})\b")        # as the sources write one: 0x1234a or 0001234a
ENTRY_LIST = RUN / "cut_content_candidates.tsv"
ENTRY_COLUMNS = ("編號", "初步分類", "描述", "起點", "線索", "來源", "初判者")
VERIFYING_TICKET = "43"     # its follow-ups are clues
# Most items a design record hands over are about naming; these words say something is not used or not reached.
TRACE = re.compile("痕跡|未用|走不到|用不到|讀不到|沒有(?:任何)?(?:引用|參考|呼叫|讀取|讀者|作用|使用|寫入)|沒有人|沒有被|不被讀|不會|"
                   "不可能|永遠|恆|從未|從不|多餘|只寫|表外|第 (?:42|43|68) 張")


@dataclass(frozen=True)
class Clue:
    source: str
    where: str          # the function or data the source files the clue under
    text: str
    address: str = ""

    @property
    def key(self) -> str:
        """Names the clue in the verdicts; another text is another clue."""
        return hashlib.sha1("\t".join((self.source, self.where, self.address, self.text)).encode()).hexdigest()[:8]


def section(text: str, title: str) -> list[str]:
    """The top-level items of a "## title" section, each with the lines indented below it."""
    m = re.search(rf"^## {title}[ \t]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return [x.strip() for x in re.split(r"^(?:- |\d+\. )", m.group(1), flags=re.M)[1:]] if m else []


def function_records(root: Path):
    for f in sorted((root / RECORDS / "functions").glob("[!_]*.md")):
        for x in section(f.read_text(encoding="utf-8"), "痕跡候選"):
            if not re.match(r"無[。：，]", x):
                yield Clue(RECORD, f.stem, x)


def rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def follow_ups(root: Path):
    for r in rows(root / RUN / "phase1_followups.tsv"):
        if VERIFYING_TICKET in r["tickets"].split(","):
            yield Clue(f"第 1 階段後續事項第 {r['n']} 則", r["unit"], r["text"])


def handed_over(root: Path) -> list[Clue]:
    return [Clue("設計紀錄「交出的事項」", f.stem, x) for f in sorted((root / RECORDS / "data").glob("*.md"))
            for x in section(f.read_text(encoding="utf-8"), "交出的事項")]


def design_records(root: Path):
    return (c for c in handed_over(root) if TRACE.search(c.text))


def passed_over(root: Path) -> list[Clue]:
    """The items design_records() leaves out; someone has to read them, a word list cannot tell."""
    return [c for c in handed_over(root) if not TRACE.search(c.text)]


def ticket_comments(root: Path):
    for f in (root / RUN / "issues").glob("68-*.md"):
        for x in section(f.read_text(encoding="utf-8"), "Comments"):
            if re.match(r"第 \d+ 張[^：]*交接", x):
                yield Clue("第 68 張 Comments", f.stem, x)


def listed_clues(root: Path):
    for name in ("cut_content_clues.tsv", "cut_content_added_clues.tsv"):
        for r in rows(root / RUN / name):
            kind = f"（{r['資源種類']}，{r['狀態']}）" if r.get("資源種類") else ""
            yield Clue(r["來源"], r["函式或資料"], r["原文"] + kind, r["位址"])


def unreached(survey: Survey):
    """The game functions nothing leads to from the entry point, with who refers to each."""
    p = survey.p
    for f in sorted(n for n in p.ghidra.functions if n.startswith("fd2_") and n not in survey.reach):
        at = p.addr_of_func(f)
        by = [f"{c} {a:#x}" for c, a in p.calls.get(f, [])]
        for slot in sorted(s for s, t in p.fix.items() if t == at):
            by.append(f"{p.func_at(slot) or p.symbol(slot)} {slot:#x}")
        yield Clue("原版走不到的函式", f, "從程式進入點走不到。"
                   + ("指到它的只有：" + "、".join(by) if by else "沒有任何呼叫、跳躍或指標指到它"), f"{at:#x}")


def collect(root: Path) -> list[Clue]:
    return [c for read in (function_records, follow_ups, design_records, ticket_comments, listed_clues) for c in read(root)]


def problems(clues: list[Clue], verdicts: list[dict], entries: list[dict]) -> list[str]:
    """What keeps the verdicts from covering every clue; empty when nothing is missing."""
    known, judged, out = {c.key: c for c in clues}, set(), []
    for v in verdicts:
        k = v["線索"]
        if k not in known:
            out.append(f"{k}：沒有這則線索（來源改過，或編號寫錯）")
        for ok, what in ((v["結論"] in (CANDIDATE, EXCLUDED), "結論不是「候選」或「排除」"), (v["說明"], "沒有說明"),
                         (ADDRESS.search(v["依據"]), "依據沒有位址"), (v["判斷者"], "沒有判斷者"),
                         (v["結論"] != CANDIDATE or v["初步分類"] in CLASSES, "候選沒有寫分類")):
            if not ok:
                out.append(f"{k}：{what}")
        judged.add(k)
    out += [f"{k}：沒有結論（{c.where}：{c.text[:40]}）" for k, c in known.items() if k not in judged]
    wanted = {v["線索"] for v in verdicts if v["結論"] == CANDIDATE}
    listed: set[str] = set()
    numbers: set[str] = set()
    for e in entries:
        n, keys = e["編號"], set(filter(None, e["線索"].split("、")))
        for ok, what in ((n not in numbers, "編號重複"), (e["初步分類"] in CLASSES, "分類不在 GLOSSARY.md 裡"),
                         (e["描述"], "沒有描述"), (ADDRESS.search(e["起點"]), "起點沒有位址"), (keys, "沒有線索"),
                         (keys <= wanted, f"線索 {'、'.join(sorted(keys - wanted))} 沒有判成候選")):
            if not ok:
                out.append(f"條目 {n}：{what}")
        numbers.add(n)
        listed |= keys
    out += [f"{k}：判成候選，但不在任何條目裡" for k in sorted(wanted - listed)]
    return out


def fill(entry: dict, clues: list[Clue], verdicts: list[dict]) -> dict:
    """The entry with the columns that follow from its clues: where each comes from and who judged it."""
    keys = entry["線索"].split("、")
    known = {c.key: c for c in clues}
    sources = []
    for k in keys:
        c = known[k]
        where = c.address or "、".join(f"0x{a}" for a in PROGRAM_ADDRESS.findall(c.text))
        sources.append(f"{c.source}：{c.where}" + (f"（{where}）" if where else ""))
    judges = dict.fromkeys(v["判斷者"] for k in keys for v in verdicts if v["線索"] == k)
    return {**entry, "來源": "；".join(dict.fromkeys(sources)), "初判者": "、".join(judges)}


class ClueBook:
    """The clues of a checkout together with FD2.LE."""

    def __init__(self, survey: Survey | None = None, root: Path = REPO):
        self.survey = survey or Survey()
        self.root = root

    def all_buckets(self) -> dict[str, list[Clue]]:
        return self.buckets(collect(self.root) + list(unreached(self.survey)))

    def buckets(self, clues: list[Clue]) -> dict[str, list[Clue]]:
        out: dict[str, list[Clue]] = {}
        for c in clues:
            out.setdefault(self.subject(c), []).append(c)
        return out

    def subject(self, c: Clue) -> str:
        """What the clue is about: the function or data the source files it under, or the first one its
        text names when the source files it under something wider."""
        if c.source == RECORD or c.address and c.where != LE_DATA:
            return c.where
        return next(iter(self.named(c.address or c.text)), c.where)

    def named(self, text: str) -> dict[str, None]:
        """Functions and data objects of FD2.LE a text names, by name or by address, in order."""
        p, out = self.survey.p, {}
        for m in re.finditer(r"\b(?:data_)?fd2_\w+|\bmain\b|\b0x[0-9A-Fa-f]{5}\b", text, re.A):
            if not m.group().startswith("0x"):
                if m.group() in p.ghidra.addresses or m.group() in p.ghidra.functions:
                    out[m.group()] = None
            elif p.ghidra.in_memory(int(m.group(), 16)):
                a = int(m.group(), 16)
                out[p.func_at(a) or p.symbol(a).split("+")[0]] = None
        return out

    def related(self, clues: list[Clue]) -> dict[Clue, list[Clue]]:
        """For each clue the clues of other buckets that name what it is about, are named by it, or are
        about the same numbered item, spell or form (its picture, its name page)."""
        about = {c: self.subject(c) for c in clues}
        by: dict[object, list[Clue]] = {}
        for c, s in about.items():
            by.setdefault(s, []).append(c)
            for n in self.numbered(c):
                by.setdefault(n, []).append(c)
        out: dict[Clue, dict[Clue, None]] = {c: {} for c in clues}
        for c in clues:
            for tag in [*self.named(c.text), *self.numbered(c)]:
                for d in by.get(tag, []):
                    if about[d] != about[c]:
                        out[c][d] = out[d][c] = None
        return {c: list(ds) for c, ds in out.items()}

    def numbered(self, c: Clue) -> set[tuple[str, int]]:
        """The items, spells and forms the clue is about; a name page counts as what it names."""
        head = c.text.split("：")[0]
        out = {("形態" if kind == "頭像" else kind, int(n, 16))
               for kind, n in re.findall(r"(道具|法術|形態|頭像) (0x[0-9a-f]+)", head)}
        if head.startswith("全遊戲文字第"):
            kinds = {"GAME_TEXT_ITEM_NAME_BASE": "道具", "GAME_TEXT_SPELL_NAME_BASE": "法術"}
            bases = {v: kinds.get(n) for n, v in self.survey.p.enum("game_text_page").items() if n.endswith("_BASE")}
            bases[FORM_NAME_BASE] = "形態"
            page = int(head.split("第 ")[1].split(" 頁")[0], 16)
            base = max((b for b in bases if b <= page), default=None)
            if base is not None and bases[base]:
                out.add((bases[base], page - base))
        return out

    def subsystem(self, bucket: str) -> str:
        """The src/ folder that defines a function or data object; game files come last, by kind."""
        if bucket in DATA_ORDER:
            return f"~{DATA_ORDER.index(bucket):02}"
        found = [f for f, names in self.survey.p.facts.src_defined.items() if f.endswith(".c") and bucket in names]
        return Path(found[0]).parent.name if found else "~99"

    def batches(self, buckets: dict[str, list[Clue]]) -> list[list[str]]:
        """Bucket names per judge, neighbours in the program together."""
        def address(b: str) -> int:
            if b in self.survey.p.ghidra.functions:
                return self.survey.p.addr_of_func(b)
            return min((int(a, 16) for c in buckets[b] for a in PROGRAM_ADDRESS.findall(c.address + " " + c.text)),
                       default=0)
        out: list[list[str]] = [[]]
        clues = 0
        for b in sorted(buckets, key=lambda b: (self.subsystem(b), address(b), b)):
            if out[-1] and (len(out[-1]) == MAX_BUCKETS or clues + len(buckets[b]) > MAX_CLUES):
                out.append([])
                clues = 0
            out[-1].append(b)
            clues += len(buckets[b])
        return out

    def verdicts(self) -> list[dict[str, str]]:
        return [r for f in sorted((self.root / RUN / "cut_content_judged").glob("*.tsv")) for r in rows(f)]

    def write_batches(self, out: Path) -> list[Path]:
        """One work sheet per batch of the clues that have no verdict yet."""
        buckets = self.all_buckets()
        done = {v["線索"] for v in self.verdicts()}
        related = self.related([c for cs in buckets.values() for c in cs])
        about = {c.key: b for b, cs in buckets.items() for c in cs}
        left = {b: rest for b, cs in buckets.items() if (rest := [c for c in cs if c.key not in done])}
        out.mkdir(parents=True, exist_ok=True)
        for f in out.glob("*.md"):
            f.unlink()
        files = []
        for i, names in enumerate(self.batches(left) if left else [], 1):
            lines = []
            for b in names:
                lines += [f"## {b}", ""]
                for c in left[b]:
                    lines += [f"### {c.key}", f"來源：{c.source}（{c.where}{'，' + c.address if c.address else ''}）",
                              c.text]
                    lines += [f"- 相關線索 {d.key}（{about[d.key]}）{'' if about[d.key] in names else '［別批］'}：{d.text[:120]}"
                              for d in related[c][:SHOWN]]
                    if len(related[c]) > SHOWN:
                        lines.append(f"- 另有 {len(related[c]) - SHOWN} 則相關線索，見 clues.tsv")
                    lines.append("")
            files.append(out / f"{i:02}.md")
            files[-1].write_text("\n".join(lines), encoding="utf-8")
        return files


def write(path: Path, columns, table) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, columns, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(table)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="刪減與未用的線索清單（用法見 _index.md）")
    ap.add_argument("command", choices=("clues", "batches", "passed-over", "entries", "check"))
    command = ap.parse_args(argv).command
    sys.stdout.reconfigure(encoding="utf-8")
    if command == "passed-over":
        out = OUT / "passed_over.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n\n".join(f"### {c.where}\n{c.text}" for c in passed_over(REPO)), encoding="utf-8")
        print(out)
        return 0
    book = ClueBook()
    if command == "batches":
        for f in book.write_batches(OUT / "batches"):
            print(f)
        return 0
    buckets, verdicts, listed = book.all_buckets(), book.verdicts(), rows(REPO / ENTRY_LIST)
    clues = [c for cs in buckets.values() for c in cs]
    if command == "clues":
        write(OUT / "clues.tsv", ("桶", "線索", "來源", "函式或資料", "位址", "原文"),
              ({"桶": b, "線索": c.key, "來源": c.source, "函式或資料": c.where, "位址": c.address, "原文": c.text}
               for b, cs in buckets.items() for c in cs))
        for n, k in Counter(re.sub(r"第 \d+ 則$", "", c.source) for c in clues).items():
            print(f"{n}\t{k}")
        print(f"合計\t{len(clues)} 則，{len(buckets)} 桶")
        return 0
    found = problems(clues, verdicts, listed)
    if command == "entries" and not found:
        write(REPO / ENTRY_LIST, ENTRY_COLUMNS, (fill(e, clues, verdicts) for e in listed))
    print("\n".join(found))
    print(f"{len(clues)} 則線索、{len(buckets)} 桶、{len(listed)} 條候選條目，{len(found)} 個問題")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
