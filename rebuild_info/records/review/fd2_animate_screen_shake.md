# fd2_animate_screen_shake

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00024b4d-00024b58 | src/anim/aniui.c:107-109 | 行為相同 | 編譯器序言 `PUSH 0x24`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；`PUSH EBX`、`PUSH ESI` 保存 callee-saved 暫存器，`frame` 放在 `EBX`（watcom_abi.md） |
| 00024b59-00024b59 | src/anim/aniui.c:107 | 行為相同 | 兩次 PUSH 後 `[ESP+0xC]` 是入口 +4 的 cdecl 堆疊參數 `num_frames`（`int32`），載入 `ESI` 當迴圈上限；呼叫者清除堆疊 |
| 00024b5d-00024b82 | src/anim/aniui.c:111-115 | 行為相同 | 由右往左推入 `data_fd2_battle_view_window_origin_y`（0x53AAD）、`data_fd2_battle_view_window_origin_x`（0x53AA9）兩個 dword 全域、`BATTLE_VIEW_ROWS + 1`（9）、`BATTLE_VIEW_COLS`（0xD）、`WORK_AREA_PITCH`（0x1C8），以及 `data_fd2_graphics_work_area_ptr`（0x53A49）的值加 `WORK_AREA_VIEW_OFFSET`（0x8088）；`CALL fd2_composite_battle_tile_map`（0x11EEE）後 `ADD ESP,0x18` 清掉 6 個參數 |
| 00024b85-00024b8c | src/anim/aniui.c:116 | 行為相同 | `PUSH 0`、`CALL fd2_composite_battle_frame`（0x11CAC）、`ADD ESP,4`：旗標 0，合成並顯示完整的戰場畫格，同時推進調色盤循環動畫 |
| 00024b8f-00024b91 | src/anim/aniui.c:118 | 行為相同 | `XOR EBX,EBX` 把 `frame` 設為 0，`JMP 0x24BD7` 先跳到迴圈條件；`num_frames` ≤ 0 時迴圈 0 次 |
| 00024b93-00024b9d | src/anim/aniui.c:122,125 | 行為相同 | 由右往左推入 `BATTLE_VIEW_HEIGHT`（0xC0）、`BATTLE_VIEW_WIDTH`（0x138）、`WORK_AREA_PITCH`（0x1C8），即 fd2_blit_rectangle 的第 6、5、4 個參數 |
| 00024ba2-00024bb9 | src/anim/aniui.c:123-124 | 行為相同 | `MOV EDX,EBX`、`AND EDX,1`、`IMUL EDX,EDX,0x1C8` 算 `(frame & 1) * WORK_AREA_PITCH`，再 `MOV EAX,[0x53A49]`、`ADD EAX,0x8088`、`ADD EAX,EDX`、`PUSH EAX`：來源位址，奇數畫格往下 1 列；32 位元加法號性無關，乘積只有 0 或 0x1C8 |
| 00024bba-00024bc9 | src/anim/aniui.c:122 | 行為相同 | 推入 `SCREEN_PITCH`（0x140）與 `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`（0xA0504），`CALL fd2_blit_rectangle`（0x11EB0）後 `ADD ESP,0x18` 清掉 6 個參數；每個畫格呼叫一次 |
| 00024bcc-00024bd3 | src/anim/aniui.c:126 | 行為相同 | `PUSH 0x14`、`CALL delay`（0x375B2）、`ADD ESP,4`：每畫格等待 20 毫秒 |
| 00024bd6-00024bd9 | src/anim/aniui.c:118 | 行為相同 | `INC EBX` 是 `frame++`；`CMP EBX,ESI`／`JL 0x24B93` 是有號的 `frame < num_frames`，兩者都是 `int32` |
| 00024bdb-00024bdd | src/anim/aniui.c:128 | 行為相同 | `POP ESI`、`POP EBX`、`RET`：不帶位元組數返回（cdecl），不設 EAX，函式為 void |
