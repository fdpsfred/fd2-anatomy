# fd2_open_tactical_overview_zoom

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002000a-00020018 | src/ui_menu/menufld.c:468-488 | 行為相同 | 編譯器序言：`PUSH 0x60`、`CALL __CHK`、保存 EBX／ESI／EDI／EBP、`SUB ESP,0x3C`。整個函式的配置：EBP 是 tile_pixels，EBX 是 x、frame 與半個地圖高，ESI 是 y 與 i，ECX 是半個地圖寬；框架 [ESP] team_colors、[ESP+0xC] tile、[ESP+0x14] saved_tile_gfx、[ESP+0x18] map_center_y、[ESP+0x1C] map_center_x、[ESP+0x20] zoom_step_range、[ESP+0x24] color_phase_step、[ESP+0x28] view_center_y、[ESP+0x2C] view_center_x、[ESP+0x30] last_tick、[ESP+0x34] tile_table、[ESP+0x38] color_phase。重建版同樣 292 條指令，有 8 處不同（`tools/compiler_id/fndiff.py`），都不改變行為：map_center_x 與 map_center_y 的堆疊槽對調（0x200C7、0x200DB、0x20167、0x20185、0x20326、0x20346），以及 0x20108 的圖塊庫指標載入早一條（在 0x20103 之前）。沒有參數，沒有回傳值 |
| 0002001b-00020029 | src/ui_menu/menufld.c:470-471 | 行為相同 | `MOV EBP,4` 是 tile_pixels 的初值（`TACTICAL_OVERVIEW_TILE_PIXELS`），在陣列之前；`MOV EDI,ESP`、`MOV ESI,0x5208A`、三條 MOVSD 把 12 byte 初值複製到框架，就是區域陣列 team_colors 的 0x20、0x50、0x48（隊伍 0、1、2，請求第 58 則）。重建版的 fixup 指向本模組的 `_DATA`，內容相同 |
| 0002002a-0002003a | src/ui_menu/menufld.c:474-476 | 行為相同 | 三個初值：zoom_step_range 0x280（`TACTICAL_OVERVIEW_ZOOM_STEP_RANGE`）、color_phase 7（`TACTICAL_OVERVIEW_COLOR_PHASE_MAX`）、color_phase_step −1 |
| 00020042-00020050 | src/ui_menu/menufld.c:489-490 | 行為相同 | 先把 [0x53A5D]（`data_fd2_battle_scene_tile_gfx_ptr`）存進框架，再呼叫 0x1399C（fd2_convert_battle_tiles_to_24px，沒有參數），回傳值寫回 [0x53A5D] |
| 00020055-00020063 | src/ui_menu/menufld.c:492-495 | 行為相同 | [0x53AC5]（`data_fd2_battle_map_height_tiles`）與 0x28 比較，有號 `JLE` 跳過：高度剛好 40 格時不換。超過時 tile_pixels 改 3、zoom_step_range 改 0x380 |
| 0002006b-0002008d | src/ui_menu/menufld.c:497-498 | 行為相同 | [0x53AA9]（視窗左上角 x）× 0xC00（`SCALED_BLIT_FP_TILE`，SHL 2、SUB、SHL 0xA）加 [0x51A87]（視窗寬 13 格）× 0x600（SHL 2、SUB、SHL 9），32 位元加法 |
| 00020091-000200b3 | src/ui_menu/menufld.c:499-500 | 行為相同 | 同上，[0x53AAD] 與 [0x51A8B]（視窗高 8 格），得 view_center_y |
| 000200b7-000200c7 | src/ui_menu/menufld.c:501 | 行為相同 | [0x53AC1]（地圖寬）× 0x600 存進 map_center_x；重建版存在 [ESP+0x18]，之後的讀取也都用這個槽 |
| 000200cb-000200db | src/ui_menu/menufld.c:502 | 行為相同 | [0x53AC5]（地圖高）× 0x600 存進 map_center_y；重建版存在 [ESP+0x1C] |
| 000200df-000200ec | src/ui_menu/menufld.c:504 | 行為相同 | `malloc(0x4000)`（`SCALED_TILE_TABLE_SIZE`，0x36D16），回傳值沒有檢查就存進 tile_table |
| 000200f0-000200f2 | src/ui_menu/menufld.c:505 | 行為相同 | y = 0，跳到 0x20137 的迴圈測試（可以 0 次） |
| 000200f4-00020100 | src/ui_menu/menufld.c:507 | 行為相同 | 由後往前推入 `&tile`（[ESP+0xC]）、y、x，呼叫 0x12E38（fd2_read_tile_attribute_at_pos），`ADD ESP,0xC`。callee 寫 8 byte，等於 `tile_info` 的大小 |
| 00020103-0002012b | src/ui_menu/menufld.c:508-511 | 行為相同 | `tile.tile_id` 以 MOVZX 讀 word，× 0x240（SHL 3、ADD、SHL 6）；圖塊庫指標加 6（`sizeof(tile_sheet_header)`）後加上乘積，寫進 `tile_table[y * 0x40 + x]`（每項 4 byte）。重建版先載入 [0x53A5D] 再 MOVZX，兩者之間沒有寫入，結果相同 |
| 0002012d-00020134 | src/ui_menu/menufld.c:506 | 行為相同 | x++，與 [0x53AC1] 有號 `JL`；每圈重新讀全域 |
| 00020136-00020141 | src/ui_menu/menufld.c:505-506 | 行為相同 | y++，與 [0x53AC5] 有號 `JGE` 離開；否則 x = 0，跳到內層的測試（可以 0 次） |
| 00020143-00020148 | src/ui_menu/menufld.c:516 | 行為相同 | frame = 1，跳到 0x201C2 的測試 |
| 0002014a-00020166 | src/ui_menu/menufld.c:520-521 | 行為相同 | 推入 tile_table（第 4 個參數）；第 3 個參數是 zoom_step_range × frame，有號 `IDIV` 除以 7，加 0x80（`SCALED_BLIT_FP_PIXEL`） |
| 00020167-00020184 | src/ui_menu/menufld.c:519 | 行為相同 | 第 2 個參數：(map_center_y − view_center_y) × (frame + 1)，有號除以 8（SAR 31、SHL 3、SBB、SAR 3，負數向 0 截斷），加 view_center_y。`INC EBX`（0x2016F）同時是 frame + 1 與迴圈的 frame++：步長在它之前算完，之後的第 1 個參數與迴圈測試都用加過的值，與 src/ 相同 |
| 00020185-000201a1 | src/ui_menu/menufld.c:518 | 行為相同 | 第 1 個參數：同一個算式的 x，乘的同樣是 frame + 1 |
| 000201a2-000201a7 | src/ui_menu/menufld.c:517 | 行為相同 | 呼叫 0x1F558（fd2_blit_scaled_tile_map_view），`ADD ESP,0x10`，沒有使用回傳值 |
| 000201aa-000201bf | src/ui_menu/menufld.c:522 | 行為相同 | `memmove(0xA0000, [0x53A49], 0xFA00)`：`SCREEN_BASE`、`data_fd2_graphics_work_area_ptr`、`SCREEN_SIZE`。畫格之間沒有等待 |
| 000201c2-000201c5 | src/ui_menu/menufld.c:516 | 行為相同 | frame 與 8 有號 `JL`：frame 1～7，共 7 格 |
| 000201c7-000201c7 | src/ui_menu/menufld.c:525 | 行為相同 | 呼叫 0x4E031（fd2_clear_keyboard_buffer） |
| 000201cc-000201d3 | src/ui_menu/menufld.c:526-529 | 行為相同 | 呼叫 0x10620（fd2_check_keyboard_buffer_nonempty），不為 0 就離開到 0x202E7 |
| 000201d9-000201ec | src/ui_menu/menufld.c:530-531 | 行為相同 | tick 只讀一次：[0x46C] 的 word 以 MOVSX 有號延伸，減 last_tick；差值有號 `JGE` 2（`TACTICAL_OVERVIEW_REPAINT_TICKS`）就重畫，否則 `TEST`／`JGE` 差值 ≥ 0 時回 0x201CC 等鍵，為負時重畫。第一次讀 last_tick 時它還沒有寫過，兩邊都是堆疊殘值 |
| 000201ee-000201f2 | src/ui_menu/menufld.c:534 | 行為相同 | i = 0，跳到 0x201F3；0x201F2 `INC ESI` 是 i++，三個 continue 與迴圈尾都到這裡 |
| 000201f3-0002021b | src/ui_menu/menufld.c:546,548,553,555 | 行為相同 | 半個地圖的寬（ECX）與高（EBX）：[0x53AC1]、[0x53AC5] 各乘 tile_pixels，有號除以 2（SAR 31、SUB、SAR 1）。src/ 寫在兩個呼叫的引數中，編譯器同樣提到迴圈測試之前、每圈算一次；沒有單位時也先算，供游標的呼叫使用 |
| 0002021d-00020223 | src/ui_menu/menufld.c:534 | 行為相同 | i 與 [0x53BEB]（`data_fd2_battle_runtime_char_count`）有號 `JGE` 離開到 0x20285，可以 0 次 |
| 00020225-0002023b | src/ui_menu/menufld.c:535-537 | 行為相同 | i × 0x50 加 [0x53A45]（`data_fd2_battle_runtime_char_array_ptr`）；`TEST byte [EAX+5],1`（`runtime_char.flags`、`CHARFLAG_DEAD`），不為 0 就 continue |
| 0002023d-00020244 | src/ui_menu/menufld.c:538-540 | 行為相同 | `runtime_char.form_id`（+7）零延伸，等於 0x79（`UNIT_SWAMP_MONSTER`）就 continue |
| 00020246-0002024d | src/ui_menu/menufld.c:541-543 | 行為相同 | `runtime_char.race_id`（+0x1F）零延伸，等於 0x0A（`RACE_DRAGON`）就 continue |
| 0002024f-0002025c | src/ui_menu/menufld.c:549 | 行為相同 | 推入 tile_pixels（第 4 個參數）；`runtime_char.team`（+6）零延伸當索引讀 [ESP+EDX*4+4]（已推入一個參數，即 `team_colors[team]`），加 color_phase 後推入 |
| 0002025d-00020269 | src/ui_menu/menufld.c:547-548 | 行為相同 | `runtime_char.pos_y`（+1）零延伸 × tile_pixels + 100（`SCREEN_HEIGHT / 2`）− EBX |
| 0002026a-00020277 | src/ui_menu/menufld.c:545-546 | 行為相同 | `runtime_char.pos_x`（+0）零延伸 × tile_pixels + 0xA0（`SCREEN_WIDTH / 2`）− ECX |
| 00020278-00020280 | src/ui_menu/menufld.c:544,550 | 行為相同 | 呼叫 0x1F6EF（fd2_fill_screen_rect_with_byte），`ADD ESP,0x10`，跳回 0x201F2。callee 畫 (第 4 個參數 − 1) 列、每列 (第 4 個參數 − 1) byte，標頭的說法依此 |
| 00020285-0002029b | src/ui_menu/menufld.c:554-556 | 行為相同 | 游標方塊的後三個參數：tile_pixels、color_phase + 0x18（`TACTICAL_OVERVIEW_CURSOR_COLOR_BASE`）、[0x53AB5]（`data_fd2_battle_cursor_world_y`）× tile_pixels + 100 − EBX |
| 0002029c-000202b1 | src/ui_menu/menufld.c:551-553 | 行為相同 | 第 1 個參數：[0x53AB1]（`data_fd2_battle_cursor_world_x`）× tile_pixels + 0xA0 − ECX；呼叫 0x1F6EF、`ADD ESP,0x10` |
| 000202b4-000202b8 | src/ui_menu/menufld.c:557 | 行為相同 | color_phase 加 color_phase_step，讀改寫同一個堆疊槽 |
| 000202bc-000202d2 | src/ui_menu/menufld.c:558-561 | 行為相同 | color_phase 有號小於 0（`JL`）或有號大於 7（`JLE` 跳過的反面）時，color_phase_step 變號（`NEG`）再加一次，所以相位在 0～7 之間來回 |
| 000202d6-000202e2 | src/ui_menu/menufld.c:562-564 | 行為相同 | 重新讀 [0x46C] 的 word，有號延伸後存進 last_tick，跳回 0x201CC |
| 000202e7-000202ff | src/ui_menu/menufld.c:566-568 | 行為相同 | [0x53A8E]（REGS 的 AH）寫 0x10（`BIOS_KBD_READ_EXTENDED_KEY`），以 0x53A8D 同時當輸入與輸出呼叫 int386（0x36D98），中斷號 0x16（`INT_BIOS_KEYBOARD`），`ADD ESP,0xC`；讀出的鍵不使用 |
| 00020302-00020307 | src/ui_menu/menufld.c:571 | 行為相同 | frame = 6，跳到 0x20384 的測試 |
| 00020309-00020325 | src/ui_menu/menufld.c:575-576 | 行為相同 | 與 0x2014A-0x20166 相同的第 4、第 3 個參數 |
| 00020326-00020345 | src/ui_menu/menufld.c:574 | 行為相同 | 與開場相同的 y 插值；迴圈往下數，frame + 1 以 `LEA ECX,[EBX+1]` 算進 ECX，不改 frame |
| 00020346-00020362 | src/ui_menu/menufld.c:573 | 行為相同 | x 插值，乘同一個 ECX |
| 00020363-00020368 | src/ui_menu/menufld.c:572 | 行為相同 | 呼叫 0x1F558，`ADD ESP,0x10` |
| 0002036b-00020380 | src/ui_menu/menufld.c:577 | 行為相同 | `memmove(0xA0000, [0x53A49], 0xFA00)`，同開場 |
| 00020383-00020386 | src/ui_menu/menufld.c:571 | 行為相同 | frame−−，`TEST`／有號 `JG`：frame 6～1，共 6 格 |
| 00020388-00020391 | src/ui_menu/menufld.c:580 | 行為相同 | 釋放 tile_table（free，0x37416） |
| 00020394-000203a6 | src/ui_menu/menufld.c:581-582 | 行為相同 | 釋放 [0x53A5D] 現在指的 24 像素圖塊庫，再把 saved_tile_gfx 寫回 [0x53A5D] |
| 000203ab-000203b2 | src/ui_menu/menufld.c:583 | 行為相同 | 呼叫 0x11CAC（fd2_composite_battle_frame），參數 0 |
| 000203b5-000203bc | src/ui_menu/menufld.c:584 | 行為相同 | 結尾：`ADD ESP,0x3C`、還原四個暫存器、`RET`（cdecl） |
