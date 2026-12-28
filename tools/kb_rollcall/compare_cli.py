"""The command line shared by table_compare/ and text_compare/: run the rules of one kind of a record."""
from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from facts import REPO, Facts  # noqa: E402
from kb_doc import Doc, KbError, Outcome, Rule, read_record  # noqa: E402

RECORDS = REPO / "rebuild_info" / "records" / "kb"
KINDS = ("table", "text")


def run_rule(doc: Doc, rule: Rule, facts: Facts) -> Outcome:
    """A rule that cannot be applied is a difference too."""
    kind = rule.spec.get("kind")
    if kind not in KINDS:
        return Outcome([f"kind 要是 {' 或 '.join(KINDS)}"])
    folder = str(HERE / f"{kind}_compare")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    try:
        return importlib.import_module(f"{kind}_compare").compare(doc, rule, facts)
    except KbError as e:
        return Outcome([str(e)])
    except Exception as e:  # noqa: BLE001  (a mistake in one rule must not stop the other documents)
        return Outcome([f"規則套用不了：{type(e).__name__}: {e}"])


def doc_name(arg: str) -> str:
    """A document given relative to the repo root or as an absolute path, as the path in the repo."""
    p = Path(arg)
    return p.resolve().relative_to(REPO).as_posix() if p.is_absolute() else p.as_posix().removeprefix("./")


def main(kind: str, usage: str) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=usage, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("doc", help="文件路徑，從 repo 根目錄算起")
    ap.add_argument("--name", help="只跑這一個比對")
    ap.add_argument("--docs", type=Path, default=REPO, help="從這個資料夾讀文件（測試用的複本）")
    ap.add_argument("--records", type=Path, default=RECORDS, help="核對紀錄的資料夾")
    a = ap.parse_args()
    name = doc_name(a.doc)
    record = a.records / name
    if not record.is_file():
        print(f"沒有核對紀錄 {record}")
        return 1
    rec, doc, facts = read_record(record), Doc.read(a.docs / name), Facts()
    rules = [r for r in rec.rules.values() if r.spec.get("kind") == kind and a.name in (None, r.name)]
    for e in rec.errors:                   # a rule that cannot be read is not in rec.rules
        print(f"紀錄格式 {e}")
    if not rules:
        print(f"{record} 沒有符合的「比對」（kind = \"{kind}\"）")
        return 1
    failed = bool(rec.errors)
    for r in rules:
        o = run_rule(doc, r, facts)
        failed |= bool(o.diffs)
        print(f"{r.name}: {'零差異' if not o.diffs else f'{len(o.diffs)} 筆不同'}；{o.summary}")
        if o.by_hand:
            print(f"  由判斷者核對：{'、'.join(o.by_hand)}")
        for d in o.diffs:
            print("  " + d)
    return 1 if failed else 0
