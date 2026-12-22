# fd2_composite_battle_tile_map

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011eee-00011efc | src/gfx/rndscene.c:1402-1413 | 行為相同 | 原版 `PUSH 0x34`／`CALL __CHK`，保存 EBX／ESI／EDI／EBP，`SUB ESP,0x8` 配置兩個區域變數（[ESP] 列索引、[ESP+4] 換色表位址）；重建版的探測數值、保存的暫存器與框架都相同。六個參數走堆疊、由呼叫者清除，與 `watcom_abi.md` 的 `-3s` 相符，原型沒有改。整個函式兩邊都是 221 條指令，只有 0x1205C-0x12073 的暫存器配置與其中一條指令的編碼不同（見該段）。 |
| 00011eff-00011f0d | src/gfx/rndscene.c:1418 | 行為相同 | 原版以 `MOVSX` 讀 0x46C 的 word，與 `data_fd2_graphics_battle_compose_flip_tick_latch`（0x53A00，int32）做相等比較；src/ 的 `(int16)BIOS_TICK_WORD` 有號延伸後比較。相等時跳過翻轉。 |
| 00011f0f-00011f1e | src/gfx/rndscene.c:1419-1421 | 原本不同、已由行為修正 commit「fix: fd2_composite_battle_tile_map 每次使用 tick 都重新讀取」修正 | 原版 `XOR byte ptr [0x53A40],1` 後在 0x11F1B 重讀 tick 再寫入 latch；修正前 src/ 沿用 0x11F04 讀到的值。修正後兩次各自讀取。旗標只取 0 或 1，只改低 byte 與改整個 dword 結果相同，重建版也是同一條 byte 指令。 |
| 00011f23-00011f4e | src/gfx/rndscene.c:1423-1427 | 行為相同 | 原版把 `data_fd2_chapter_current_chapter_id`（0x53C03）依序與 9、0x18、0x19、0x1C、0x1D 做相等比較，任一相等進入動畫背景分支；src/ 是 `CH10`、`CH25`、`CH26`、`CH29`、`CH30`，值與順序相同。 |
| 00011f54-00011f62 | src/gfx/rndscene.c:1429 | 行為相同 | 再讀一次 tick（`MOVSX`），與 `data_fd2_battle_bg_anim_last_advance_tick`（0x539F8）相等就不重建背景。 |
| 00011f64-00011f7b | src/gfx/rndscene.c:1430-1433 | 行為相同 | 參數由右到左推入 `data_fd2_graphics_bg_animation_frame_idx`（0x539FC）、`data_fd2_graphics_animated_bg_buffer_ptr`（0x53B03）、`data_fd2_graphics_static_bg_buffer_ptr`（0x53AFF），呼叫 `fd2_blit_buffer_with_per_row_offset`（0x4EB90），`ADD ESP,0xc` 清除；沒有使用回傳值。 |
| 00011f7e-00011f86 | src/gfx/rndscene.c:1434 | 原本不同、已由行為修正 commit「fix: fd2_composite_battle_tile_map 每次使用 tick 都重新讀取」修正 | 原版在 0x11F76 的呼叫返回後重讀 tick 才寫入 0x539F8；修正前 src/ 寫入呼叫前讀到的值。 |
| 00011f8b-00011f9a | src/gfx/rndscene.c:1435-1440 | 行為相同 | 索引加 1，等於 0x10 時歸 0；src/ 的上限是 `sizeof(data_fd2_graphics_shimmer_offset_table_16b)`（16），相等比較。 |
| 00011fa4-00011fd9 | src/gfx/rndscene.c:1441-1447 | 行為相同 | `fd2_blit_rectangle` 的參數：列數 0xC0、每列 0x138 byte、來源列距 0x140（`SCREEN_PITCH`）、來源 [0x53B03]、目的列距是第 2 個參數、目的是第 1 個參數加 0x53AED、0x53AF5 與 0x53AF1 × 0x1C8。列位移固定乘 `WORK_AREA_PITCH`，不用目的列距參數，兩邊相同。加法是 32 位元迴繞，次序不影響值。最後的相加與呼叫在 0x120FB 的共用尾段。 |
| 00011fde-00012000 | src/gfx/rndscene.c:1448-1451 | 行為相同 | 依序與 0x11、0x15、0x16、0x1B 做相等比較（`CH18`、`CH22`、`CH23`、`CH28`），都不相等時跳到 0x12096。 |
| 00012006-0001201f | src/gfx/rndscene.c:1455-1460 | 行為相同 | 章節是 0x11 或 0x1B 時 EBX = 0x1CE（`PARALLAX_BG_WIDTH_CH18_CH28`），否則 0x198（`PARALLAX_BG_WIDTH_CH22_CH23`）。 |
| 00012024-00012049 | src/gfx/rndscene.c:1466-1467, 1470 | 行為相同 | 推入列數 0xC0、每列 0x138 byte 與來源列距 EBX；來源位址的前三項是 [0x53AFF]、第 5 個參數 × 3（`SHL 2` 減自己）、第 6 個參數 × EBX × 2（`IMUL`、`ADD EAX,EAX`），都只取低 32 bit。 |
| 0001204b-0001205a | src/gfx/rndscene.c:1467-1468 | 行為相同 | 加上前三項的和；`data_fd2_battle_walk_anim_x_scroll_offset`（0x53B07，int32）除以 2，`SAR 31`／`SUB`／`SAR 1` 是向零捨入的有號除法，負的捲動量（往左走）與 src/ 的 `/ 2` 相同。 |
| 0001205c-00012073 | src/gfx/rndscene.c:1466-1469 | 行為相同 | `data_fd2_battle_walk_anim_y_scroll_rows`（0x53B0B，int32）以 `SAR 31`／`IDIV` 除以 3（有號、向零捨入）後乘 EBX 加進來源位址。原版以 `LEA EDI,[ESI+EAX]` 把前面的和換到 EDI、除數 3 放 ESI；重建版以 `ADD ESI,EAX` 把和留在 ESI、除數放 EDI，之後的 `IDIV`、`ADD` 跟著換暫存器，指令數相同，兩個暫存器之後都不再使用這些值。試過約三十種寫法（各項的次序與括號、指標或整數運算、`bg_stride` 有號或無號）都不能換成原版的配置。 |
| 00012075-00012094 | src/gfx/rndscene.c:1461-1465 | 行為相同 | 推入來源位址與目的列距；目的位址的三項與 0x11FBD-0x11FCF 相同，這裡先把第 1 個參數、0x53AED、0x53AF5 加在 EAX，列位移算在 EDX。src/ 把列位移寫在左邊、其餘括起來寫在右邊，產生同樣的指令。 |
| 00012096-0001209d | src/gfx/rndscene.c:1471 | 行為相同 | 與 0x17（`CH24`）比較，不相等時跳過背景、直接到 0x12106 畫圖塊。 |
| 0001209f-000120b6 | src/gfx/rndscene.c:1473-1474 | 行為相同 | 讀 tick 與 0x539F8 相等就跳過；否則以 0（`TEXT_SCROLL_RUN_PENDING`）呼叫 `fd2_scroll_text_screen_up_by_lines`（0x24D22），`ADD ESP,4` 清除。 |
| 000120b9-000120c1 | src/gfx/rndscene.c:1475-1476 | 原本不同、已由行為修正 commit「fix: fd2_composite_battle_tile_map 每次使用 tick 都重新讀取」修正 | 原版在 0x120B1 的呼叫返回後重讀 tick 才寫入 0x539F8；修正前 src/ 寫入呼叫前讀到的值。 |
| 000120c6-000120f1 | src/gfx/rndscene.c:1477-1483 | 行為相同 | 參數同 0x11FA4 一段，來源是 [0x53AFF]、來源列距是 0x138（`BATTLE_VIEW_PITCH`）。 |
| 000120fb-00012103 | src/gfx/rndscene.c:1441-1484 | 行為相同 | 三個背景分支共用的尾段：目的位址的最後一次相加、推入、呼叫 `fd2_blit_rectangle`（0x11EB0）、`ADD ESP,0x18`。src/ 在每個分支各寫一次呼叫，編譯器合併成同樣的尾段。 |
| 00012106-0001210d | src/gfx/rndscene.c:1486 | 行為相同 | `data_fd2_graphics_forced_tile_anim_frame`（0x51A93）與 −1 做相等比較；全域是 uint32，常數轉成 `(uint32)` 後是 0xFFFFFFFF。 |
| 0001210f-00012120 | src/gfx/rndscene.c:1488-1489 | 行為相同 | 讀 tick 減去 `data_fd2_battle_tile_anim_last_advance_tick`（0x539F4，int32），差大於 2 就推進，`JG` 是有號比較；src/ 兩個運算元都是有號 32 位元。 |
| 00012122-00012130 | src/gfx/rndscene.c:1490 | 原本不同、已由行為修正 commit「fix: fd2_composite_battle_tile_map 每次使用 tick 都重新讀取」修正 | 原版重讀 tick，有號小於 0x539F4 時也推進（`JGE` 跳過）；修正前 src/ 沿用 0x12114 讀到的值。兩個條件的求值次序相同，第一個成立時不做第二次讀取。 |
| 00012132-00012141 | src/gfx/rndscene.c:1491-1495 | 行為相同 | `data_fd2_battle_tile_map_anim_frame_counter`（0x53C1F）加 1，等於 0x14（查詢表的項數 20）時歸 0。 |
| 0001214b-00012158 | src/gfx/rndscene.c:1496-1497 | 原本不同、已由行為修正 commit「fix: fd2_composite_battle_tile_map 每次使用 tick 都重新讀取」修正 | 原版推進後第三次讀取 tick 寫入 0x539F4；修正前 src/ 寫入開頭讀到的值。 |
| 0001215a-0001215f | src/gfx/rndscene.c:1498-1501 | 行為相同 | 有指定畫格時把 0x51A93 的值原樣寫進 0x53C1F，不檢查範圍。0x51A93 沒有人寫入，這一段走不到。 |
| 00012164-0001217c | src/gfx/rndscene.c:1503-1507 | 行為相同 | 以 0x53C1F 的 dword 索引 `data_fd2_graphics_tile_anim_palette_phase_lookup`（0x51A97，`MOVZX` byte），讀 `data_fd2_tile_anim_table_base`（0x53A6D）+ 6 + 相位 × 4 的 32 位元位移，加回起點，存進 [ESP+4]。 |
| 00012180-00012193 | src/gfx/rndscene.c:1509, 1549-1550 | 行為相同 | 列索引從 0 起，每列結束加 1，與第 4 個參數有號比較（`JGE` 離開）：0 或負的列數一列都不畫。離開時跳到 0x10B46 的共用結尾（`ADD ESP,8`、`POP`、`RET`）；沒有回傳值。 |
| 00012199-000121b3 | src/gfx/rndscene.c:1510-1515 | 行為相同 | 格位址 = [0x53A51] +（(列 + 第 6 個參數) × [0x53AC1] + 第 5 個參數）× 4 + 4；`battle_tile` 每筆 4 byte、`tiles` 在 +4。乘加取低 32 bit，號性不影響。不檢查地圖邊界，兩邊相同。 |
| 000121b6-000121c5 | src/gfx/rndscene.c:1516-1517 | 行為相同 | 每列第 0 欄的目的位址 = 第 1 個參數 + 列 × 第 2 個參數 × 24（`TILE_SIZE`）。src/ 分成兩個敘述，編譯器把起點放進 EDI、乘積算在 EAX，與原版相同。 |
| 000121c7-000121c9 | src/gfx/rndscene.c:1519 | 行為相同 | 欄索引歸 0，跳到 0x1222F 的測試。 |
| 000121cb-000121dd | src/gfx/rndscene.c:1528-1530 | 行為相同 | 位元 0x08 不成立時測 0x10（`TILE_ATTR_ANIM_AMBIENT`）：圖塊編號加上 `data_fd2_graphics_chapter_ambient_palette_anim_idx`（0x53C0B，int32）的一半，`SAR 31`／`SUB`／`SAR 1` 是向零捨入的有號除法。相加在 0x1225F 的共用指令。 |
| 000121e2-000121e6 | src/gfx/rndscene.c:1531-1534 | 行為相同 | 前兩個位元都不成立時測 0x04（`TILE_ATTR_ANIM_STEP_1`）：圖塊編號加上 0x53A40 的旗標。 |
| 000121ec-000121f8 | src/gfx/rndscene.c:1536-1538 | 行為相同 | 讀 `data_fd2_battle_scene_tile_gfx_ptr`（0x53A5D）+ 6（`sizeof(tile_sheet_header)`）+ 編號 × 4 的 32 位元位移，加回起點得圖塊影像位址。 |
| 000121fa-00012204 | src/gfx/rndscene.c:1540 | 行為相同 | 格 +3 byte 以 `MOVZX` 讀出與 0xFF 比較；src/ 比較 `uint8` 欄位 `range_mark` 與 `BATTLE_TILE_NOT_IN_RANGE`（0xFF），不經過有號數。 |
| 00012206-00012214 | src/gfx/rndscene.c:1541 | 行為相同 | 相等時以（影像, 目的, 第 2 個參數）呼叫 `fd2_tile_blit_24x24_passthrough`（0x4DEDA），`ADD ESP,0xc`。 |
| 00012216-00012225 | src/gfx/rndscene.c:1542-1544 | 行為相同 | 否則多推入 [ESP+4] 的換色表位址，呼叫 `fd2_tile_blit_24x24_remap`（0x4DCC6），`ADD ESP,0x10`。header 以 `modify [eax ebx ecx edx]` 宣告這兩個手寫組語函式，兩邊跨越呼叫留用的都只有 ESI、EDI、EBP。 |
| 00012228-00012233 | src/gfx/rndscene.c:1519, 1546-1548 | 行為相同 | 格指標加 4、目的位址加 0x18、欄索引加 1，再與第 3 個參數有號比較（`JGE` 到下一列）：0 或負的欄數一欄都不畫。 |
| 00012239-0001223f | src/gfx/rndscene.c:1520 | 行為相同 | 讀格 +0 word、`AND AH,0x3`、`MOVZX` 成 32 位元，等於 `tile_word & 0x3FF`；src/ 的 `(uint16)` 轉型讓遮罩在 16 位元上做。`tile_id` 是 int32，值在 0～0x3FF，之後的加數最大 2，不會是負數。 |
| 00012242-00012252 | src/gfx/rndscene.c:1522-1526 | 行為相同 | 以編號 × 4 讀 `data_fd2_tile_attribute_flags_buffer_ptr`（0x53A69）每筆 +0 的 byte（`flags`），先測 0x08（`TILE_ATTR_ANIM_STEP_2`）。src/ 在三個條件各寫一次同一個讀取，中間沒有寫入，編譯器合併成一次讀取，後兩個測試沿用 AL，與原版相同。 |
| 00012258-00012261 | src/gfx/rndscene.c:1527 | 行為相同 | 成立時圖塊編號加上旗標的 2 倍（`ADD EAX,EAX`）；0x1225F 的相加與 0x121DD 共用，跳回 0x121EC。 |
