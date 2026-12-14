# fd2_chapter_event_handler_4c__ch29_major_cinematic

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035d60-00035d6b | src/field/chevt2.c:1288-1292 | 行為相同 | 編譯器序言 `PUSH 0x30`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存本體當暫存用的 EBX，`SUB ESP,0x4` 配置 1 byte 區域變數 `page` 所在的堆疊槽（入口 −8）。本體不讀入口 ESP+4 的參數，與 `(void)event_arg` 相同；參數是事件處理表 0x51B91 第 0x4C 項的單一 dword cdecl 參數，由呼叫端清除，兩個 `RET` 都不帶位元組數，與 `void (uint32)` 的 cdecl 宣告相同 |
| 00035d6e-00035d7b | src/field/chevt2.c:1294 | 行為相同 | `MOV EBX,[0x53AD5]` 讀指標全域 `data_fd2_field_map_tile_event_consumed_flags_ptr`（`uint8 *`），`MOVZX EBX,byte ptr [EBX+0x11]` 零擴展讀第 0x11 項，`CMP EBX,0x4`／`JZ 0x35DA5`：等於 4 跳到主鏡頭，不等於 4 落入預備路徑，與 `[0x11] != 4` 的 if 區塊寫在前面、主鏡頭在後相同；相等比較沒有號性問題，0～0xFF 的每個值都只有 4 進主鏡頭 |
| 00035d7d-00035d84 | src/field/chevt2.c:1295 | 行為相同 | `PUSH 0x1`、`CALL 0x13512`（`fd2_mark_char_acted_this_turn`）、`ADD ESP,0x4`：以固定的 `runtime_char` 索引 1 呼叫，單一參數 cdecl 由呼叫端清除，對應 `fd2_mark_char_acted_this_turn(1)`；不是當前行動角色 |
| 00035d87-00035d8d | src/field/chevt2.c:1296 | 行為相同 | 呼叫後 `MOV EBX,[0x53AD5]` 重新讀指標（src/ 每次經指標全域存取，同樣重讀），`INC byte ptr [EBX+0x11]` 以 byte 讀改寫第 0x11 項，與 `uint8` 元素的 `++`（0xFF 回繞為 0）相同 |
| 00035d90-00035d9d | src/field/chevt2.c:1297-1298 | 行為相同 | `MOV AL,[0x53BEF]` 讀 `data_fd2_battle_turn_counter` 的低 byte，`INC AL` 以 8 位元加 1，`MOV EBX,[0x53A55]` 讀 `data_fd2_tile_event_data_table_ptr`，`MOV byte ptr [EBX+0x6],AL` 寫 +6 = `turn_events` 的 +3 加 1×3，即 `turn_events[1].turn`；`(uint8)(counter + 1)` 取低 byte 與先截再加的 8 位元結果相同 |
| 00035da0-00035da4 | src/field/chevt2.c:1299 | 行為相同 | `ADD ESP,0x4` 釋放區域變數槽、`POP EBX`、`RET`，對應預備路徑的 `return` |
| 00035da5-00035dc9 | src/field/chevt2.c:1302-1303 | 行為相同 | 依 cdecl 由右到左推入 9 個參數：1（眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、段落 2、`PUSH dword ptr [0x53A79]`（`data_fd2_current_chapter_text_ptr` 的值，src/ 轉成 `uint32`），`CALL 0x15F84`（`fd2_display_dialog_scene`）、`ADD ESP,0x24` 清除 9 個 dword；回傳值不使用 |
| 00035dcc-00035dd3 | src/field/chevt2.c:1304 | 行為相同 | `PUSH 0x1`、`CALL 0x10B4E`（`fd2_load_chapter_portraits_and_dump_tmp`）、`ADD ESP,0x4`：出場群組 1，對應 `fd2_load_chapter_portraits_and_dump_tmp(1)` |
| 00035dd6-00035de3 | src/field/chevt2.c:1307-1308 | 行為相同 | `MOV AL,[0x53BEB]` 讀 `data_fd2_battle_runtime_char_count` 的低 byte，`SUB AL,0x3` 以 8 位元減 3，`MOV EBX,[0x53AD5]` 重讀指標，`MOV byte ptr [EBX+0x15],AL` 寫第 0x15 項；`(uint8)(count - 3)` 的低 byte 與 8 位元減法相同（含 count 低 byte 小於 3 時的回繞）。讀 count 在呼叫 `fd2_load_chapter_portraits_and_dump_tmp` 之後，與 src/ 的順序相同 |
| 00035de6-00035df1 | src/field/chevt2.c:1309-1310 | 行為相同 | `MOV EBX,[0x53A55]`、`MOV AL,[0x53BEF]`（回合計數低 byte，不加 1）、`MOV byte ptr [EBX+0x9],AL` 寫 +9 = +3 加 2×3，即 `turn_events[2].turn`，對應 `(uint8)data_fd2_battle_turn_counter` |
| 00035df4-00035e15 | src/field/chevt2.c:1312-1315 | 行為相同 | `CALL 0x35E5A`（`fd2_animate_palette_flash_pulse_white`，無參數）、`PUSH 0x190`、`CALL 0x375B2`（CRT `delay`）、`ADD ESP,0x4`，重複兩次，對應兩組 flash 加 `delay(400)` |
| 00035e18-00035e1c | src/field/chevt2.c:1317-1318 | 行為相同 | `MOV byte ptr [ESP],0x3` 把 `page` 設為 3，`JMP 0x35E4C` 先跳到條件檢查：`for` 的初值與先測條件 |
| 00035e1e-00035e46 | src/field/chevt2.c:1319-1324 | 行為相同 | `CALL 0x35E5A` 後依 cdecl 推入 1、0x13、0x4A、0x4C、0xCD、0x140、0xA0000（與上一次對話相同的常數），`PUSH EBX`（條件檢查時零擴展的 `page`，呼叫 flash 後 EBX 由 callee 保存），`PUSH dword ptr [0x53A79]`，`CALL 0x15F84`、`ADD ESP,0x24`；對應迴圈本體的 flash 與 `fd2_display_dialog_scene(..., (int)page, ...)`，`(int)page` 讓重建版同樣把條件檢查的零擴展值留在 EBX 直接推入、`page` 留在堆疊槽（不加轉型時 `page` 放 BL、呼叫前再 `MOVZX` 一次，行為相同但指令不同） |
| 00035e49-00035e53 | src/field/chevt2.c:1318 | 行為相同 | `INC byte ptr [ESP]` 以 8 位元遞增 `page`，`MOVZX EBX,byte ptr [ESP]`、`CMP EBX,0x6`、`JLE 0x35E1E`：零擴展後有號比較，值域 3～7 有號無號相同；`page <= 6` 編出同一個 `CMP 6`／`JLE`（`page < 7` 會編成 `CMP 7`／`JL`）。迴圈次數 4（段落 3、4、5、6），不會是 0 次 |
| 00035e55-00035e59 | src/field/chevt2.c:1325-1326 | 行為相同 | `ADD ESP,0x4` 釋放 `page` 的堆疊槽、`POP EBX`、`RET`，函式結尾 |
