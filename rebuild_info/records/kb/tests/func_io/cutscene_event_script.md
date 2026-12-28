# tests/func_io/cutscene_event_script.md

判斷者：agent
commit：9bbb6c7ee

## L3-3 1:ec9c1217a3b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/table/table.c`，以過場事件編號為索引，回傳指標表中那個元素的值；三個指令的位址 | ghidra 0x4E7F8-0x4E808 fd2_get_cutscene_event_script；src src/table/table.c:689-692 fd2_get_cutscene_event_script | 修改 | 補上讀參數的 0x4E7FB 與「從 0 起算」；其餘兩個位址原來就正確 |
| 回傳的是 0x62980 起的過場腳本中第 `event_id` 段的位址 | ghidra 0x627D8 data_fd2_chapter_cutscene_event_script_ptr_table_106；run 自寫腳本讀 Ghidra 的 106 個指標：依序等於 106 個腳本標籤的位址，也等於 src/table/chtab3.c 的 106 個位移加 0x62980 | 保留 | |
| 只讀參數與這張唯讀的表，遊戲狀態不影響結果，只用 CH01 待命快照 | ghidra 0x4E7F8-0x4E808 fd2_get_cutscene_event_script；ghidra 0x627D8 data_fd2_chapter_cutscene_event_script_ptr_table_106；src src/table/chtab3.c:291 data_fd2_chapter_cutscene_event_script_ptr_table_106 | 修改 | 原寫「輸入只有參數，取自 CH01 待命快照」；參數由規格寫出，取自快照的是表。這張表的引用只有 0x4E801 的讀取，沒有寫入 |

## L5-5 1:8b1dfdee25f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有緩衝區；唯一呼叫者在 0x1367B 推入它自己的參數 | ghidra 0x1366A-0x13684 fd2_cutscene_event_trigger；src src/field/chtrans.c:68 fd2_cutscene_event_trigger | 保留 | |
| 呼叫者推入的都是 0～0x69 的常數 | run 自寫腳本逐一檢查 0x1366A 的 110 個呼叫點：前一個指令都是推入常數，另有四處推入常數後跳到共用的呼叫點，合起來 0～105 每個編號都出現，沒有範圍外的值；ghidra 0x333EE-0x333F0, 0x3366D-0x3366F, 0x33699-0x3369B, 0x23BE6-0x23BE8 | 保留 | |
| 表的 106 個元素對應事件 0～105 | ghidra 0x627D8 data_fd2_chapter_cutscene_event_script_ptr_table_106；src src/table/chtab3.c:291 data_fd2_chapter_cutscene_event_script_ptr_table_106 | 保留 | |

## L7-11 5:52dddb43eddb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 事件 0 是第一段，105 是最後一段 | ghidra 0x62980 data_fd2_chapter_cutscene_event_script_000；ghidra 0x634B9 data_fd2_chapter_cutscene_event_script_105 | 保留 | |
| 事件 10 是中間的一般腳本 | ghidra 0x62A6E data_fd2_chapter_cutscene_event_script_010；run 依 0x13687～0x136BA 的讀法解析：6 組，正好用完 25 bytes | 修改 | 原文只列出編號，沒有說明是哪一種 |
| 事件 24 宣告的配對數比內容多一對，解讀時會讀到下一段的開頭 | ghidra 0x62BD0 data_fd2_chapter_cutscene_event_script_024；ghidra 0x1369A-0x136BA, 0x13844-0x1385A fd2_cutscene_event_trigger；run 解析：宣告 5 對，段內只有 4 對（11 bytes，解讀要 13 bytes） | 修改 | 原寫「多一組」；「組」在腳本中是另一層單位，改成「一對」，並補上後果 |
| 事件 84 有兩組動作，開頭的組數是 1，第二組不會執行 | ghidra 0x6321C data_fd2_chapter_cutscene_event_script_084；ghidra 0x13832-0x1383E fd2_cutscene_event_trigger | 修改 | 補上原因（開頭的組數是 1） |

## L13-13 1:3a44b5d3ff09

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 腳本由呼叫者解讀，本函式只回傳位址；沒有分支，五個案例走同一條路徑 | ghidra 0x4E7F8-0x4E808 fd2_get_cutscene_event_script；ghidra 0x13687-0x1369A fd2_cutscene_event_trigger | 修改 | 新增前半句，免得誤會事件 24、84 會走不同的路徑 |

## L15-15 1:2a82802dc0ca

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表的元素以 `pointer` 宣告，讀到時比記號；回傳值以 `returns ... pointer` 比記號 | repo tools/func_io/func_io.py:435-441,459-479,624-640,707-732 | 保留 | |
| 原版逐段標成 `_000`～`105`；src/ 是 `chtab3.c` 的 static 陣列，大小 2898，兩邊沒有共同的名稱 | ghidra 0x62980 data_fd2_chapter_cutscene_event_script_000；ghidra 0x634B9 data_fd2_chapter_cutscene_event_script_105；src src/table/chtab3.c:101 cutscene_event_script_data | 保留 | |
| 從原版第一段起的 2898 bytes 與重建版整個陣列是同一份資料 | data FD2.LE+0x53ec8-0x54a19；run 自寫腳本比對原版 0x62980 起的 2898 bytes 與 src/table/chtab3.c 的陣列內容：完全相同 | 保留 | |
| 指進這段的指標兩邊都換成 `&same:script+位移` | repo tools/func_io/func_io.py:428-441,602-619 | 保留 | |

## L17-32 16:0489c39f8143

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 1 章待命快照、`returns`、106 個連續指標、`same` 的長度與兩邊名稱、五個案例的參數 0、10、24、84、105，都與正文相同，寫法合乎工具語法 | repo tools/func_io/func_io.py:121-255；src src/table/chtab3.c:101 cutscene_event_script_data；ghidra 0x62980 data_fd2_chapter_cutscene_event_script_000 | 保留 | |
