"""Merge the game name tables with the authored identifier draft.

Inputs:
    workspace/proper_noun_inventory/names.json   (extract_names.py)
    workspace/proper_noun_inventory/kb_compare.json (compare_kb.py)
    tools/proper_noun_inventory/data/draft.tsv   (authored draft)
Output:
    workspace/proper_noun_inventory/proper_noun_draft.md

Checks (any failure exits non-zero, nothing is written):
  * every game id in character/unit/race/job/item/spell/chapter_subtitle has
    exactly one draft row, and the draft has no id the game lacks;
  * draft identifiers match ^[A-Z][A-Z0-9_]*$ and are unique within a kind;
  * every `place` row's Chinese name occurs in chapters/*.md or
    assets/text/endgame_text.md;
  * every KB name diff found by compare_kb.py is mentioned in the draft's
    existing column (so no KB inconsistency is silently dropped).
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
WS = REPO / "workspace" / "proper_noun_inventory"
DRAFT = Path(__file__).resolve().parent / "data" / "draft.tsv"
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


def main():
    game = json.loads((WS / "names.json").read_text(encoding="utf-8"))["tables"]
    kbc = json.loads((WS / "kb_compare.json").read_text(encoding="utf-8"))
    with DRAFT.open(encoding="utf-8", newline="") as f:
        # trailing empty columns may be absent; DictReader then yields None
        draft = [{k: (v or "") for k, v in r.items()}
                 for r in csv.DictReader(f, delimiter="\t")]
    errors = []
    by_kind = {}
    for r in draft:
        by_kind.setdefault(r["kind"], []).append(r)
        if not IDENT.match(r["draft"]):
            errors.append(f"bad identifier {r['kind']} {r['id']} {r['draft']}")
    for kind, rows in by_kind.items():
        for ident, n in Counter(r["draft"] for r in rows).items():
            if n > 1:
                errors.append(f"duplicate identifier {kind} {ident} x{n}")
    for kind, table in KIND_OF_TABLE.items():
        gids = Counter(r["id"] for r in game[table])
        dids = Counter(int(r["id"], 16) for r in by_kind.get(kind, []))
        for i in gids:
            if dids[i] != 1:
                errors.append(f"{kind} 0x{i:02X}: {dids[i]} draft rows")
        for i in dids:
            if i not in gids:
                errors.append(f"{kind} 0x{i:02X}: draft id not in game table")
    corpus = "".join(p.read_text(encoding="utf-8") for p in
                     sorted((REPO / "chapters").glob("chapter_*.md")))
    corpus += (REPO / "assets/text/endgame_text.md").read_text(encoding="utf-8")
    for r in by_kind.get("place", []):
        if r["id"] not in corpus:
            errors.append(f"place {r['id']} not found in chapter/endgame text")
    for kind, v in kbc["kinds"].items():
        drows = {int(r["id"], 16): r for r in by_kind.get(kind, [])}
        for d in v["diffs"]:
            if d["kb"] is None:
                continue
            row = drows.get(d["id"])
            if row is None or d["kb"] not in row["existing"]:
                errors.append(f"KB diff {kind} 0x{d['id']:02X} {d['kb']} "
                              "not recorded in draft existing column")
    if errors:
        print("\n".join(errors))
        sys.exit(f"{len(errors)} check failures; nothing written")

    out = ["# 專有名詞識別字對照表草案", "",
           "中文名取自遊戲檔 FDTXT.DAT entry 0 名稱表（地名取自對白），"
           "「草案」欄只列識別字本體，類別前綴（如 `ITEM_`）與寫法慣例另議。", ""]
    for kind, title in TITLES:
        rows = by_kind.get(kind, [])
        out += [f"## {title}", "", f"共 {len(rows)} 筆。", ""]
        if kind == "place":
            out += ["| 中文名 | 草案 | 現有英文 | 備註 |", "|---|---|---|---|"]
            for r in rows:
                out.append(f"| {r['id']} | `{r['draft']}` | {r['existing']} | {r['note']} |")
        else:
            names = {g["id"]: g["name"] for g in game[KIND_OF_TABLE[kind]]}
            out += ["| id | 中文名 | 草案 | 現有英文 | 備註 |", "|---|---|---|---|---|"]
            for r in sorted(rows, key=lambda r: int(r["id"], 16)):
                i = int(r["id"], 16)
                zh = names[i] or "（空白）"
                out.append(f"| 0x{i:02X} | {zh} | `{r['draft']}` | {r['existing']} | {r['note']} |")
        out.append("")
    dst = WS / "proper_noun_draft.md"
    dst.write_text("\n".join(out), encoding="utf-8")
    print(f"all checks passed; {len(draft)} rows -> {dst}")


if __name__ == "__main__":
    main()
