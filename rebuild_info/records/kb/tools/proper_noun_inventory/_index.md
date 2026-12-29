# tools/proper_noun_inventory/_index.md

判斷者：agent
commit：c5b4e09a3

## L3-3 1:21352ce5e9d1

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從遊戲檔解出名稱表、與知識庫比對、與人工撰寫的識別字表合併，產生 `assets/proper_nouns.md` | repo tools/proper_noun_inventory/extract_names.py:102-138；repo tools/proper_noun_inventory/compare_kb.py:72-92；repo tools/proper_noun_inventory/render_table.py；repo assets/proper_nouns.md:8 | 修改 | 原寫「所有名稱表」；城鎮選單的招牌（0x1EF～0x1F4）也是以索引定位的名稱，工具沒有當成名稱表，只列在 `gap_pages` |
| 要改識別字或備註，改 `data/proper_nouns.tsv` 後重新產生 | repo tools/proper_noun_inventory/render_table.py | 修改 | 直接改對照表的內容會在下次產生時消失 |

## L7-13 7:ea419254da64

commit：7eeffd694

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `extract_names.py` 解出八張名稱表 | repo tools/proper_noun_inventory/extract_names.py:46-56,103-123；ghidra 0x181CE-0x181DA, 0x181FB-0x1820B, 0x1822C-0x1823C fd2_render_full_char_stat_panel；ghidra 0x18577-0x18587 fd2_render_inventory_item_grid；ghidra 0x1CF39-0x1CF4A fd2_draw_spell_selection_list；ghidra 0x30515-0x3054A fd2_render_save_slot_grid；run `python tools/proper_noun_inventory/extract_names.py`，exit 0，八張表共 450 頁，decode problems 0 | 修改 | 原寫「依遊戲程式的頁碼公式解出」；公式與程式的 asm 相符，但屬於內部步驟，寫在程式開頭的說明 |
| `gap_pages` 是夾在名稱表之間、有文字的其他頁 | repo tools/proper_noun_inventory/extract_names.py:124-132；run `python tools/proper_noun_inventory/extract_names.py`，68 頁，都是系統訊息與招牌 | 修改 | 原寫「不會漏看」；只涵蓋第一張到最後一張名稱表之間（0x1–0x243），之後的頁不列出，所以改成說明範圍 |
| `--out` 可改輸出的檔案 | repo tools/proper_noun_inventory/extract_names.py:103-106；run `python tools/proper_noun_inventory/extract_names.py --out <檔案>`，寫到指定的檔案，內容與預設輸出相同 | 修改 | 新增：原來沒有寫這個參數 |
| `compare_kb.py` 比對六份 `assets/` 文件，輸出 `kb_compare.json` | repo tools/proper_noun_inventory/compare_kb.py:47-54,57-69,72-92；run `python tools/proper_noun_inventory/compare_kb.py --enemy-base 0x61AF9`，exit 0 | 保留 | |
| 有差異仍以 0 結束；沒有列出的空白名稱也算差異 | repo tools/proper_noun_inventory/compare_kb.py:80-92；run `python tools/proper_noun_inventory/compare_kb.py --enemy-base 0x61AF9`，道具 15、法術 1、職業 1 筆差異，都是空白名稱，exit 0 | 修改 | 新增：不說明的話，看到差異筆數會以為知識庫寫錯 |
| `render_table.py` 先檢查，有一項不通過就列出原因、以 1 結束、不寫檔 | repo tools/proper_noun_inventory/render_table.py:63-95；run 以改壞的識別字表（地名改錯字、識別字重複、職業編號改成 1D）呼叫 `render_table.main()`，列出五項錯誤並結束，沒有寫檔 | 修改 | 原來逐項列出檢查內容，並寫「`kb_compare.json` 的每筆差異都記錄在既有寫法欄」；不正確，知識庫沒有列出的編號不檢查。檢查項目移到程式開頭的說明並改正 |
| 測試需要真實遊戲檔與 `ghidra_snapshot/`；對照表與重新產生的結果不同時會失敗 | repo tools/proper_noun_inventory/test_proper_noun_inventory.py；repo ghidra_snapshot/data.txt；run `python tools/proper_noun_inventory/test_proper_noun_inventory.py`，6 項通過，只改 `proper_nouns.tsv` 而不更新對照表時，對照表那一項失敗 | 修改 | 原寫測試的對象；改寫執行的條件，並說明改了識別字表卻沒有更新對照表時會被測試發現。敵方資料表的位址改由快照查出，所以需要快照 |
| `data/proper_nouns.tsv` 是識別字的正本，人工撰寫 | repo tools/proper_noun_inventory/render_table.py:6,33；repo tools/proper_noun_inventory/data/proper_nouns.tsv | 保留 | |

## L17-22 6:c2278fb601ce

commit：d9f8bcb78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `kind` 的八個值 | repo tools/proper_noun_inventory/render_table.py:34-44；repo tools/proper_noun_inventory/data/proper_nouns.tsv | 修改 | 新增：原來只列欄名 |
| `id` 是不加 `0x` 的十六進位編號，`place` 寫中文名 | repo tools/proper_noun_inventory/render_table.py；repo tools/proper_noun_inventory/data/proper_nouns.tsv；run 檢查每一列的 id，非 `place` 的都是兩位十六進位數字 | 修改 | 補上編號的寫法 |
| `ident` 不加類別前綴，同一個 `kind` 之內不可重複 | repo tools/proper_noun_inventory/render_table.py:69-72,98；repo tools/proper_noun_inventory/test_proper_noun_inventory.py:90-97 | 修改 | 新增，寫這一欄時需要 |
| `note` 是備註 | repo tools/proper_noun_inventory/render_table.py | 保留 | |

## L26-30 5:44c7e028214c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個指令與順序 | run 依序執行 `extract_names.py`、`compare_kb.py --enemy-base 0x61AF9`、`render_table.py`，都是 exit 0，最後印出 all checks passed; 453 rows | 保留 | |

## L32-34 3:b18e09d24110

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 後面的讀前面的輸出，輸出都在 `workspace/proper_noun_inventory/` | repo tools/proper_noun_inventory/extract_names.py:37,105；repo tools/proper_noun_inventory/compare_kb.py:23,77,91；repo tools/proper_noun_inventory/render_table.py:32,57-58,125 | 保留 | |
| `--enemy-base` 必填、十六進位、從 Ghidra 的符號查 | repo tools/proper_noun_inventory/compare_kb.py:74-75；ghidra 0x61AF9 data_fd2_battle_enemy_data_table；run 不給 `--enemy-base` 執行 `compare_kb.py`，exit 2 | 保留 | |
| 用來檢查 `assets/enemies.md` 每一列的位址，不符的筆數印在 `enemy stride errors` | repo tools/proper_noun_inventory/compare_kb.py:24-25,67-68,90；ghidra /fd2/table/enemy_data；ghidra 0x10D99-0x10DAC fd2_init_runtime_char_for_battle；run 位址給 0x61AFA 時印出 68，給 0x61AF9 時印出 0 | 修改 | 補上這個參數的用途 |
| `proper_nouns.md` 原樣複製為 `assets/proper_nouns.md` | repo tools/proper_noun_inventory/render_table.py；run 三支依序執行並複製之後，兩個檔案的每個 byte 都相同（換行都是 LF） | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `existing` 欄是待修正的寫法 | run 以歷次「既有寫法」欄出現過的 82 種寫法重掃 src/、Ghidra 與知識庫，3715 處逐處看過，錯誤寫法 2 處已改正，其餘是正確用法 | 刪除 | 沒有要改的寫法，這一欄連同對照表的「既有寫法」欄一起刪除 |
| `tools/proper_noun_occurrences/` 從產生後的對照表讀這一欄，格式不符會拋例外 | repo tools/proper_noun_occurrences/proper_noun_occurrences.py:31,90-106,136-176 | 刪除 | 既有寫法欄已刪除。原文讀起來像是直接解析 `proper_nouns.tsv`；它讀的是 `assets/proper_nouns.md` |
