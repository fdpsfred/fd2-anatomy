# tools/proper_noun_inventory/

遊戲專有名詞識別字對照表 [`assets/proper_nouns.md`](../../assets/proper_nouns.md) 的產生工具：從遊戲檔解出專有名詞的名稱表，與知識庫比對，再與人工撰寫的識別字表合併。要改識別字、既有寫法或備註，改 `data/proper_nouns.tsv` 後重新產生，不直接改對照表。

## 檔案

| 檔案 | 用途 |
|---|---|
| `extract_names.py` | 從 `FDTXT.DAT` entry 0 解出角色、單位、種族、職業、道具、法術、章號標題、章節副標的名稱表（字模對照 `assets/text/glyph_table.md`），輸出 `names.json`；夾在這些名稱表之間、有文字的其他頁列在其中的 `gap_pages`。`--out` 可改輸出的檔案 |
| `compare_kb.py` | 把 `assets/{characters,enemies,items,spells,jobs,races}.md` 的編號與名稱逐筆和 `names.json` 比對，輸出 `kb_compare.json`。有差異時照樣以 0 結束，要看印出的 `diff` 筆數；知識庫沒有列出的空白名稱也算在內 |
| `render_table.py` | 合併 `names.json` 與 `data/proper_nouns.tsv`，產生 `proper_nouns.md`。會先檢查編號、識別字、地名與 `kb_compare.json`，有一項不通過就列出原因、以 1 結束，不寫檔；檢查項目見程式開頭的說明 |
| `test_proper_noun_inventory.py` | 本工具的測試，需要真實遊戲檔與 `ghidra_snapshot/`；`assets/proper_nouns.md` 與重新產生的結果不同時會失敗 |
| `data/proper_nouns.tsv` | 識別字的正本，人工撰寫 |

## `data/proper_nouns.tsv` 的欄位

| 欄 | 內容 |
|---|---|
| `kind` | `character`、`unit`、`race`、`job`、`item`、`spell`、`chapter`、`place` |
| `id` | 十六進位編號，不加 `0x`；`place`（地名與組織）沒有編號，寫中文名 |
| `ident` | 識別字，不加類別前綴；同一個 `kind` 之內不可重複 |
| `existing` | src/ 或知識庫裡待修正的寫法，沒有就留空。格式見 `assets/proper_nouns.md` 開頭的說明；[`tools/proper_noun_occurrences/`](../proper_noun_occurrences/_index.md) 從產生後的對照表讀這一欄，格式不符會拋例外 |
| `note` | 備註 |

## 執行順序

```bash
python tools/proper_noun_inventory/extract_names.py
python tools/proper_noun_inventory/compare_kb.py --enemy-base <data_fd2_battle_enemy_data_table 位址>
python tools/proper_noun_inventory/render_table.py
```

- 三支依序執行，後面的讀前面的輸出。輸出都在 `workspace/proper_noun_inventory/`。
- `--enemy-base` 必填，是十六進位位址，從 Ghidra 的符號 `data_fd2_battle_enemy_data_table` 查，不從知識庫抄：程式用它檢查 `assets/enemies.md` 每一列的位址，不符的筆數印在 `enemy stride errors`。
- 最後把 `workspace/proper_noun_inventory/proper_nouns.md` 原樣複製為 `assets/proper_nouns.md`。
