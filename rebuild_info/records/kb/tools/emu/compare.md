# tools/emu/compare.md

判斷者：agent
commit：599bd9d4c

## L5-12 6:13ba7815285d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 記錄每個寫過的 byte 的最終值與 live-in（這次執行寫入之前就讀到的） | repo tools/emu/EmuRun.java:79-91,322-324 | 修改 | 原寫「先讀後寫的 byte」；只讀不寫的 byte 也會記錄 |
| 堆疊與 code 物件不記錄 | repo tools/emu/EmuRun.java:74-77；repo tools/emu/emu.py:647-657 | 保留 | |
| `dat` 替身放進配置區的內容不算寫入，讀到時算 live-in | repo tools/emu/EmuRun.java:288-300；run 以 EmuRun.java 執行自製的小段機器碼呼叫 `dat` 替身：寫入只有大小欄 4 byte | 修改 | 新增；原來沒有寫這個例外，「每個被寫過的 byte」不完整 |
| 遊戲資料的四種來源與名稱寫法 | repo tools/emu/emu.py:440-463 | 保留 | |
| 其他類的內容，只計數 | repo tools/emu/emu.py:440-463,540-548,721-722；repo tools/emu/test_emu.py:409-427；run 以 `emu.Side.classify` 對 CH02 兩邊的快照查 0x41A、0x46C、0xA0000，都是 `other` | 修改 | 補上 LE 物件之外的低位記憶體 |
| 以名稱對應；只有 `pointer` 欄位換成記號，其餘照原值 | repo tools/emu/emu.py:465-480,549-555 | 修改 | 補上空指標 `&0` 與認不出來的 `&?` 兩種記號，報告中會看到 |

## L14-20 6:15958773e21b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全部執行都通過才是結束碼 0 | repo tools/emu/emu.py:758,850 | 保留 | |
| 兩邊狀態都是 `ok`；`EAX` 依 `returns` 相等 | repo tools/emu/emu.py:107,715-717,728-731 | 保留 | |
| 遊戲資料的寫入相等，扣掉例外紀錄中列出的全域 | repo tools/emu/emu.py:364-382,723-726,734-736；repo rebuild_info/records/exceptions/pathfind-step-stack-scratch.md | 保留 | |
| 替身的順序與次數相同，不比參數 | repo tools/emu/emu.py:732-733；repo tools/emu/EmuRun.java:129-140,305 | 修改 | 原來只寫順序；次數不同也算不一致 |
| live-in 一致的條件，單邊讀的與另一邊的起始值比 | repo tools/emu/emu.py:519-538,739-753 | 保留 | |

## L24-27 4:b9753377cd8f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 直接寫到 VGA 記憶體的畫面內容不同也不列為不一致 | repo tools/emu/emu.py:440-463,540-548,719-722；run 以 `emu.Side.classify` 對 CH02 兩邊的快照查 0xA0000、0xAFA00，都是 `other` | 修改 | 新增；原來沒有寫這個盲點 |
| 其他的 byte 只看得到計數不同 | repo tools/emu/emu.py:721-722,778-779 | 保留 | |
| 原版的緩衝區溢出會寫到野位址，值隨堆積佈局而定 | ghidra 0x1598A fd2_ai_score_offensive_spell；ghidra 0x14B16 fd2_collect_unmarked_tile_positions；commit 2a3a9192b；repo rebuild_info/records/emulation/fd2_ai_score_offensive_spell.md | 修改 | 內容不變，加上實例的連結；asm 中 `malloc` 固定 0x190 byte，寫入的迴圈沒有檢查格數 |
| 單邊讀而另一邊沒有名稱的位置不檢查，以及哪些資料會這樣 | repo tools/emu/emu.py:482-500,746-749；repo tools/emu/symbols.py:106-142；repo tools/fd2_build/build_fd2.py:221-222；run 以 `symbols.load_map` 讀重建版的 map：`cutscene_event_script_data` 在 map 中（旗標 `s`），不在讀出的符號表；src src/table/btltab.c:216-217；src src/table/chtab3.c:101；ghidra 0x51F96 data_fd2_battle_job_magic_resist_table；run 比較原版符號表與重建版 map 的名稱：只有原版有名稱的 `data_fd2_` 資料是區域陣列初值、字串、浮點常數與過場腳本等 | 修改 | 原寫「原版有而 src/ 沒有對應的資料」；這些資料在 src/ 都有對應，只是工具從 map 取不到名稱：編譯器產生的常數不在 map，檔案層級的 static 在 map 而工具不採用。補上例子與後果（內容不同只能從輸出看出來） |
| 只有一邊讀的配置區 byte 不檢查，計入 `arena` | repo tools/emu/emu.py:527-533,749；repo tools/emu/test_emu.py:403-405 | 修改 | 補上它在報告中的名稱 |
| 替身參數不比；順序不同時配置區比對會跟著失敗 | repo tools/emu/EmuRun.java:285-291,305；repo tools/emu/emu.py:446-447,732-736 | 保留 | |

## L31-46 12:8b74e8a5fef7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫面只印前 6 次，每次差異只記前 8 項 | repo tools/emu/emu.py:734-736,753,782-787,830-832 | 修改 | 新增；看畫面時會誤以為只有這幾筆 |
| `eax`、`out` 差異的格式與處理 | repo tools/emu/emu.py:730-738,782-783；repo rebuild_info/records/_index.md:292-300 | 修改 | 補上 `None` 的意思 |
| `stubbed calls`、`INPUT` 的意思 | repo tools/emu/emu.py:732-753,762-767,784-785 | 保留 | |
| `maxsteps@PC` 的原因 | repo tools/emu/EmuRun.java:309；run 以 EmuRun.java 執行自製的小段機器碼：空迴圈與跳到沒有內容的記憶體都停在 maxsteps | 修改 | 補上跳到沒有內容的記憶體；替身只換得掉 callee 裡的迴圈，寫明這個限制 |
| `fault@PC` 的原因 | repo tools/emu/EmuRun.java:310-313；run 以 EmuRun.java 執行自製的小段機器碼：`INT 21h`、`IN`、`OUT`、`UD2` 都是 fault 並附原因 | 修改 | 原來和 `error@PC` 寫成同一個原因，拆成兩列，補上無效的指令 |
| `error@PC` 的原因 | repo tools/emu/EmuRun.java:120-127,281-287,316-319；run 以 EmuRun.java 執行自製的小段機器碼：配置過大、沒有這個 DAT 檔、資源編號過大都是 error 並附原因 | 修改 | 原寫「模擬器做不到的指令」；這個狀態來自替身自己的檢查 |
| `PC` 是快照的線性位址；不是 `ok` 的執行不比對其他項目 | repo tools/emu/EmuRun.java:264,309-318；repo tools/emu/emu.py:647-657,715-717 | 修改 | 新增；直接拿去 Ghidra 查會查錯 |
| `distinct_outcomes` 的算法與用途 | repo tools/emu/emu.py:718,754-756 | 修改 | 原寫「太少表示沒有走到不同的路徑」；不同路徑也可能結果相同，改成「可能」，並寫明只算原版那一邊、不含種子 |
| `exceptions applied` 列出全域與次數 | repo tools/emu/emu.py:723-726,776-777 | 修改 | 原寫「列出寫入」；印出的是全域名稱與次數 |
| 輸出資料夾、先清空與檔名 | repo tools/emu/emu.py:161-163,796-832；repo tools/state_snap/state_snap.py:99-110；repo tools/emu/original_cache.md | 修改 | 補上 `orig_symbols.tsv` 與重新產生原版輸出時多出的檔案 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| chNN.report.json | `emu.py run` 產生的報告檔名樣式，NN 是章號，不是 repo 中的檔案 |
