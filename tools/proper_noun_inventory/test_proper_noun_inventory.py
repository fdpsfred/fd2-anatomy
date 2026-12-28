"""Tests of the proper-noun inventory: the name tables read from the real FDTXT.DAT, the name
lists of the knowledge base and the authored identifiers.

    python tools/proper_noun_inventory/test_proper_noun_inventory.py [-k NAME]
"""
from __future__ import annotations

import contextlib
import io
import json
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare_kb  # noqa: E402
import extract_names  # noqa: E402
import render_table  # noqa: E402

REPO = HERE.parents[1]
OUT = REPO / "workspace" / "proper_noun_inventory" / "test"


def tables() -> dict:
    out = OUT / "names.json"
    with contextlib.redirect_stdout(io.StringIO()):
        extract_names.main(["--out", str(out)])
    return json.loads(out.read_text(encoding="utf-8"))["tables"]


class Names(unittest.TestCase):
    def test_there_is_a_name_for_every_job_of_the_source(self):
        # enum job_id in common.h ends with JOB_UNKNOWN_1C; its name page reads ？？？
        names = {r["id"]: r["name"] for r in tables()["job"]}
        self.assertEqual((max(names), names[0x1B].strip(), names[0x1C]), (0x1C, "", "？？？"))


class KnowledgeBase(unittest.TestCase):
    def test_the_name_lists_of_the_knowledge_base_are_those_of_the_game(self):
        # the lists are complete, except for the names of ids that only have a blank page
        game = tables()
        kb, stride_errors = compare_kb.kb_tables(0x61AF9)
        self.assertEqual(stride_errors, [])
        for kind in ("character", "unit", "race", "job", "item", "spell"):
            with self.subTest(kind=kind):
                self.assertEqual({i: n for i, n in kb[kind].items() if n},
                                 {r["id"]: r["name"].strip() for r in game[kind] if r["name"].strip()})


class Places(unittest.TestCase):
    def test_a_place_that_no_text_of_the_game_has_is_reported(self):
        # 哈斯米爾 and 蘭迪平原 are in the dialogue (蘭迪平原 of chapter 15 and 拉卡湖 are cut by line
        # ends elsewhere); 哈斯米爾鎮 is only in the prose of the knowledge base
        self.assertEqual(render_table.missing_places(["哈斯米爾", "蘭迪平原", "拉卡湖", "哈斯米爾鎮"]), ["哈斯米爾鎮"])


class Identifiers(unittest.TestCase):
    def test_jobs_and_units_are_those_of_the_source(self):
        header = (REPO / "src/include/common.h").read_text(encoding="utf-8")
        rows = [r.split("\t") for r in (HERE / "data" / "proper_nouns.tsv").read_text(encoding="utf-8").splitlines()]
        for kind, prefix, enum in (("job", "JOB_", "job_id"), ("unit", "UNIT_", "char_id")):
            body = re.search(rf"enum {enum} \{{(.*?)\n\}};", header, re.S).group(1)
            source = {(int(v, 16), n) for n, v in re.findall(rf"^\s*{prefix}(\w+)\s*=\s*(0x[0-9A-F]+)", body, re.M)}
            with self.subTest(kind=kind):
                self.assertEqual({(int(r[1], 16), r[2]) for r in rows if r[0] == kind}, source)


if __name__ == "__main__":
    unittest.main()
