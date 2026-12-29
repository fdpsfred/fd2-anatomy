---
name: fd2-knowledge
description: Knowledge base for the DOS game "Flame Dragon Knights 2" (FD2 / 炎龍騎士團2) reverse engineering project. Invoke this skill whenever analyzing decompiled C++ from Ghidra (FD2.LE / FD2.EXE) and you encounter - (1) FD2.EXE file offsets like 0x540AD, 0x792C1, 0x7ADB5 that the strategy guide quotes for game data tables (they are not Ghidra addresses); (2) fixed-size struct loops where the stride hints at an FD2 entry (23 bytes = item, 7 = spell, 24 = character base, 11 = growth, 10 = enemy, 12 = spell learning, 80/0x50 = runtime character); (3) numeric constants that could be item IDs (00h-D6h), spell IDs (00h-23h), job IDs (00h-1Ch), portrait IDs (00h-87h, the guide names 00h-41h), or chapter numbers (1-30); (4) damage / hit-rate / experience calculations; (5) FDFIELD.DAT / FDSHAP.DAT file-format parsing; (6) any question about character stats, equipment effects, shop inventory, enemy formations, walkthrough events, or class progression. Primary interface is `python query.py <subcommand>`; fall back to reading `data/*.md` only when a query command doesn't fit.
---

# FD2 Knowledge Base

> **攻略本資料，未經驗證，只當參考，不當證據。**
> `data/` 與 `index/` 是攻略的轉錄，有已知的錯誤（見下面「Known errors」）。以組語核對過的正本是
> [`assets/`](../../../assets/_index.md)（資料表、道具、法術、角色、職業）、
> [`chapters/`](../../../chapters/_index.md)（各章劇情與事件）與
> [`program_info/`](../../../program_info/_index.md)（公式與程式行為）。結論一律引用正本，或自己依 asm 核對。

Use it for quick lookups: what an ID probably is, what the guide says about a chapter, which table a byte pattern belongs to.

## When to invoke

Run `python .claude/skills/fd2-knowledge/query.py <subcommand>` whenever
decompiled code shows:

- **A file offset quoted from a guide or a hex editor** → `offset <hex>`. A Ghidra address has to be converted first (see「Addresses」).
- **A loop with stride 23 / 7 / 24 / 11 / 10 / 12 / 80 (0x50)** → struct size
  hint; try `struct <name>`.
- **A hex byte compared against small numbers** (e.g. `if (x == 0x0B)`) →
  likely an item / spell / job / portrait ID.
- **Math that looks like a damage / hit / EXP formula** → `formula`.

## Known errors

Checked against the program; the guide text in `data/` is left as it was.

- **Range byte** (`data/offsets.md`, item K4 and spell DS: "10h = straight line, low 4 bits = distance"): the whole byte is a range code. Below 0x10 it is a number of steps; from 0x10 on it is a cross whose arms are the code minus 0x10 long. See [`spell_effect.md`](../../../assets/tables/spell_effect.md).
- **"Area at most 3"**: spells 0Ah, 0Bh and 0Ch have 5, 7 and 9, and one item has 4.
- **"Target is only 00 or 01"**: 傳送術 (17h) has 3, and items also use other values. See [`item_effect.md`](../../../assets/tables/item_effect.md).
- **Item table start**: 0x540AC is the last byte (`0B`) of the preceding table. The items start one byte later, at 0x540AD.
- **Item type "02 = 刀"**: no item has type 2; swords and knives are both 1.
- **"EV = 速度增值"**: it is an evade bonus.
- **Crit table in the 1995 release**: the guide's 0x773AF is wrong; the signature is at 0x774BC.
- **Jobs**: there are 29, 00h-1Ch; the guide stops at 1Ah. See [`jobs.md`](../../../assets/jobs.md).
- **`runtime_char` offsets** are 8 too high: the guide counts from 8 bytes before the record. Guide 0x3F (力量) is `base_ap` at +0x37. The status bytes hold remaining turns, not 00/02. The real layout is `runtime_char` in `src/include/common.h`.
- **Shop table**: the record is 31 bytes, 3 bytes of town data followed by the 28 shop bytes. See [`chapter_town_metadata.md`](../../../assets/tables/chapter_town_metadata.md).
- **Attack EXP** (`data/formulas.md`) multiplies by the defender's level twice; the program does it once. See [`battle.md`](../../../program_info/battle.md).

The list covers what has been checked so far. Anything not listed is unverified, not confirmed.

## Subcommands (cheat sheet)

```
python query.py offset <hex>             # Reverse-lookup a guide file offset
python query.py item   <id|name>         # 0Bh / 0x0B / 11 / 炎龍劍
python query.py item   --list
python query.py spell  <id|name>         # e.g. 02 / 炎龍術
python query.py spell  --list
python query.py char   <name>            # 索爾, 悠妮, ...
python query.py char   --job <name>      # list all chars of a job
python query.py char   --list
python query.py chapter <N>              # 1..30 full chapter
python query.py chapter <N> --enemies    # just enemy formation
python query.py chapter <N> --treasures  # just treasures
python query.py chapter <N> --events     # just events
python query.py job    <id|name>         # 09 / 劍聖
python query.py job    --list
python query.py portrait <id|name>       # 20h = 索爾(劍聖) etc.
python query.py enemy  <name>            # per-level stats row
python query.py struct <name>            # item_entry / runtime_char ...
python query.py struct --list
python query.py formula [name]           # damage/hit/exp formulas
python query.py hack   <N|keyword>       # EXE byte-pattern hack
python query.py grep   <keyword>         # full-text fallback
```

All output is markdown — read it verbatim.

## ID normalization

All `<id>` arguments accept any of these forms:
- `0Bh` (FD2 guide style)
- `0x0B` (C-style)
- `11` (decimal)
- `B` / `0B` (bare hex, 2 digits)

If a bare 2-digit number is ambiguous (e.g. `20` could be decimal 20 or 0x20),
the decimal reading wins and the hex one is used only when decimal finds
nothing. Use the `0Xh` or `0xXX` form to be explicit.

## Worked examples

### Example 1 — offset reverse-lookup
Ghidra shows a loop over 23-byte records at 0x602AD. Subtract 0xC200 to get the file offset 0x540AD.
→ `python query.py offset 540AD`
→ Reports "nearest: item_effect_table + 1 byte"; the real table start is that extra byte (see「Known errors」).

### Example 2 — offset inside a record
→ `python query.py offset 540B0`
→ Reports item_effect_table + 4 bytes, so the field offset is 3: the **HIT** field of item 00h.

### Example 3 — ID decoding
Code: `if (item_type == 0x06) { ... }`
→ `python query.py grep "06=杖"` or check `data/offsets.md` — type 06 is 杖 (staff).

### Example 4 — damage math
Code computes `(ap - dp) * 9 / 10` plus a random part.
→ `python query.py formula 物理攻擊傷害`
→ Returns the guide's formula section: 實際傷害 = 最大傷害*0.9 ～ 最大傷害-1.

### Example 5 — runtime struct
Code dereferences `char_ptr + 0x37`. Add 8 to get the guide's offset, 0x3F.
→ `python query.py struct runtime_char`
→ The layout shows `0x3F MT: 力量 (影響 AP)`.

### Example 6 — chapter cross-reference
Code handles chapter 17 treasure chest "心眼之書".
→ `python query.py chapter 17 --treasures`
→ Returns treasure list including 心眼之書; also see `hack` that changes it to 領悟之書.

## Addresses

The guide's addresses are **file offsets in two releases of `FD2.EXE`**, not Ghidra addresses:

- The column called `FD2.LE` (`le_addr_sample`) is the offset in this project's `FD2.EXE`, not in `FD2.LE`.
- The column called `FD2.EXE` (`exe_addr_sample`) is the offset in the 1995 first release, whose file is larger.

[`assets/tables/_index.md`](../../../assets/tables/_index.md)「位址換算成檔案 offset」converts between them and Ghidra. The tables have the same content in both releases, so IDs and record sizes carry over.

Each table in `offsets.json` has a `search_bytes` signature that occurs exactly once in each of the two files; use it to locate a table in either file. For the item table and the magic-resist table the signature starts one byte before the table.

## Data conventions

- Item, spell, job and portrait headings show the ID both as `0Xh` and in decimal.
- Names are the guide's and sometimes differ from the game's (達可賽 is 達克塞 in the game). Use the names in [`assets/proper_nouns.md`](../../../assets/proper_nouns.md) in documents and code.
- The guide's `<pre>` tables are kept as code blocks in `data/*.md`. When a number matters, look it up in `assets/`.

The source HTML is not in this repo, so the index cannot be rebuilt. See [`README.md`](README.md).
