# tests/_index.md

判斷者：agent
commit：7eeffd694

## L3-3 1:f2e09d5c2786

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾放測試的輸入、規格、凍結的結果與單元測試的程式；工具在 tools/ | run 列出 tests/ 的檔案與資料夾 | 修改 | 原寫「兩層測試，各自獨立建置與執行」，漏了差分測試的規格 |
| 什麼時候跑、能證明什麼 | repo rebuild_info/verification.md | 改成連結 | 原寫 playthrough「是行為等同原版的主要驗證手段」，不對：golden 只證明與重建版上次凍結的結果相同，行為一致由以原版為正解的差分證明 |

## L7-15 9:80c694600892

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| wgd/ 的內容與使用的工具 | repo tools/wgd/cases.py:75-76；repo tests/wgd/_index.md | 修改 | 原寫在「測試存檔」一節的長句中，改成表格的一列 |
| saves/ 有第 2～30 章開打前的隊伍與 30 章的戰場起點 | run 列出 tests/saves/town 與 tests/saves/battle；repo tools/fd2_play/gen_battle_saves.py | 修改 | 原寫 30 章戰場存檔都由城鎮存檔產生；第 1 章是從新遊戲產生的，產生方式留在 tests/saves/_index.md |
| 使用 saves/ 的工具 | repo tools/wgd/wgd.py；repo tools/emu/battlesnap.py；repo tools/fd2_play/gen_battle_saves.py；repo tools/fd2_diff/run_original.py；run 在 `tests/play/scenarios/` 搜尋 `"sav"`，沒有任何場景指定起始存檔 | 修改 | 原只寫是整局差分的起點，快照與執行原版的工具也使用；playthrough 現有的場景不用這些存檔 |
| emu/ 是工具的驗收規格，關卡的規格在別處 | repo tools/emu/test_emu.py:187；repo tools/emu/emu.py:838 | 修改 | 原只寫驗收規格，補上關卡用的規格在哪裡 |
| timing/、func_io/ 的內容 | repo tools/timing/test_timing.py:51；repo tools/func_io/func_io.py:13-20；repo tests/timing/_index.md；repo tests/func_io/_index.md | 修改 | 改成表格的一列；timing/ 補上容許差別的紀錄 |
| asm_align/ 是函式名單與例外紀錄 | repo tools/asm_align/asm_align.py:100-102 | 修改 | 原寫法相同，改成表格的一列 |
| play/ 的內容，和重建版先前的結果比對，`combat_attack` 另外核對傷害公式 | repo tools/fd2_play/compare.py:13-15,32；repo tools/fd2_play/run_all.py；repo tests/play/scenarios/combat_attack.json；repo tests/play/_index.md | 修改 | 原列出程式、指令與挑選場景的規則，正本在 tools/fd2_play/ |

## L19-25 6:c11444fa105f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個測試檔不依賴畫面、音效與檔案 | repo tests/battle/btlrng.c；repo tests/save/savecsum.c；repo tests/table/table.c | 修改 | 原寫「callee ≤2、無 spy、不碰 0xA0000/AIL/BIOS」等術語，改成白話 |
| 亂數測試的對象 | ghidra 0x4E893 fd2_advance_rng_state；repo tests/battle/btlrng.c | 修改 | 刪去測試內容與用途的說明 |
| 存檔測試的對象是檢查碼與加解密 | ghidra 0x4DBB9 fd2_save_compute_checksum；ghidra 0x4DBD8 fd2_save_crypt_buffer；repo tests/save/savecsum.c | 修改 | 刪去演算法的說明 |
| 表測試的對象是 table.c 的查詢函式 | repo tests/table/table.c；src src/table/table.c:1-10 | 修改 | 原寫「含越界邊界」；測試只取表內的筆，沒有越界的輸入 |

## L27-31 4:03a0fc83f733

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 執行單元測試的指令 | run `python tools/code_emit/build_test.py`：gate_pass true、tests_passed 30、tests_failed 0、exit 0；repo tools/code_emit/build_test.py | 修改 | 原寫「末行應為 Results: N passed, 0 failed」；那是 TEST.OUT 的內容，這支工具印的是 JSON |
| 讀結果、旗標與要不要跑 | repo tools/code_emit/build_test.md | 改成連結 | 原在本文重複 `unit_scope.py` 的判定規則、編譯器與旗標的傳法 |

## L35-37 3:3b788b16d4dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 期望值依原版 asm，不寫成 `&table[i]` | repo tests/table/table.c:59-85；repo tests/save/savecsum.c | 修改 | 原把每一類測試釘住的數值都寫在索引；數值與位址在測試檔的註解，這裡只留撰寫規則 |
| `where.py` 印出測試檔與進入函式 | repo tests/where.py:88-98；run `python tests/where.py table/table.c` 印出 tests/table/table.c 與 run_table_table_tests，`save/save.c` 印出要新建的檔 | 修改 | 原只列檔名，沒有用法 |
| 檔名 8.3；接近 1000 行時分成數字結尾的檔 | repo tests/naming.py:4-5,22-28；repo tests/where.py:24,52-85 | 修改 | 新增；`where.py` 的訊息叫人來這裡看分檔的做法，原來沒有寫 |
| 新增或移除 .c 檔後用 `genbuild.py --apply`；不加時不寫入 | repo tests/genbuild.py:238-262；run `python tests/genbuild.py`：64 個 src 檔、3 個測試檔、exit 0；run 以 `genbuild.gen_all()` 比對四個檔，產生的內容與現況完全相同 | 修改 | 原只提測試檔，新增 src 檔也要執行 |

## L41-56 15:9776870ac7e6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| testmain.c 與 testglob.c 的用途 | repo tests/testmain.c；repo tests/testglob.c；run 測試建置的連結輸出有 70 個 redefinition 警告，都是 testglob.c 的替身 | 修改 | 刪去連結警告的說明，正本在 tools/code_emit/build_test.md |
| testharn.h、blitprob.h 的用途 | repo tests/include/testharn.h；repo tests/testglob.c:4-8 | 修改 | 原只列 testharn.h |
| genbuild.py 產生哪些內容 | repo tests/genbuild.py:1-24,217-246 | 修改 | 原把 genbuild、naming、where 三支並列成產生建置檔的程式；只有 genbuild 會產生，另兩支各有用途 |
| naming.py、where.py 的用途 | repo tests/naming.py:1-6；repo tests/where.py:88-98；run `python tests/where.py nope.c`：exit 1 | 修改 | 同上一列 |
| build.bat 與 test.lnk | repo tests/build.bat；repo tests/test.lnk | 修改 | 原沒有自己的一列 |
| dosbox.conf 是模板 | repo tests/dosbox.conf；repo tools/code_emit/build_test.py:116-162 | 修改 | 刪去標記取代的細節，正本在 tools/code_emit/build_test.md |
| dosbox_dbg.conf 供手動使用 | repo tests/dosbox_dbg.conf | 修改 | 補上使用前要改 `D:` 的路徑、從 repo 根目錄啟動 |
| 兩支測試的用途 | repo tests/test_where.py；repo tests/test_workspace_out.py | 修改 | 新增；檔案清單原來沒有這兩個檔 |
| 輸出在 tests/OUT/，不進版控 | repo tools/code_emit/build_test.py:42-44；run `git check-ignore tests/OUT`：被忽略 | 修改 | 新增 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「退役：舊 per-function spy 單元測試」整節 | repo CLAUDE.md | 刪除 | 是過去測試的經過，而且引用不能引用的過時資料夾 |
| `build_replay.py`、`run_play.py`、`run_all.py` 的指令與挑場景的規則 | repo tools/fd2_play/_index.md；repo tools/fd2_play/usage.md | 刪除 | 原在第一節；工具的文件已有相同內容，表格已連過去 |
| 密碼表的三個測試「是唯一的執行期檢查，不算關卡的必要條件」 | repo rebuild_info/records/review/static_only.tsv:142；repo tests/table/table.c | 刪除 | 是個別測試的內容，不放索引；沒有呼叫者的事實已記在靜態 review 的清單 |
| 亂數、加解密與道具表各釘住哪些數值 | repo tests/battle/btlrng.c；repo tests/save/savecsum.c；repo tests/table/table.c:65-85 | 刪除 | 測試檔的註解已逐項寫明數值與原版位址 |
