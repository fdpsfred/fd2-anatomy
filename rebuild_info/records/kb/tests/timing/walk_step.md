# tests/timing/walk_step.md

判斷者：agent
commit：54b0bab85

## L3-3 1:b9b7da1e6d54

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個函式的位置，行走一步的 6 畫格迴圈，每畫格合成戰場、複製到畫面、等待 | src src/anim/aniwalk.c:79 fd2_walk_step_down；src src/anim/aniwalk.c:174 fd2_walk_step_left；src src/anim/aniwalk.c:262 fd2_walk_step_up；src src/anim/aniwalk.c:361 fd2_walk_step_right；ghidra 0x12F21-0x12FD3 fd2_walk_step_down；ghidra 0x1307C-0x13131 fd2_walk_step_left；ghidra 0x1320B-0x132F0 fd2_walk_step_up；ghidra 0x1338B-0x1343F fd2_walk_step_right | 保留 |  |
| 等到 BIOS tick 與上一次記下的值不同為止，所以指令數影響畫格長度 | ghidra 0x1346A-0x13482 fd2_wait_one_bios_tick | 修改 | 原寫「等一個 tick，指令數計入畫格長度」；等待是從上一次記下的 tick 起算，補上這個原因 |

## L5-5 1:37b707189306

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 30 章待命快照直接呼叫上 7、下 7、左 3、右 6 次，視窗原點 Y 寫成 0 後再上 1 次 | repo tests/timing/walk_step.md；repo tools/timing/spec.md | 修改 | 補上最後一次向上走，走到原本沒有涵蓋的 293 條那條路徑 |
| 0 號單位的 y 最小 7、x 最小 3、右邊剩下最少 3 格，全程留在地圖內，結束時在原位置右邊 3 格、上面 1 格 | run 以自寫的 Unicorn 腳本從原版 30 章的待命快照執行規格的 24 個驅動呼叫：第 16 章 y=7、第 13 章 x=3、第 21 章 x=37 而地圖寬 41，最後一步從原位置向上走，y 少 1 | 修改 | 結束的位置隨新增的一步改變 |
| 每個條件跳躍的兩個方向都執行到 | run 以自寫的 Unicorn 腳本從原版 30 章的待命快照執行規格的 24 個驅動呼叫：四個函式的每條指令都走到，每個條件跳躍的兩個方向都走到；ghidra 0x12EF7, 0x12F0A, 0x12F96 fd2_walk_step_down；ghidra 0x1305C, 0x13065 fd2_walk_step_left；ghidra 0x131CA, 0x131EB, 0x131F4, 0x132AD fd2_walk_step_up；ghidra 0x13361, 0x13374, 0x13400 fd2_walk_step_right | 保留 |  |
| 差是單位座標減去視窗原點 | ghidra 0x12EEE fd2_walk_step_down；ghidra 0x13053 fd2_walk_step_left；ghidra 0x131E2 fd2_walk_step_up；ghidra 0x13358 fd2_walk_step_right | 修改 | 原來只在第一列說明，後面三列的「差」沒有定義 |

## L7-12 6:f740ee4be154

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 下：295、299、307 與跳躍位址，299 只有第 7 章，捲動時合成 9 列 | ghidra 0x12EF4-0x12F1B, 0x12F94-0x12FD3 fd2_walk_step_down；run 以 x86 模擬器從 30 章的原版待命快照執行規格的 23 個呼叫（替身照規格）並計數，相同 | 修改 | 數字與位址都對；補上「只有」第 7 章 |
| 左：300、302、304 與跳躍位址，302 只有第 13 章 | ghidra 0x13059-0x13076 fd2_walk_step_left；run 以 x86 模擬器從 30 章的原版待命快照執行規格的 23 個呼叫（替身照規格）並計數，相同 | 修改 | 數字與位址都對；補上「只有」第 13 章 |
| 上：324、328、295、293 與跳躍位址，295 只有第 16 章，293 是視窗原點 Y 為 0 而且差 ≥ 2 | ghidra 0x131C3-0x13205, 0x13214, 0x132A6-0x132AD fd2_walk_step_up；run 以自寫的 Unicorn 腳本從原版 30 章的待命快照執行規格的 24 個驅動呼叫：最後一次向上走每一章都是 293 條，其餘各次是 324、328 或 295 條 | 修改 | 補上 293 條的路徑；原來列在「沒有走到的組合」 |
| 右：295、299、307 與跳躍位址，299 只有第 21 章，捲動時合成 14 欄 | ghidra 0x1335E-0x13385, 0x133FE-0x1343F fd2_walk_step_right；run 以 x86 模擬器從 30 章的原版待命快照執行規格的 23 個呼叫（替身照規格）並計數，相同 | 修改 | 數字與位址都對；補上「只有」第 21 章 |
| 指令數含 `__CHK` | ghidra 0x36CD7-0x36CE4 __CHK；run 以 x86 模擬器從 30 章的原版待命快照執行規格的 23 個呼叫（替身照規格），計數包含 `__CHK` 與它呼叫的 `__STK` | 保留 |  |

## L14-14 1:3ed23a1762ac

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章合計各路徑的呼叫次數 | run 以自寫的 Unicorn 腳本從原版 30 章的待命快照執行規格的 24 個驅動呼叫：上 324／328／295／293 是 110／99／1／30，下 295／299／307 是 151／1／58，左 300／302／304 是 72／1／17，右 295／299／307 是 172／1／7 | 修改 | 補上新增的 30 次 293 條 |

## L16-16 1:e23e7aee6f26

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 最後一次向上走之前把視窗原點 Y 寫成 0；前面 7 次向上走都沒有遇到原點為 0 而且差 ≥ 2 的情形，這一步的差每一章都 ≥ 2 | ghidra 0x131C3-0x13205 fd2_walk_step_up；run 以自寫的 Unicorn 腳本從原版 30 章的待命快照執行規格的 24 個驅動呼叫：前 7 次向上走沒有 293 條的，最後一次 30 章都是 293 條 | 修改 | 原寫這個組合沒有走到；規格加了一次呼叫，改成說明它怎麼安排 |
| 遊戲中視窗停在地圖最上面、單位從 y 為 2～7 的位置往上走時就是這種狀態 | ghidra 0x131C3-0x131F4 fd2_walk_step_up；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles | 修改 | 新增；說明寫入的值是遊戲中會出現的。y 為 0 或 1 時差小於 2，不走這條路徑 |

## L18-18 1:ae7d627d0338

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫的遊戲函式都是 `marker` 或 `stub`，只數四個函式自己的指令與 `__CHK` | repo tests/timing/walk_step.md；repo tools/timing/spec.md；ghidra 0x12F2A-0x12F5A, 0x12F6C-0x12F7F, 0x12FB8 fd2_walk_step_down；ghidra 0x1308D-0x130A1, 0x130E1, 0x130F3, 0x1311B-0x13123, 0x13175 fd2_walk_step_left；ghidra 0x13234-0x1326C, 0x1327E-0x13291, 0x132DE fd2_walk_step_up；ghidra 0x13394-0x133C4, 0x133D6-0x133E9, 0x13422 fd2_walk_step_right | 修改 | 原寫被呼叫的函式都不執行、只數自己的指令，但 `__CHK` 會執行也會計入，與表頭矛盾；並刪掉「它們是各自的處理單位」這句工作流程用語 |
| 不使用它們的回傳值 | ghidra 0x12F2F-0x12F40, 0x12F57-0x12F62, 0x12F71-0x12F8A fd2_walk_step_down；ghidra 0x13092-0x130B6, 0x130E6-0x13109, 0x13120-0x1312C, 0x1317A-0x13184 fd2_walk_step_left；ghidra 0x13239-0x13252, 0x13269-0x13274, 0x13283-0x1329C fd2_walk_step_up；ghidra 0x13399-0x133AA, 0x133C1-0x133CC, 0x133DB-0x133F4 fd2_walk_step_right | 保留 | 每次呼叫之後 `EAX` 都先被覆寫，沒有被讀取 |

## L20-26 6:8442ae4eb5d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `char_idx` 決定讀寫哪個單位，並傳給腳步聲函式 | ghidra 0x12EC1-0x12ED5, 0x12F68-0x12F6C fd2_walk_step_down；ghidra 0x13024-0x13038, 0x13089-0x1308D fd2_walk_step_left；ghidra 0x1319C-0x131B0, 0x1327A-0x1327E fd2_walk_step_up；ghidra 0x1332C-0x13340, 0x133D2-0x133D6 fd2_walk_step_right | 保留 |  |
| 座標是捲動判斷的一邊，以驅動序號指認，兩邊相同 | ghidra 0x12EEE, 0x12FD5-0x12FDD fd2_walk_step_down；ghidra 0x13053, 0x13137-0x1313D fd2_walk_step_left；ghidra 0x131E2, 0x132F5-0x132FD fd2_walk_step_up；ghidra 0x13358, 0x13441-0x13449 fd2_walk_step_right；repo tools/emu/battlesnap.py；repo tools/timing/snapshots.md；run 比較兩邊的 CH02 待命快照：0 號單位的 80 bytes 與視窗原點都相同 | 修改 | 把「一邊」改成「差的被減數」，語意不變 |
| 視窗原點是差的減數，也是到邊緣、不捲動與往上的函式兩處分支的條件 | ghidra 0x12EEE, 0x12F04 fd2_walk_step_down；ghidra 0x13053, 0x1305E fd2_walk_step_left；ghidra 0x131C3, 0x131E2, 0x131ED, 0x132A6 fd2_walk_step_up；ghidra 0x13358, 0x1336E fd2_walk_step_right | 修改 | 原寫 0x131C3 也是選合成分支的條件；它只決定捲動列數的初值。補上下、右判斷是否到地圖邊緣的位址 |

## L28-32 4:da06e65a0412

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖的寬與高只在載入章節地圖時寫入 | ghidra 0x10224, 0x1022E fd2_load_save_and_init_engine；ghidra 0x10928, 0x10932 fd2_load_chapter_battle_data；ghidra 0x53AC1 data_fd2_battle_map_width_tiles；ghidra 0x53AC5 data_fd2_battle_map_height_tiles | 修改 | 補上寫入的位址作為依據（全部引用中只有這幾處是寫入） |
| 視窗的寬與高只被讀取，值是 13 與 8 | ghidra 0x51A87 data_fd2_battle_view_window_width_tiles；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles；run 讀 30 章的原版待命快照，都是 13 與 8 | 修改 | 原寫「唯讀常數」；它們是一般全域，只是所有引用都是讀取 |
| 單位陣列指標只用來計算單位的位址 | ghidra 0x12ECF fd2_walk_step_down；ghidra 0x13032 fd2_walk_step_left；ghidra 0x131AA fd2_walk_step_up；ghidra 0x1333A fd2_walk_step_right | 修改 | 新增；四個函式都讀它，原來沒有列出 |
| 工作區指標、游標座標與五個捲動用的全域沒有分支看它們 | ghidra 0x12F1B, 0x12F40, 0x12F84-0x12F8E, 0x12FEA-0x12FFE fd2_walk_step_down；ghidra 0x13049, 0x13076, 0x130A6-0x130BA, 0x130E9, 0x13149-0x1316F fd2_walk_step_left；ghidra 0x131CC-0x131D8, 0x13205, 0x13296-0x132A0, 0x132B3, 0x132E6, 0x1330A fd2_walk_step_up；ghidra 0x13352, 0x13385, 0x133EE-0x133F8, 0x13455 fd2_walk_step_right | 修改 | 原寫「四個捲動用的全域」，實際寫入的有五個；補上位址 |

## L34-73 40:e204614c3baa

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章待命快照、24 個驅動呼叫與一個 `set`，順序與正文相同 | repo tests/timing/walk_step.md；repo tools/timing/spec.md；run 以 `parse_spec` 解析：30 張快照、24 個呼叫、1 個 `marker`、7 個 `stub`、4 個 `track` | 修改 | 加上最後的 `set` 與向上走 |
| `marker` 與 `stub` 涵蓋四個函式呼叫的全部遊戲函式 | ghidra 0x12F2A-0x12FB8 fd2_walk_step_down；ghidra 0x1308D-0x13175 fd2_walk_step_left；ghidra 0x13234-0x132DE fd2_walk_step_up；ghidra 0x13394-0x13422 fd2_walk_step_right | 保留 |  |
| 指紋項與正文的表相同 | repo tests/timing/walk_step.md；repo tools/timing/spec.md | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結果段：兩邊呼叫數、共同指紋數與計數全部相等 | repo tools/timing/output.md | 刪除 | 比對結果由 `timing.py count` 每次執行時判定，寫在文件中只是某一次的紀錄；有用的各路徑次數已移到路徑表之後 |
