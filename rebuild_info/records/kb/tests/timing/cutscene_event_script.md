# tests/timing/cutscene_event_script.md

判斷者：agent
commit：8918a0ed0

## L3-3 1:f8bd35066434

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，以過場事件編號為索引（從 0 起算），從指標表讀出那段腳本的指標 | ghidra 0x4E7F8-0x4E808 fd2_get_cutscene_event_script；ghidra 0x627D8 data_fd2_chapter_cutscene_event_script_ptr_table_106；src src/table/table.c:689-692 fd2_get_cutscene_event_script | 修改 | 補上「從 0 起算」；索引只乘以 4 就加上表的位址，沒有減 1 |
| 本體 7 條指令與位址範圍，沒有分支 | ghidra 0x4E7F8-0x4E808 fd2_get_cutscene_event_script；data FD2.LE+0x4cd40-0x4cd50 | 保留 | 逐條對照過 |
| 不論參數與記憶體內容是什麼，執行的指令都相同 | ghidra 0x4E7F8-0x4E808 fd2_get_cutscene_event_script | 修改 | 只改語句：原寫「執行的指令與參數的值、記憶體內容都無關」，讀起來不清楚 |

## L5-5 1:93198937496d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只讀堆疊上的參數與唯讀的表，所以只用一張快照 | ghidra 0x4E7FB, 0x4E801 fd2_get_cutscene_event_script；src src/table/chtab3.c:291 data_fd2_chapter_cutscene_event_script_ptr_table_106 | 修改 | 原來只寫「表是唯讀的」；補上另一個讀取是堆疊上的參數。表的引用只有 0x4E801 的讀取，沒有寫入 |
| 表有 106 個元素，對應事件 0～105；驅動是第一個、最後一個與中間三個事件，各一次 | ghidra 0x627D8 data_fd2_chapter_cutscene_event_script_ptr_table_106；src src/table/chtab3.c:291 data_fd2_chapter_cutscene_event_script_ptr_table_106；run 以 `tools/timing/timing.py` 的 `parse_spec` 讀本規格成功，`call` 行的參數依序是 0、10、24、84、105 | 修改 | 數值沒有變；補上表的大小，看得出 0 與 105 是頭尾 |
| 唯一呼叫者 `fd2_cutscene_event_trigger` 在 0x1367B 推入它自己的參數 | ghidra 0x1366A-0x13684 fd2_cutscene_event_trigger；src src/field/chtrans.c:68 fd2_cutscene_event_trigger | 保留 | 入口後推了 4 個暫存器並配置 0x5C，所以 ESP+0x70 是第一個參數；0x4E7F8 的引用只有 0x1367F 這個呼叫 |
| 它的呼叫者推入的都是常數，涵蓋 0～105 的每個編號，沒有範圍外的值 | run 自寫腳本掃描 FD2.LE 程式區塊中呼叫 0x1366A 的 110 處：前一個指令都是推入常數，另有 4 處推入常數後跳到共用的呼叫點，合起來恰好是 0～105 每個編號；ghidra 0x23BE8, 0x333F0, 0x3366F, 0x3369B | 修改 | 原寫「都是 0～0x69 的常數」，正確；改用與規格相同的十進位，並補上每個編號都會出現，說明驅動的五個值都是遊戲會傳入的 |
| 只有一條路徑，全部涵蓋 | ghidra 0x4E7F8-0x4E808 fd2_get_cutscene_event_script | 保留 | |

## L7-11 4:d6ea64339a36

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋是 `arg0:x`，參數不列入 | repo tests/timing/cutscene_event_script.md；repo tools/timing/spec.md | 保留 | |
| 參數在 0x4E7FB 讀入 EAX、0x4E7FE 左移 2 位、0x4E801 當位址的一部分，沒有比較或條件跳躍 | ghidra 0x4E7FB, 0x4E7FE, 0x4E801 fd2_get_cutscene_event_script | 修改 | 原來只寫「左移」，補上位數與意義（乘以 4） |

## L13-21 9:9068d582131e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L14：CH01 待命快照一張 | repo tools/timing/spec.md；run `parse_spec` 讀出的起始快照是 idle 第 1 章 | 保留 | |
| L15-19：五個驅動呼叫，事件編號與正文相同 | run `parse_spec` 讀出的呼叫參數是 0、10、24、84、105 | 保留 | |
| L20：追蹤 `fd2_get_cutscene_event_script` | run `parse_spec` 讀出的追蹤函式只有它，指紋 `arg0:x` | 保留 | |
