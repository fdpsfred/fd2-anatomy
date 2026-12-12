# fd2_close_intro_dialog_with_slide_out

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002d31b-0002d325 | src/dialog/dialog.c:1165-1167 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，重建版的探測量同為 0x14；`PUSH EBX` 保存被呼叫者保存的暫存器，src/ 的 `frame` 放在 EBX，沒有 `SUB ESP`、沒有堆疊上的區域變數。函式沒有參數（void），不讀呼叫者傳入的暫存器 |
| 0002d326-0002d32b | src/dialog/dialog.c:1169 | 行為相同 | `MOV EBX,0x1` 是 `frame = 1`；`JMP 0x2D349` 先到迴圈條件，第一次進入不經過遞增 |
| 0002d32d-0002d345 | src/dialog/dialog.c:1170-1172 | 行為相同 | 由右到左推參數（cdecl）：第 3 個是以 32 位元讀的 data_fd2_ui_slide_composed_target_buf_ptr（fixup 指向 0x53C63），第 2 個是 data_fd2_ui_slide_anim_accumulator_buf_ptr（0x53C5B），兩個全域每圈重讀；`IMUL EAX,EBX,0xd`、`ADD EAX,0x70` 是 `frame * DIALOG_SLIDE_ROWS_PER_FRAME + DIALOG_FRAME_BOTTOM_ROW`（32 位元乘加，frame 在 1～5，結果 0x7D～0xB1，不會溢位），推成第 1 個參數；`CALL 0x1974C` 是 fd2_slide_panel_down_step，`ADD ESP,0xc` 由呼叫者清除三個參數，回傳值不用。迴圈中沒有其他副作用 |
| 0002d348-0002d34c | src/dialog/dialog.c:1169 | 行為相同 | `INC EBX` 是 `frame++`；`CMP EBX,0x6`、`JL 0x2D32D` 是有號比較，frame 小於 `DIALOG_SLIDE_OUT_FRAME_END`（6）就再畫一格。src/ 的 `frame` 是 int32、與 enum 常數比較同為有號（`src_conventions.md`「列舉、旗標與常數」：與有號數比大小不必轉型）。frame 從 1 遞增到 6，迴圈固定 5 次，不會 0 次 |
| 0002d34e-0002d363 | src/dialog/dialog.c:1175 | 行為相同 | `PUSH 0xfa00`（`SCREEN_SIZE`）、`PUSH dword ptr [0x53C5F]`（data_fd2_ui_slide_bg_snapshot_buf_ptr，以 32 位元讀）、`PUSH 0xa0000`（`SCREEN_BASE`），`CALL 0x373C4` 是 memmove（目的、來源、長度的參數順序與 src/ 相同），`ADD ESP,0xc` 清除；回傳值不用。把背景快照整個畫面複製回 VGA 顯示記憶體 |
| 0002d366-0002d371 | src/dialog/dialog.c:1176 | 行為相同 | `PUSH dword ptr [0x53C5B]`、`CALL 0x37416`（free）、`ADD ESP,0x4`：釋放 data_fd2_ui_slide_anim_accumulator_buf_ptr；全域本身不清成 0 |
| 0002d374-0002d37f | src/dialog/dialog.c:1177 | 行為相同 | 同上，釋放 data_fd2_ui_slide_bg_snapshot_buf_ptr（0x53C5F），在 memmove 之後才釋放；全域不清成 0 |
| 0002d382-0002d38d | src/dialog/dialog.c:1178 | 行為相同 | 同上，釋放 data_fd2_ui_slide_composed_target_buf_ptr（0x53C63）；三次 free 的順序 0x53C5B、0x53C5F、0x53C63 與 src/ 相同；全域不清成 0 |
| 0002d390-0002d391 | src/dialog/dialog.c:1179 | 行為相同 | `POP EBX` 還原、`RET` 不清堆疊（cdecl）；void 函式，EAX 是最後一次 free 留下的值，呼叫者不讀 |
