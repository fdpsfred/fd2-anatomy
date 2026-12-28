# tests/timing/animate_party_addition_with_appear_effect.md

判斷者：agent
commit：b08da3283

## L3-3 1:28b84fb67516

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/anim/aniui.c`，原版 0x32999，列為時序敏感 | src src/anim/aniui.c:647-760 fd2_animate_party_addition_with_appear_effect；ghidra 0x32999 fd2_animate_party_addition_with_appear_effect；repo rebuild_info/records/functions/fd2_animate_party_addition_with_appear_effect.md | 保留 | |
| 12 個畫格，每格還原工作區、畫閃光精靈、拷視窗、等 1 個 tick | ghidra 0x32BB5-0x32C02, 0x32A17-0x32AEB, 0x32BA2-0x32BB1 fd2_animate_party_addition_with_appear_effect | 保留 | |
| 第 6、7、8 畫格重畫場景並存回備份 | ghidra 0x32AEE-0x32B9F, 0x32C07-0x32CE8 fd2_animate_party_addition_with_appear_effect | 修改 | 補上「從 0 起算」：asm 的畫格計數由 0 開始，原來看不出是哪一種數法 |

## L5-5 1:8f198c3c0462

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 待命快照有 12 個單位，9 號已死亡 | run 讀原版第 1 章待命快照的單位陣列：人數 12，只有索引 9 的 `flags` 是 1；ghidra 0x32B29 fd2_animate_party_addition_with_appear_effect | 修改 | 原寫「第 9 個」，容易讀成第 9 名（索引 8）；全文改以索引稱為 0 號～11 號 |
| 先寫較小的人數，替身再寫回 12；新單位是寫入值到 11 號 | ghidra 0x329F8, 0x32A02, 0x32C00, 0x32A18 fd2_animate_party_addition_with_appear_effect；repo tests/timing/animate_party_addition_with_appear_effect.md | 保留 | |
| 11 號的欄座標由替身改成 0x0E | repo tests/timing/animate_party_addition_with_appear_effect.md；run 讀原版第 1 章待命快照的單位陣列：11 號原來在 (5, 19)，單位大小 0x50，0x370 = 11 × 0x50 | 修改 | 補上原來的值 5 |
| 視窗寬 13 格；快照中欄座標都在 11 以下，不改就沒有單位在右邊界之外 | ghidra 0x51A87 data_fd2_battle_view_window_width_tiles；ghidra 0x32A47-0x32A54 fd2_animate_party_addition_with_appear_effect；run 讀原版第 1 章待命快照的單位陣列：最大的欄座標是 3 號的 11 | 修改 | 只改語句，寫明「不改的話」 |

## L7-7 1:33ff638b6e1d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 8 個新單位的座標 | run 讀原版第 1 章待命快照的單位陣列：4～11 號依序是 (1,4)、(2,2)、(4,2)、(6,1)、(3,18)、(4,23)、(2,18)、(5,19)，11 號的欄由替身改成 14 | 修改 | 數值不變，欄名由「索引」改成「單位編號」，與全文的稱法一致 |

## L9-18 10:17e9ce7ef52d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各驅動呼叫的原有人數與視窗原點 | repo tests/timing/animate_party_addition_with_appear_effect.md | 保留 | 逐行對照規格區塊的 `set`，沒有重寫的值延續前一次 |
| 呼叫 0～6 涵蓋的邊界 | ghidra 0x32A3D-0x32A6C fd2_animate_party_addition_with_appear_effect；ghidra 0x51A8B data_fd2_battle_view_window_height_tiles；run 以 Unicorn 對原版第 1 章待命快照逐次執行規格的八個驅動呼叫：每個畫格畫出的閃光精靈依序是 3、4、3、3、2、2、3、1 個，與表中各邊界的結果相同 | 修改 | 單位改以編號稱呼（例如「第 11 個」改成「11 號」、「前 4 個」改成「4～7 號」）；邊界與位址不變 |
| 呼叫 7：9 號由原有單位的迴圈跳過 | ghidra 0x32B29-0x32B2E, 0x32C53-0x32C58 fd2_animate_party_addition_with_appear_effect | 修改 | 同上，只改稱呼 |

## L20-20 1:9c6ab3ba340b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其餘 7 次由新單位的迴圈跳過 9 號；閃光精靈不看死亡位元 | ghidra 0x32B65-0x32B6A, 0x32C8F-0x32C94, 0x32A24-0x32AB5 fd2_animate_party_addition_with_appear_effect | 保留 | |
| 八次呼叫走過本函式的每條指令與每個條件跳躍的兩個方向 | run 以 Unicorn 對原版第 1 章待命快照逐次執行規格的八個驅動呼叫：0x32999-0x32D17 沒有未執行的指令，也沒有只走一個方向的條件跳躍 | 修改 | 新增；讓讀者知道沒有未涵蓋的路徑 |

## L22-30 9:806069524947

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_wait_n_bios_ticks` 是 `marker`，模擬器中 tick 不會動 | ghidra 0x17AA9 fd2_wait_n_bios_ticks；repo tools/timing/spec.md | 保留 | |
| `fd2_load_dat_resource` 回傳緩衝區 0；閃光精靈表是 FDOTHER.DAT 第 9 筆；音效庫只傳給播放函式與 `free` | ghidra 0x329AA-0x329CF, 0x32BCB, 0x32BEE-0x32BFD, 0x32D05 fd2_animate_party_addition_with_appear_effect；src src/rsrc/rsrc.c:33-69 fd2_load_dat_resource；data FDOTHER.DAT[9] | 保留 | 第 9 筆有 12 格，每格開頭是寬與高 |
| `fd2_play_sfx_with_handle` 進入 AIL，沒有回傳值 | src src/audio/audio.c:181-207 fd2_play_sfx_with_handle；ghidra 0x32BCF-0x32BD7 fd2_animate_party_addition_with_appear_effect | 修改 | 原寫「不寫本函式讀的狀態」，改成「不寫會影響本函式路徑的狀態」，與下面繪圖函式的說法一致 |
| `malloc` 配置工作區備份；heap 不夠時以 INT 31h 要記憶體 | ghidra 0x329D3-0x329E0 fd2_animate_party_addition_with_appear_effect；ghidra 0x3D51E-0x3D530, 0x3D574-0x3D57E；ghidra 0x3D465；run 走訪原版第 1 章待命快照的 heap：最大的空閒區塊是 0x15EC4 bytes，0x52832 的值是 1，走 INT 31h 的一邊；repo tools/timing/CallCount.java | 修改 | 原來只說「heap 不夠時」；查證這張快照確實不夠，補上大小與 INT 31h 的位址 |
| 測試緩衝區在工作區之後，`memmove` 在兩邊走同一條路徑 | ghidra 0x373D2-0x373DD memmove；repo tests/timing/animate_party_addition_with_appear_effect.md | 修改 | 原寫位址不影響路徑；來源在目的之前時 `memmove` 多執行 3 條指令 |
| 備份的位址不影響路徑 | ghidra 0x373D2-0x373DD memmove；run 以 Unicorn 對原版第 1 章待命快照逐次執行規格的八個驅動呼叫：備份與工作區不重疊，都走往前複製的一邊 | 保留 | |
| `free` 釋放三個緩衝區 | ghidra 0x32CED-0x32D08 fd2_animate_party_addition_with_appear_effect | 保留 | |
| `fd2_place_spawn_group_and_dump_tmp` 讀寫檔案 | src src/rsrc/rsrc.c:482-523 fd2_place_spawn_group_and_dump_tmp | 修改 | 只把「第 11 個單位」改成「11 號單位」 |
| 四個繪圖函式的工作量隨 tick 與動畫相位改變，沒有回傳值 | src src/gfx/rndscene.c:265-357 fd2_paint_char_sprite_at_world_pos；src src/gfx/rndscene.c:1392-1540 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:221-235 fd2_composite_all_chars_overlay；src src/gfx/rndscene.c:379-419 fd2_redraw_terrain_tiles_under_chars；ghidra 0x12B61 fd2_blit_animated_tile_at_pos | 修改 | 原寫「不寫本函式讀的狀態」不正確：它們會改寫工作區，而本函式會讀工作區來複製；工作區的內容不影響路徑，所以改成「不寫會影響本函式路徑的狀態」 |
| 四個函式各有計數規格 | repo tests/timing/paint_char_sprite_at_world_pos.md；repo tests/timing/composite_battle_tile_map.md；repo tests/timing/composite_all_chars_overlay.md；repo tests/timing/redraw_terrain_tiles_under_chars.md | 保留 | |

## L32-32 1:b8f02b099236

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個函式照常執行並計入 | ghidra 0x32BE6, 0x32AB5, 0x32AE6, 0x32BA2 fd2_animate_party_addition_with_appear_effect；run 以 Unicorn 對原版第 1 章待命快照逐次執行規格的八個驅動呼叫：四個函式都執行到；repo tests/timing/animate_party_addition_with_appear_effect.md | 保留 | 規格沒有把它們列為替身 |

## L34-36 3:9c0fb10573d3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原有人數分開兩段迴圈 | ghidra 0x32B15, 0x32B4D, 0x32C3F, 0x32C77 fd2_animate_party_addition_with_appear_effect | 保留 | |
| 視窗原點決定哪些新單位畫閃光精靈 | ghidra 0x32A3D-0x32A6C fd2_animate_party_addition_with_appear_effect | 保留 | |
| 單位資料兩邊相同 | run 比較原版與重建版第 1 章待命快照：12 個單位的 0x3C0 bytes 完全相同 | 保留 | 重建版的快照取自 func_io 與 emu 兩個工具各自拍的一份 |
| 參數只轉傳給替身 | ghidra 0x329FE-0x32A07 fd2_animate_party_addition_with_appear_effect | 保留 | |

## L38-79 42:52486cfc5173

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 起始快照、資源與八組 `set`／`call` | repo tools/timing/spec.md；data FDOTHER.DAT[9]；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析，得到 8 個驅動呼叫 | 保留 | 與正文的表逐列相同 |
| `marker`、`stub` 與它們的效果 | repo tools/timing/spec.md；ghidra 0x329B3, 0x329D8, 0x32A02, 0x32B31, 0x32B86, 0x32BA9, 0x32BCF, 0x32C32, 0x32CE3 fd2_animate_party_addition_with_appear_effect；run 以 Unicorn 對原版第 1 章待命快照逐次執行規格的八個驅動呼叫：每個替身都被呼叫到 | 保留 | |
| 追蹤的函式與指紋項 | repo tools/timing/spec.md；ghidra 0x53BEB data_fd2_battle_runtime_char_count；ghidra 0x53AA9 data_fd2_battle_view_window_origin_x；ghidra 0x53AAD data_fd2_battle_view_window_origin_y | 保留 | 與正文的指紋表相同 |
