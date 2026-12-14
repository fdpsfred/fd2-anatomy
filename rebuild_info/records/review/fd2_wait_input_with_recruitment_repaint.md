# fd2_wait_input_with_recruitment_repaint

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00032004-0003201e | src/input/input.c:161-165 | 行為相同 | `PUSH 0x24`／`CALL __CHK`（0x36CD7）的堆疊探測序言，`PUSH EBX`、`ESI`、`EDI`、`EBP` 後把第 1 個堆疊參數（入口 +4，`panel_buf`）載入 EBP、第 2 個（入口 +8，`required_count`）載入 EDI、第 3 個（入口 +0xC，`sel_state`）載入 ESI、第 4 個（入口 +0x10，`cursor_idx`）載入 EBX；cdecl，四個參數都是 32 位元值，本函式只原樣轉交，不另外使用，所以 `int32` 或 `uint32` 的型別不影響指令 |
| 00032022-00032029 | src/input/input.c:166 | 行為相同 | 每次迴圈開頭 `CALL 0x10620`（fd2_check_keyboard_buffer_nonempty，無參數），`TEST EAX,EAX`／`JNZ 0x3206E`：回傳非 0 就離開迴圈去讀按鍵，回傳 0 才進本體；第一次就有按鍵時本體執行 0 次 |
| 0003202b-00032039 | src/input/input.c:167-168 | 行為相同 | `MOV EAX,0x46C`、`MOVSX EAX,word [EAX]`：BIOS tick 的 word 有號延伸成 32 位元（`(int32)(int16)BIOS_TICK_WORD`），`CMP EAX,[0x54127]`（`data_fd2_ui_recruitment_screen_repaint_tick_latch`，int32）／`JZ 0x32022`：相等時不重畫、回到迴圈測試；只是相等比較，沒有號性問題 |
| 0003203b-00032043 | src/input/input.c:169-170 | 行為相同 | 重新讀一次 tick：`MOV EAX,0x46C`、`MOVSX EAX,word [EAX]`、`MOV [0x54127],EAX`；不沿用 0x32030 讀到的值，src/ 同樣再讀一次 `BIOS_TICK_WORD` 並有號延伸後存成 32 位元 |
| 00032048-00032051 | src/input/input.c:171-172 | 行為相同 | 由右往左推入 EBX（`cursor_idx`）、ESI（`sel_state`）、EDI（`required_count`）、EBP（`panel_buf`），`CALL 0x31E80`（fd2_render_recruitment_select_screen），`ADD ESP,0x10` 清除 4 個參數（cdecl）；參數順序與 src/ 相同，callee 的原型是 `(uint32, int32, uint32, int32)`，傳遞不轉換 |
| 00032054-0003206c | src/input/input.c:173-176 | 行為相同 | 由右往左推入 0xFA00（`SCREEN_SIZE`）、`[0x53C63]`（`data_fd2_ui_slide_composed_target_buf_ptr` 的值）、0xA0000（`SCREEN_BASE`），`CALL 0x373C4`（memmove），`ADD ESP,0xC`；`JMP 0x32022` 回到迴圈測試。只在 tick 改變的那一次迴圈重畫與複製 |
| 0003206e-00032086 | src/input/input.c:177-179 | 行為相同 | `MOV byte [0x53A8E],0x10`：`data_fd2_input_key_input_mode`（`data_fd2_input_int16_regs.h.ah`）寫入 `BIOS_KBD_READ_EXTENDED_KEY`；推入 0x53A8D 兩次與 0x16（`INT_BIOS_KEYBOARD`），`CALL 0x36D98`（int386），`ADD ESP,0xC`；兩個 REGS 指標都是 `&data_fd2_input_int16_regs`（0x53A8D） |
| 00032089-000320a8 | src/input/input.c:180-184 | 行為相同 | `MOVZX EAX,byte [0x53A8E]` 後 `CMP EAX,0xE0`／`JZ 0x320A8`、`CMP EAX,0x52`／`JZ 0x320A8`；都不等時 `MOVZX EAX,byte [0x53A8D]`（`data_fd2_input_last_key_pressed`，AL 的 ASCII 碼）、`CMP EAX,0x20`／`JNZ 0x320AF`。等於 `SCANCODE_KEYPAD_ENTER`、`SCANCODE_INSERT` 或 ASCII `' '` 時 `MOV byte [0x53A8E],0x1C`（`SCANCODE_ENTER`）；`\|\|` 的短路次序與 asm 的比較次序相同，都是零擴展 byte 的相等比較 |
| 000320af-000320bb | src/input/input.c:185-187 | 行為相同 | 重新 `MOVZX EAX,byte [0x53A8E]`，`CMP EAX,0x53`／`JNZ 0x320C2`：等於 `SCANCODE_DELETE` 時 `MOV byte [0x53A8E],1`（`SCANCODE_ESC`） |
| 000320c2-000320cd | src/input/input.c:188-189 | 行為相同 | `MOVZX EAX,byte [0x53A8E]` 零擴展成回傳值，`POP EBP`、`EDI`、`ESI`、`EBX`，`RET` 不清除參數（cdecl）；src/ 的 `(int)` 轉型對 `uint8` 也是零擴展 |
