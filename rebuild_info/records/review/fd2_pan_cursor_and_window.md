# fd2_pan_cursor_and_window

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000135dd-000135e9 | src/ui_menu/cursor.c:267-268 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；`PUSH EBX`／`ESI`／`EDI` 保存 callee-saved 暫存器（watcom_abi.md） |
| 000135ea-000135ee | src/ui_menu/cursor.c:267 | 行為相同 | 三次 PUSH 後 `[ESP+0x10]`、`[ESP+0x14]` 是入口 +4、+8 的兩個 cdecl 堆疊參數，載入 ESI（`target_origin_x`）、EDI（`target_origin_y`）；參數是 int（32 位元，之後做有號比較），呼叫者清除堆疊 |
| 000135f2-000135f2 | src/ui_menu/cursor.c:269 | 行為相同 | `MOV dword ptr [0x51A83],0`：`data_fd2_battle_cursor_overlay_mode`（uint32，dword 寫入）設為 `CURSOR_OVERLAY_NONE`（0），在兩個迴圈之前寫一次 |
| 000135fc-00013602 | src/ui_menu/cursor.c:270 | 行為相同 | `CMP ESI,[0x53AA9]`／`JZ 0x13631`：`target_origin_x` 與 `data_fd2_battle_view_window_origin_x`（dword）相等時離開 X 迴圈到 Y 迴圈；相等比較號性無關，進入時已相等則迴圈 0 次 |
| 00013604-00013604 | src/ui_menu/cursor.c:271 | 行為相同 | `JGE 0x13614`：沿用同一次 CMP 的旗標，有號大於等於（此處已知不相等，即大於）走遞增；`target_origin_x < (int)...` 為有號比較，與 JGE 的反向相同 |
| 00013606-00013612 | src/ui_menu/cursor.c:272-273 | 行為相同 | `DEC dword ptr [0x53AB1]`、`DEC dword ptr [0x53AA9]`：先 `data_fd2_battle_cursor_world_x` 再 `data_fd2_battle_view_window_origin_x`，各減 1，順序與寬度相同；`JMP 0x13620` 跳過 else |
| 00013614-0001361a | src/ui_menu/cursor.c:276-277 | 行為相同 | `INC dword ptr [0x53AB1]`、`INC dword ptr [0x53AA9]`：游標世界欄與視窗原點欄各加 1，順序相同 |
| 00013620-0001362f | src/ui_menu/cursor.c:279-282 | 行為相同 | `PUSH 0`、`CALL fd2_composite_battle_frame`（0x11CAC）、`ADD ESP,4`：cdecl 一個參數 0（推進調色盤循環動畫），呼叫者清堆疊；`CALL fd2_clear_keyboard_buffer`（0x4E031）無參數；`JMP 0x135FC` 回到迴圈條件，每格各呼叫一次 |
| 00013631-00013637 | src/ui_menu/cursor.c:283,295 | 行為相同 | `CMP EDI,[0x53AAD]`／`JZ 0x13181`：`target_origin_y` 與 `data_fd2_battle_view_window_origin_y` 相等時跳到與 fd2_walk_step_left 共用的尾段 0x13181（`POP EDI`、`POP ESI`、`POP EBX`、`RET`）返回，是編譯器的尾段合併；不設 EAX，函式為 void；進入時已相等則迴圈 0 次 |
| 0001363d-0001363d | src/ui_menu/cursor.c:284 | 行為相同 | `JGE 0x1364D`：有號比較，與 `target_origin_y < (int)...` 的反向相同 |
| 0001363f-0001364b | src/ui_menu/cursor.c:285-286 | 行為相同 | `DEC dword ptr [0x53AB5]`、`DEC dword ptr [0x53AAD]`：先 `data_fd2_battle_cursor_world_y` 再 `data_fd2_battle_view_window_origin_y`，各減 1；`JMP 0x13659` |
| 0001364d-00013653 | src/ui_menu/cursor.c:289-290 | 行為相同 | `INC dword ptr [0x53AB5]`、`INC dword ptr [0x53AAD]`：各加 1，順序相同 |
| 00013659-00013668 | src/ui_menu/cursor.c:292-294 | 行為相同 | `PUSH 0`、`CALL fd2_composite_battle_frame`、`ADD ESP,4`、`CALL fd2_clear_keyboard_buffer`、`JMP 0x13631`：與 X 迴圈相同，每格合成一次畫面並清除鍵盤緩衝區 |
