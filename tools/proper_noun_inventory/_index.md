# tools/proper_noun_inventory/

遊戲專有名詞識別字對照表的產生工具：從遊戲檔解出所有名稱表，與知識庫比對，再與人工撰寫的識別字表合併成對照表。輸出一律寫到 `workspace/proper_noun_inventory/`；產出的 `proper_nouns.md` 原樣複製為 `assets/proper_nouns.md`。

## 檔案

| 檔案 | 用途 |
|---|---|
| `extract_names.py` | 讀 `fd2_game_files/FDTXT.DAT` entry 0，依遊戲程式的頁碼公式解出角色、單位、種族、職業、道具、法術、章號標題、章節副標名稱表（字模用 `assets/text/glyph_table.md` 對照），輸出 `names.json`；名稱表之間的非空白頁另列 `gap_pages`，不會漏看 |
| `compare_kb.py` | 解析 `assets/{characters,enemies,items,spells,jobs,races}.md` 的編號↔名稱表，逐筆與 `names.json` 比對，輸出 `kb_compare.json`。必填 `--enemy-base`：Ghidra 符號 `data_fd2_battle_enemy_data_table` 的位址（hex），不從知識庫取 |
| `render_table.py` | 合併 `names.json` 與 `data/proper_nouns.tsv` 產生 `proper_nouns.md`；機械點名：每個遊戲編號恰有一筆識別字、表中沒有多餘編號、識別字合法且同類不重複、地名確實出現在 FDTXT.DAT 的文字、`kb_compare.json` 的每筆差異都記錄在「既有寫法」欄。任一項失敗就不輸出 |
| `test_proper_noun_inventory.py` | 名稱表、識別字與知識庫名稱清單的測試 |
| `data/proper_nouns.tsv` | 識別字的正本，人工撰寫（kind、id、ident、existing＝src／知識庫既有寫法、note）；existing 欄的格式見 `assets/proper_nouns.md` 開頭說明，`tools/proper_noun_occurrences/` 依此解析，格式不符就拋例外；`place` 類的 id 欄是中文名本身 |

## 執行順序

```bash
python tools/proper_noun_inventory/extract_names.py
python tools/proper_noun_inventory/compare_kb.py --enemy-base <data_fd2_battle_enemy_data_table 位址>
python tools/proper_noun_inventory/render_table.py
```
