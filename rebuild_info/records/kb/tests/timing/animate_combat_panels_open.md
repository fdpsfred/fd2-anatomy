# tests/timing/animate_combat_panels_open.md

判斷者：agent
commit：d29688f46

## L3-3 1:da0a134155fb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式的檔案、位址、參數順序；時序敏感的一般 C 函式 | ghidra 0x1EB05-0x1EC29 fd2_animate_combat_panels_open；src src/anim/anicombt.c:1042-1087 fd2_animate_combat_panels_open；repo rebuild_info/records/functions/fd2_animate_combat_panels_open.md | 保留 | |
| 什麼時候播放：快速時電腦單位的物理攻擊 | ghidra 0x154F5-0x154FE, 0x1554C fd2_execute_ai_physical_attack；src src/battle/btl_ai.c:178-248 fd2_execute_ai_physical_attack；src src/battle/btl_ai.c:51,109,128 | 修改 | 原寫「電腦單位的快速物理攻擊開始時」，看不出「快速」是遊戲速度設定；補明條件，並寫明電腦單位包含電腦控制的友軍 |
| 10 格、畫在 VGA 畫面、每格 `delay(25)` | ghidra 0x1EB5B, 0x1EB79, 0x1EBBE-0x1EBC0 fd2_animate_combat_panels_open | 保留 | |
| 前 9 格還原畫面，最後一格留著 | ghidra 0x1EBC8-0x1EBF8 fd2_animate_combat_panels_open | 修改 | 補上最後一格不還原，這是還原次數比繪製少的原因 |
| 自己的指令只取決於能否反擊；第二塊面板的四個分支 | ghidra 0x1EB34, 0x1EB4C, 0x1EB8E, 0x1EBE0, 0x1EC0E fd2_animate_combat_panels_open | 修改 | 原寫「執行的指令只取決於」反擊判斷的結果；計數也包含被呼叫的函式，它們的路徑還取決於位置與面向，所以限定為本函式自己的指令 |

## L5-5 1:5d9b44141cb2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計數包含照常執行的兩個函式 | repo tools/timing/output.md；run 以 Unicorn 對原版第 1 章待命計時快照與重建版第 1 章待命快照執行規格的 3 個驅動呼叫：兩個都有執行到 | 保留 | 原在文末，移到這裡 |
| 反擊判斷的路徑取決於哪些輸入 | ghidra 0x1F10F, 0x1F120-0x1F14B, 0x1F153-0x1F17D fd2_check_can_counter_attack；src src/battle/battle.c:980-1012 fd2_check_can_counter_attack | 修改 | 原文沒有寫；補上 |
| 面板位置的路徑取決於面向與視窗內的位置 | ghidra 0x1EC4F-0x1EC6D, 0x1EC70-0x1ECC2 fd2_compute_combat_panel_screen_pos；src src/battle/battle.c:672-713 fd2_compute_combat_panel_screen_pos | 修改 | 原文沒有寫；兩個相鄰單位對調時總指令數就差 1 條（座標差的正負不同） |

## L7-7 1:bbaef50a4896

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照中的真實資料、視窗原點、三個單位都在視窗內 | run 讀原版第 1 章待命計時快照：視窗原點 (0, 13)、13×8 格，0 號 (7, 14)、8 號 (3, 18)、10 號 (2, 18) | 修改 | 補上視窗大小，讀者才能自己確認單位在視窗內 |

## L9-13 5:81fb2892b623

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 座標；前兩個呼叫相鄰而能反擊，兩塊面板 | run 讀原版第 1 章待命計時快照：8 號與 10 號都沒有麻痺，裝備 0x00 號武器，最小射程 1；run 以 Unicorn 對原版第 1 章待命計時快照與重建版第 1 章待命快照執行規格的 3 個驅動呼叫：各畫 20 次 | 保留 | 重建版快照用的是比目前 baseline 早的建置；依兩份連結 map，本函式與它執行到的 5 個遊戲函式長度都沒有變 |
| 0 對 10 不相鄰，只有防守方的面板 | ghidra 0x1EB4C fd2_animate_combat_panels_open；run 以 Unicorn 對原版第 1 章待命計時快照與重建版第 1 章待命快照執行規格的 3 個驅動呼叫：只畫 10 次，攻擊方的 x 是 -1；src src/include/anim.h:127 | 修改 | 原寫「`x` 寫成」沒有主詞，補明是攻擊方面板的 `x` |

## L15-15 1:5c0a8199e319

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本函式的每條指令與兩個方向都走到 | run 以 Unicorn 對原版第 1 章待命計時快照與重建版第 1 章待命快照執行規格的 3 個驅動呼叫：原版 0x1EB05-0x1EC29 沒有未執行的指令，也沒有只走一個方向的條件跳躍 | 修改 | 原文沒有寫，補上涵蓋範圍 |
| 兩個被呼叫的函式沒有走到的情形 | ghidra 0x1EC83, 0x1EC98, 0x1ECA2-0x1ECC6 fd2_compute_combat_panel_screen_pos；ghidra 0x1F113, 0x1F15B, 0x1F17A fd2_check_can_counter_attack；run 以 Unicorn 對原版第 1 章待命計時快照與重建版第 1 章待命快照執行規格的 3 個驅動呼叫並列出沒有執行的指令；run 讀原版第 1 章待命計時快照：三個單位的面向都是 0（向下） | 修改 | 原文沒有說明真實資料沒走到的路徑，補上 |

## L17-17 1:3c9b2d9f6c23

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 8 號與 10 號同樣是敵方 | run 讀原版第 1 章待命計時快照：兩者的 `team` 都是 0；src src/include/common.h:80 | 修改 | 原寫「同一隊」，寫明是敵方 |
| 30 章的視窗內都沒有相鄰的敵對單位 | run 讀原版 30 章的待命計時快照，逐對比較視窗內單位的座標與 `team`：相鄰的都是同一隊 | 保留 | |
| 都不讀 `team` | ghidra 0x1EB05-0x1EC29 fd2_animate_combat_panels_open；ghidra 0x1EC2A-0x1ECC6 fd2_compute_combat_panel_screen_pos；ghidra 0x1F0DC-0x1F182 fd2_check_can_counter_attack；ghidra 0x1B83D-0x1B8A5 fd2_find_equipped_item_by_kind；ghidra 0x1B722-0x1B74F fd2_get_inventory_slot_item_id；ghidra 0x4E56C-0x4E582 fd2_get_item_effect_entry；src src/include/common.h:671 | 修改 | 原文只列兩個函式；它們再呼叫的三個查詢函式也計入，一併確認 |

## L19-26 7:02f5661c481c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `delay` 以 INT 21h 忙等，不寫本函式讀的狀態 | ghidra 0x375B2 delay；ghidra 0x3DCCD-0x3DD07；repo tools/timing/spec.md | 保留 | |
| 繪製函式為什麼用替身；回傳值只交給還原與釋放 | ghidra 0x15F4C fd2_alloc_and_blit_indexed_sprite_chunk；ghidra 0x3D2A5-0x3D2C0 __MemAllocator；ghidra 0x1EB8C, 0x1EBBC, 0x1EBD7, 0x1EBF7, 0x1EC05, 0x1EC17 fd2_animate_combat_panels_open | 修改 | 原寫「屬於別的單位，並以 malloc 配置記憶體」，前半是工作流程的說法、後半沒說為什麼要換掉；改成配置的搜尋次數隨 heap 狀態而變 |
| 還原與釋放用替身 | ghidra 0x15E88, 0x15E94 fd2_cleanup_dialog_sprite_buffer；ghidra 0x1EBD8-0x1EC1D fd2_animate_combat_panels_open | 修改 | 原寫只有「成對、沒有回傳值」；補上測試緩衝區不是 heap 的區塊 |
| 指紋取兩個索引；兩邊的單位陣列與視窗原點相同 | repo tools/timing/snapshots.md；run 比較原版與重建版第 1 章待命快照：12 個單位的資料與視窗原點完全相同；run 以 Unicorn 對原版第 1 章待命計時快照與重建版第 1 章待命快照執行規格的 3 個驅動呼叫：兩邊的面板位置與繪製、等待、還原的順序相同 | 修改 | 補上查詢函式的路徑也由兩個索引決定 |

## L28-38 11:a6c11492064a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：快照、替身、三個驅動呼叫、指紋 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析，得到 3 個驅動呼叫；run 以 Unicorn 對原版第 1 章待命計時快照與重建版第 1 章待命快照執行規格的 3 個驅動呼叫：每個替身都被呼叫到 | 保留 | 與正文的兩張表相同 |
