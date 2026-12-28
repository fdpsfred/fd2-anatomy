"""Merge the game name tables with the authored identifier table.

Inputs:
    workspace/proper_noun_inventory/names.json   (extract_names.py)
    workspace/proper_noun_inventory/kb_compare.json (compare_kb.py)
    tools/proper_noun_inventory/data/proper_nouns.tsv (authored identifiers)
Output:
    workspace/proper_noun_inventory/proper_nouns.md
    (copied verbatim to assets/proper_nouns.md)

Checks (any failure exits non-zero, nothing is written):
  * every game id in character/unit/race/job/item/spell/chapter_subtitle has
    exactly one row, and the table has no id the game lacks;
  * identifiers match ^[A-Z][A-Z0-9_]*$ and are unique within a kind;
  * every `place` row's Chinese name occurs in the text of FDTXT.DAT (line ends and
    blanks left out);
  * every name the KB writes differently from the game (kb_compare.json) is mentioned in the
    table's existing column; ids the KB does not list are not checked.
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(REPO / "tools" / "decoders")]
from extract_names import GLYPHS, load_glyphs  # noqa: E402
from fdtxt_parser import FdtxtArchive  # noqa: E402

WS = REPO / "workspace" / "proper_noun_inventory"
TABLE = Path(__file__).resolve().parent / "data" / "proper_nouns.tsv"
KIND_OF_TABLE = {"character": "character", "unit": "unit", "race": "race",
                 "job": "job", "item": "item", "spell": "spell",
                 "chapter": "chapter_subtitle"}
TITLES = [("character", "角色（char_id 0x00–0x1F）"),
          ("unit", "敵我軍單位（char_id 0x44–0x87）"),
          ("race", "種族（race_id）"),
          ("job", "職業（job_id）"),
          ("item", "道具（item_id）"),
          ("spell", "法術（spell_id）"),
          ("chapter", "章節（chapter_id；中文為場景副標）"),
          ("place", "地名與組織（對白與副標）")]
IDENT = re.compile(r"^[A-Z][A-Z0-9_]*$")


def missing_places(names):
    """The names that no page of FDTXT.DAT has."""
    archive, glyphs = FdtxtArchive.from_default(), load_glyphs(GLYPHS)
    text = "\n".join("".join(glyphs[t.value].strip() for t in archive.tokenize_page(entry, page) if t.name == "GLYPH")
                     for entry in range(archive.entry_count) for page in range(archive.page_count(entry)))
    return [n for n in names if n not in text]


def main():
    game = json.loads((WS / "names.json").read_text(encoding="utf-8"))["tables"]
    kbc = json.loads((WS / "kb_compare.json").read_text(encoding="utf-8"))
    with TABLE.open(encoding="utf-8", newline="") as f:
        # trailing empty columns may be absent; DictReader then yields None
        entries = [{k: (v or "") for k, v in r.items()}
                 for r in csv.DictReader(f, delimiter="\t")]
    errors = []
    by_kind = {}
    for r in entries:
        by_kind.setdefault(r["kind"], []).append(r)
        if not IDENT.match(r["ident"]):
            errors.append(f"bad identifier {r['kind']} {r['id']} {r['ident']}")
    for kind, rows in by_kind.items():
        for ident, n in Counter(r["ident"] for r in rows).items():
            if n > 1:
                errors.append(f"duplicate identifier {kind} {ident} x{n}")
    for kind, table in KIND_OF_TABLE.items():
        gids = Counter(r["id"] for r in game[table])
        dids = Counter(int(r["id"], 16) for r in by_kind.get(kind, []))
        for i in gids:
            if dids[i] != 1:
                errors.append(f"{kind} 0x{i:02X}: {dids[i]} rows")
        for i in dids:
            if i not in gids:
                errors.append(f"{kind} 0x{i:02X}: id not in game table")
    errors += [f"place {name} not found in FDTXT.DAT"
               for name in missing_places([r["id"] for r in by_kind.get("place", [])])]
    for kind, v in kbc["kinds"].items():
        drows = {int(r["id"], 16): r for r in by_kind.get(kind, [])}
        for d in v["diffs"]:
            if d["kb"] is None:
                continue
            row = drows.get(d["id"])
            if row is None or d["kb"] not in row["existing"]:
                errors.append(f"KB diff {kind} 0x{d['id']:02X} {d['kb']} "
                              "not recorded in existing column")
    if errors:
        print("\n".join(errors))
        sys.exit(f"{len(errors)} check failures; nothing written")

    out = ["# 專有名詞識別字對照表", "",
           "遊戲專有名詞的英文識別字。命名規則見 `GLOSSARY.md`「專有名詞識別字」。", "",
           "- 中文名一律照遊戲字模：角色、單位、種族、職業、道具、法術、章節副標"
           "取自遊戲檔 FDTXT.DAT entry 0 名稱表，地名與組織取自對白、結局文字與章節副標。",
           "- 章節的中文名是存檔格顯示的場景副標，也就是本專案的章名；"
           "攻略本另有三章寫法不同，對照見 `chapters/_index.md`「章名的出處」。",
           "- 「識別字」欄只列識別字本體，類別前綴（如 `ITEM_`）與 enum 寫法見 `rebuild_info/src_conventions.md`「命名」。",
           "- 「src／知識庫既有寫法」欄記錄還留在 src/ 或知識庫、與名稱表或本表不一致的寫法，"
           "是待修正清單；空白表示沒有要修正的寫法。格式為以「; 」分隔的段落，每段是可省略的「來源: 」、"
           "以「 / 」分隔的寫法、可省略的「 (位置)」與可省略的「，」開頭附註；"
           "每種寫法在 src/、Ghidra、知識庫的出現位置由 `tools/proper_noun_occurrences/` 列出。",
           "- 本檔由 `tools/proper_noun_inventory/render_table.py` 產生，"
           "識別字的正本是 `tools/proper_noun_inventory/data/proper_nouns.tsv`。", ""]
    for kind, title in TITLES:
        rows = by_kind.get(kind, [])
        out += [f"## {title}", "", f"共 {len(rows)} 筆。", ""]
        if kind == "place":
            out += ["| 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |", "|---|---|---|---|"]
            for r in rows:
                out.append(f"| {r['id']} | `{r['ident']}` | {r['existing']} | {r['note']} |")
        else:
            names = {g["id"]: g["name"] for g in game[KIND_OF_TABLE[kind]]}
            out += ["| id | 中文名 | 識別字 | src／知識庫既有寫法 | 備註 |", "|---|---|---|---|---|"]
            for r in sorted(rows, key=lambda r: int(r["id"], 16)):
                i = int(r["id"], 16)
                zh = names[i] or "（空白）"
                out.append(f"| 0x{i:02X} | {zh} | `{r['ident']}` | {r['existing']} | {r['note']} |")
        out.append("")
    dst = WS / "proper_nouns.md"
    dst.write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"all checks passed; {len(entries)} rows -> {dst}")


if __name__ == "__main__":
    main()
