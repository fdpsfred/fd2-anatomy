# fd2_chapter_event_handler_3d__ch26_ward_recruit

判斷者：第 3 階段改寫者（第 36 張）

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000356b7-000356c2 | src/field/chevt2.c:642-646 | 行為相同 | `__CHK(0x30)` 與保存 EBX、ESI 是編譯器的序言；參數 `stepping_char_id` 由 [ESP+4] 讀（cdecl 單一參數），區域變數 `slot`、`join_anim`、`frame` 分別落在 EAX、ESI、EBX |
| 000356c3-000356cd | src/field/chevt2.c:648-650 | 行為相同 | 讀 [0x53AD5]（`data_fd2_field_map_tile_event_consumed_flags_ptr`）指向的緩衝區第 0xC byte，與 0 比較，不是 0 就跳到 0x3581F 的收尾直接返回；src 以 `uint8 *` 下標讀同一個 byte |
| 000356d3-000356f1 | src/field/chevt2.c:652-653 | 行為相同 | 參數 ×0x50（SHL 2、ADD、SHL 4）索引 [0x53A45]（`data_fd2_battle_runtime_char_array_ptr`），MOVZX 讀 +0x07 的 `form_id`，以 cdecl 傳給 0x1956B `fd2_dialog_open_speaker_portrait` 後 ADD ESP,4 |
| 000356f4-00035708 | src/field/chevt2.c:655-656 | 行為相同 | 推入 0xD0（`ITEM_CONTROL_CORE`）與參數，呼叫 0x31860 `fd2_find_inventory_slot_with_item`；回傳值與 −1（`INVENTORY_SLOT_NOT_FOUND`）比等不等，`int` 與 enum 常數的相等比較沒有號性問題；不等於時跳到 0x3574D |
| 0003570a-0003574c | src/field/chevt2.c:657-663 | 行為相同 | 找不到道具：`fd2_display_dialog_scene(data_fd2_current_chapter_text_ptr, 2, 0xA951F, 0x140, 0xCD, 0x4C, 0x4A, 0x13, 1)`（0xA951F = `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`），ADD ESP,0x24；接著 0x16559 `fd2_paint_portrait_to_dialog_area(0)`、0x16C57 `fd2_wait_for_input_dialog_with_blink(0)`、0x196CB `fd2_close_battle_dialog_with_slide_out()`，POP 後 RET；不寫旗標 |
| 0003574d-00035757 | src/field/chevt2.c:666 | 行為相同 | 推入 EAX（找到的背包格）與參數，呼叫 0x1B8E7 `fd2_remove_inventory_slot_at`，ADD ESP,8 |
| 0003575a-0003578b | src/field/chevt2.c:667-671 | 行為相同 | 顯示第 3 頁，參數與找不到時相同；這條路徑不呼叫 `fd2_paint_portrait_to_dialog_area`，直接 `fd2_wait_for_input_dialog_with_blink(0)` 與 `fd2_close_battle_dialog_with_slide_out()` |
| 00035790-000357a5 | src/field/chevt2.c:673-675 | 行為相同 | `fd2_load_dat_resource(0x51A4D = data_fd2_string_resource_filename_fdother_dat, 0, 0x2D = FDOTHER_WARD_JOIN_ANIM)`，結果存 ESI；EBX 清 0 後跳到迴圈條件 |
| 000357a7-000357cb | src/field/chevt2.c:675-679 | 行為相同 | 迴圈本體：0x2935B `fd2_blit_indexed_sprite(ESI, EBX, 0xABCE4, 0x140, −1)`（0xABCE4 = `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 0x24, 0x97)`，−1 = `RLE_PALETTE_OP_PASSTHROUGH`），ADD ESP,0x14；0x17AA9 `fd2_wait_n_bios_ticks(2)`；INC EBX 後以有號 JL 與 0x3B 比較，`int frame` 的 `<` 同樣是有號比較；先判斷再執行，次數 0x3B |
| 000357cd-000357d3 | src/field/chevt2.c:680 | 行為相同 | 0x37416 `free(ESI)` |
| 000357d6-000357df | src/field/chevt2.c:682-683 | 行為相同 | 重讀 [0x53AD5]，第 0xC byte 寫 1；呼叫 0x12263 `fd2_tick_tile_event_animations` |
| 000357e4-000357f5 | src/field/chevt2.c:684-685 | 行為相同 | 0x10B4E `fd2_load_chapter_portraits_and_dump_tmp(1)`、0x112A5 `fd2_init_runtime_char_from_base_growth(0x1F = CHAR_WARD)`，各自 ADD ESP,4 |
| 000357f8-00035821 | src/field/chevt2.c:686-688 | 行為相同 | 顯示第 4 頁，起點 0xA0000（`SCREEN_BASE`），其餘參數同前；0x3581F 的 POP ESI、POP EBX、RET 也是 0x356CD 已觸發時的出口 |
