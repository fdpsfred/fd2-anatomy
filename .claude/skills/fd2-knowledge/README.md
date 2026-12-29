# fd2-knowledge (maintainer notes)

Knowledge-base skill for the FD2 reverse-engineering project. The user-
facing entry point is `SKILL.md`; this file is for whoever maintains the
skill itself.

**攻略本資料，未經驗證，只當參考，不當證據。** The data is a transcription of a strategy guide; the known errors and the verified sources are listed in [`SKILL.md`](SKILL.md).

## Layout

```
fd2-knowledge/
├── SKILL.md              # Trigger + cheat sheet for Claude
├── README.md             # This file
├── query.py              # Query CLI (standard library only)
├── build_index.py        # Generated data/ and index/ from the guide's HTML
├── data/                 # Markdown (human + Claude readable)
│   ├── offsets.md        # Table file offsets in two releases of FD2.EXE
│   ├── items.md          # 198 items with raw stats
│   ├── spells.md         # 35 spells, 4 categories
│   ├── characters_base.md, characters_growth.md, characters_ranks.md
│   ├── spell_learning.md, spell_by_character.md
│   ├── jobs.md, portraits.md, enemies.md
│   ├── memory_layout.md  # 80-byte runtime character record
│   ├── formulas.md, terrain.md, intro.md
│   ├── code_hacks.md, file_formats.md
│   └── chapters/
│       ├── _index.md
│       └── chapter_01.md … chapter_30.md
└── index/                # JSON indexes consumed by query.py
    ├── offsets.json, items.json, spells.json, characters.json
    ├── jobs.json, portraits.json, enemies.json
    ├── chapters.json, formulas.json
```

## The data cannot be rebuilt

`build_index.py` reads the guide's HTML files, which are not in this repo, so it stops with `FileNotFoundError` (with `--verify` too). Keep `data/` and `index/` as they are: this repo has no other copy of the transcription. Corrections go into the「Known errors」list of `SKILL.md`, and verified facts into the knowledge base (`assets/`, `chapters/`, `program_info/`).

## Design

- **Standard library only.** Neither script needs a package.
- **Raw tables preserved.** `data/*.md` keeps the guide's `<pre>` content in code blocks; its columns line up only in a monospace font.
- **JSON for lookup, Markdown for reading.** `query.py` answers point queries from `index/*.json` (for example the entry `0B` in `items.json` has `AP` 400) and shows sections of `data/*.md` for the rest.
- **One file per chapter.** `python query.py chapter 17` returns only that chapter.

## Testing

Run these in this folder after changing `query.py`; each must print a result:

```
python query.py offset 540AC
python query.py item 炎龍劍
python query.py spell 02
python query.py char 索爾
python query.py chapter 1
python query.py struct runtime_char
python query.py grep 炎龍術
```

`query.py` writes UTF-8 to stdout. If a terminal shows garbled Chinese, run `chcp 65001` first.
