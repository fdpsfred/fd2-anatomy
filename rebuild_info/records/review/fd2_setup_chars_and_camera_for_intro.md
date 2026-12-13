# fd2_setup_chars_and_camera_for_intro

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000233c6-000233dc | src/field/chtrans.c:186-197 | 行為相同 | `PUSH 0x18`／`CALL __CHK` 是編譯器的堆疊探測；`PUSH EBX、ESI、EDI、EBP` 保存後 `[ESP+0x14]`、`[ESP+0x18]`、`[ESP+0x24]` 是入口 +4、+8、+0x14，即第 1 個參數 `pos_x_table`（EDI）、第 2 個 `pos_y_table`（EBP）、第 5 個 `last_char`（ESI）。11 個參數全在堆疊上（`-3s`），呼叫者以 `ADD ESP,0x2C` 清除；沒有區域堆疊槽，`unit`、`facing`、`char_idx` 都在暫存器 |
| 000233e0-000233e5 | src/field/chtrans.c:199-200 | 行為相同 | `fd2_play_palette_fade_to_black()`（0x1F882）、`fd2_clear_all_chars_acted_flag()`（0x13536）：都是沒有參數的直接呼叫，順序相同 |
| 000233ea-000233f3 | src/field/chtrans.c:202 | 行為相同 | `char_idx = first_char`（`[ESP+0x20]` 即入口 +0x10，第 4 個參數）後先跳到比較；`CMP EDX,ESI`／`JG` 是有號比較，`int char_idx <= int last_char` 相同；`first_char > last_char` 時迴圈 0 次；0x233F0 `INC EDX` 是 `char_idx++` |
| 000233f5-0002340f | src/field/chtrans.c:203-205 | 行為相同 | `unit = data_fd2_battle_runtime_char_array_ptr + char_idx`：`idx*4`、`LEA` 加成 `idx*5`、`SHL 4` 成 `idx*0x50`（`sizeof(runtime_char)`），加上 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）。`MOV BL,[EDX+EDI]` 寫進 `[EAX]`（`pos_x`，+0x00）、`MOV BL,[EDX+EBP]` 寫進 `[EAX+1]`（`pos_y`，+0x01）：以角色索引取兩張 byte 表的元素，byte 搬移沒有擴展 |
| 00023412-00023429 | src/field/chtrans.c:206-213 | 原本不同、已由行為修正 commit 修正 | 原版 `CMP dword ptr [ESP+0x1C],4`／`JNC` 是無號比較；重建版原本把 `uint32` 參數與 enum 常數 `FACING_COUNT` 比較編成有號的 `JGE`，參數在 0x80000000 以上時結果不同，由「src: 行為修正 fd2_setup_chars_and_camera_for_intro 的面向參數改為無號比較（0x23412 CMP、0x23417 JNC）」改成 `< (int)FACING_COUNT`。小於 4：`MOV BL,[ESP+0x1C]` 取參數低 byte（`(uint8)facing_or_table`）；否則 `MOV EBX,[ESP+0x1C]`／`MOV BL,[EDX+EBX]` 讀面向表第 `char_idx` 個 byte；兩路在 0x2341D 會合寫進 `[EAX+3]`（`facing`，+0x03），再 `JMP 0x233F0` 進下一輪 |
| 0002342b-00023458 | src/field/chtrans.c:215-220 | 行為相同 | `CMP dword ptr [ESP+0x28],0`／`JZ`：第 6 個參數 `extra_char` 等於 `INTRO_NO_EXTRA_CHAR`（0）就略過，相等比較沒有號性問題。否則同樣以 `*0x50` 加陣列基底得 `unit`，把第 7、8、9 個參數（`[ESP+0x2C]`、`[ESP+0x30]`、`[ESP+0x34]`）的低 byte 依序寫進 +0x00、+0x01、+0x03 |
| 0002345b-00023493 | src/field/chtrans.c:222-228 | 行為相同 | 依序寫入 `[0x51A83]`＝0（`data_fd2_battle_cursor_overlay_mode = CURSOR_OVERLAY_NONE`）、`[0x53AA9]`／`[0x53AAD]`＝第 10、11 個參數（`data_fd2_battle_view_window_origin_x`／`_y`）、`[0x53AB1]`／`[0x53AB5]`＝同兩個參數（`data_fd2_battle_cursor_world_x`／`_y`）、`[0x53AB9]`／`[0x53ABD]`＝0（`data_fd2_battle_cursor_screen_x`／`_y`）；都是 32 位元寫入，順序與 src 相同 |
| 0002349d-000234a7 | src/field/chtrans.c:230-231 | 行為相同 | `fd2_composite_battle_frame(1)`：推入 1、`ADD ESP,4`，旗標 1 讓它略過調色盤循環動畫；接著 `fd2_play_palette_fade_in()`（0x1F525）沒有參數 |
| 000234ac-000234b6 | src/field/chtrans.c:232-233 | 行為相同 | `delay(200)`：推入 0xC8 後 `CALL delay`（0x375B2）。原版以 `JMP 0x22BBE` 借用 fd2_composite_battle_frame_zero 的尾段（`ADD ESP,4` 清 delay 的參數、`POP EBP、EDI、ESI、EBX`、`RET`）；重建版是自己的清除與結尾，還原相同的暫存器後返回，函式沒有回傳值、呼叫者不使用 EAX |
