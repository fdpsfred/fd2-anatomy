# fd2_pan_cursor_to_tile_animated

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00012cea-00012cf6 | src/ui_menu/cursor.c:236-237 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；`PUSH EBX`／`ESI`／`EDI` 保存 callee-saved 暫存器（watcom_abi.md） |
| 00012cf7-00012cfb | src/ui_menu/cursor.c:236 | 行為相同 | 三次 PUSH 後 `[ESP+0x10]`、`[ESP+0x14]` 是入口 +4、+8 的兩個 cdecl 堆疊參數，載入 ESI（`target_x`）、EDI（`target_y`）；參數是 int（32 位元，之後做有號比較），呼叫者清除堆疊 |
| 00012cff-00012d06 | src/ui_menu/cursor.c:238-239 | 行為相同 | `PUSH 0`、`CALL fd2_composite_battle_frame`（0x11CAC）、`ADD ESP,4`：cdecl 一個參數 0（推進調色盤循環動畫），在兩個迴圈之前合成一次畫面 |
| 00012d09-00012d0f | src/ui_menu/cursor.c:240 | 行為相同 | `CMP ESI,[0x53AB1]`／`JZ 0x12D42`：`target_x` 與 `data_fd2_battle_cursor_world_x`（dword）相等時離開 X 迴圈到 Y 迴圈；相等比較號性無關，進入時已相等則迴圈 0 次；每一輪回到 0x12D09 重讀全域 |
| 00012d11-00012d1a | src/ui_menu/cursor.c:241-246 | 行為相同 | `JGE 0x12D1A`：沿用同一次 CMP 的旗標，有號大於等於（此處已知不相等，即大於）呼叫 fd2_cursor_move_right（0x11BFA），否則呼叫 fd2_cursor_move_left（0x11C59）後 `JMP 0x12D1F`；`target_x < (int)...` 為有號比較，與 JGE 的反向相同，兩個 callee 都沒有參數 |
| 00012d1f-00012d38 | src/ui_menu/cursor.c:247-250 | 行為相同 | `CMP dword ptr [0x51A83],0`／`JZ 0x12D3B`、`CMP dword ptr [0x51A83],6`／`JZ 0x12D3B`：`data_fd2_battle_cursor_overlay_mode`（uint32，dword 讀取）兩次各自從記憶體讀，等於 `CURSOR_OVERLAY_NONE`（0）或 `CURSOR_OVERLAY_CLEAR_MARK`（6）時略過等待；否則 `PUSH 1`、`CALL fd2_wait_n_bios_ticks`（0x17AA9）、`ADD ESP,4` 等 1 個 BIOS tick；只有相等比較，號性無關 |
| 00012d3b-00012d40 | src/ui_menu/cursor.c:251-252 | 行為相同 | `CALL fd2_clear_keyboard_buffer`（0x4E031）無參數，每格都呼叫；`JMP 0x12D09` 回到 X 迴圈條件 |
| 00012d42-00012d48 | src/ui_menu/cursor.c:253,266 | 行為相同 | `CMP EDI,[0x53AB5]`／`JZ 0x12CE6`：`target_y` 與 `data_fd2_battle_cursor_world_y` 相等時跳到與 fd2_find_char_by_id_or_template 共用的尾段 0x12CE6（`POP EDI`、`POP ESI`、`POP EBX`、`RET`）返回，是編譯器的尾段合併；不設 EAX，函式為 void；進入時已相等則迴圈 0 次 |
| 00012d4a-00012d53 | src/ui_menu/cursor.c:254-259 | 行為相同 | `JGE 0x12D53`：有號比較，大於呼叫 fd2_cursor_move_down（0x11B9B），否則呼叫 fd2_cursor_move_up（0x11B48）後 `JMP 0x12D58`；與 `target_y < (int)...` 的反向相同 |
| 00012d58-00012d71 | src/ui_menu/cursor.c:260-263 | 行為相同 | 與 X 迴圈相同：疊圖模式不是 `CURSOR_OVERLAY_NONE`（0）也不是 `CURSOR_OVERLAY_CLEAR_MARK`（6）時 `PUSH 1`、`CALL fd2_wait_n_bios_ticks`、`ADD ESP,4` |
| 00012d74-00012d79 | src/ui_menu/cursor.c:264-265 | 行為相同 | `CALL fd2_clear_keyboard_buffer`、`JMP 0x12D42` 回到 Y 迴圈條件 |
