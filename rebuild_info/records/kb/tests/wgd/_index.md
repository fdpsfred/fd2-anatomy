# tests/wgd/_index.md

判斷者：agent
commit：392888303

## L3-3 1:b58852880372

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾放案例表、排程與區塊涵蓋名單；存檔在 `tests/saves/` | repo tests/wgd/cases.tsv；run 用 cases.read_cases 讀出 143 個案例，存檔欄全部指向 `tests/saves/` | 保留 | |

## L5-9 5:018199f3611f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 取值依據、排程、跑案例各讀哪一份 | repo tools/wgd/schedules.md；repo tools/wgd/cases.md | 修改 | 原來只在開頭以一句話指到 schedules.md；驗收結果與取值依據搬走後，改成依要做的事列出去處。取值依據在新文件 case_values.md |

## L13-20 7:e7fb7a93f7b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `cases.tsv` 三欄是案例名、存檔、排程 | repo tests/wgd/cases.tsv；repo tools/wgd/cases.py | 保留 | |
| `end_turn.tsv`、`town.tsv` 各欄的內容，都附理由 | repo tests/wgd/end_turn.tsv；repo tests/wgd/town.tsv | 保留 | |

## L22-30 8:2eb01dc13685

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各組案例的名稱、章、存檔與排程 | run 用 python 依章號產生全部 143 列並與 `cases.tsv` 比對，完全相同（30 × 3 個戰場、29 個城鎮到戰場、1 個新遊戲、23 個城鎮選單巨集） | 修改 | 原來把整張案例表的組成寫在同一格；改成每種排程一列。「劇情章」是舊稱，改成「有城鎮的章」 |
| 排程都由產生器寫出 | run 用各產生器的 generate 重新產生 30 份 end_turn、2 份 battle_macro、29 份 town、1 份 ch01_new_game（117 個 Enter）、23 份 town_menu，與檔案逐字相同，再執行 `python tools/wgd/macro.py --seed 1 --keys 2000 -o 檔案` 與 `--seed 2` 的輸出逐 byte 相同 | 修改 | 原來另列每份的鍵數；鍵數可由 `townmenu.py list` 與涵蓋名單的開頭看到，不在索引重複。補上不要手改 |
| 有城鎮的 23 章是 CH02～CH22、CH26、CH27 | ghidra 0x526B9 data_fd2_chapter_no_town_flag_table；run `python tools/wgd/townmenu.py list` 列出這 23 章 | 保留 | |
| CH07 的城鎮選單巨集用衍生的陣亡存檔 | repo tests/wgd/cases.tsv；repo tools/wgd/deadsave.py | 保留 | |
| 新遊戲路徑不讀帶著的存檔 | src src/life/main.c:218-250 fd2_main_menu_dispatcher | 保留 | |

## L32-32 1:258decda22ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個案例有一份名單，開頭的註解行記著鍵數與長度，`select` 依它挑案例，由合併佇列與里程碑以 `merge-lists` 寫入 | repo tests/wgd/blocks/ch01_macro_1.txt；repo tools/wgd/cases.py；repo tools/rewrite_run/merge_queue.py；run 名單的檔名集合與案例表的 143 個案例相同 | 修改 | 原來把寫入條件、檔案格式與過期處理都寫在表格的一格裡，與 cases.md 重複；改成連結 |
| `cases.py list` 列出每個案例的長度與函式數 | run `python tools/wgd/cases.py list`，每列有 ticks 與 functions | 修改 | 新增；原來的驗收表就是這些數字，改指到會即時算出的指令 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各組案例的驗收結果表（鍵數、長度、檢查點數、函式數）與「逐 byte 一致」 | repo tests/wgd/blocks/ch01_macro_1.txt；commit ad964e037 | 刪除 | 索引不寫測試結果；長度與函式數由 `cases.py list` 即時列出，一致與否由每次執行印出。最近一次完整執行仍是 143 個案例一致、3533 個檢查點判定 3530 個 |
| 原版 `fixed 20000` 與 `fixed 50000` 的比對；k=1757 只有原版在 `fixed 20000` 下穩定 | run 用 python 讀 ch01_macro_1 最近一次完整案例集的檢查點，原版 `fixed 20000` 在 k=1757 是 unsettled | 刪除 | 與現況不符：原版與重建版在這一點都不穩定。換 cycles 的比對是當時的驗收 |
| 各組涵蓋名單的聯集與函式數、「未被其他案例走到」的函式舉例 | repo tests/wgd/blocks/ch01_end_turn.txt | 刪除 | 名單每次更新都會變，用 `cases.py select 函式` 就能查一個函式由哪個案例進入 |
| 143 份名單合計 484 個函式、8,739 個區塊，每份 11～26 KB | repo tools/wgd/cases.py | 刪除 | 會隨現況漂移的統計 |
| 56 個案例的函式層級名單與 `-ep` 涵蓋率版相同 | repo tools/wgd/blockcov.py | 刪除 | `-ep` 涵蓋率版已不存在，是換工具時的驗收 |
| 城鎮選單巨集的檢查點上，事件已觸發旗標區塊 920 個檢查點都不同；各檢查點不比對的欄位 | repo rebuild_info/records/exceptions/town-consumed-flags.md；repo rebuild_info/records/exceptions/boot-title-heap-residue.md；repo rebuild_info/records/exceptions/new-game-roster-position-bytes.md | 刪除 | 正本是例外紀錄，case_values.md 指到那個資料夾 |
| 回合數、右移次數、Enter 數、陣亡隊員的取值依據 | repo tests/wgd/town.tsv | 刪除 | 不是檔案清單的內容，核對後搬到 case_values.md |
