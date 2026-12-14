# fd2_cinematic_warp_char_to_tile

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00033f78-00033f7d | src/anim/aniui.c:813-814 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；`__CHK` 以 `RET 4` 清掉推入的 0x18，之後 ESP 回到入口；沒有保存暫存器、沒有區域變數 |
| 00033f82-00033f8f | src/anim/aniui.c:815 | 行為相同 | 兩次 `PUSH dword ptr [ESP+0xC]` 依序推入入口 +0xC 的 `tile_y` 與入口 +8 的 `tile_x`（第一次推入後 ESP 少 4，同一位移取到前一個參數），`CALL fd2_pan_cursor_to_tile_animated`（0x12CEA）後 `ADD ESP,8` 清掉 2 個參數；dword 原值轉推，`(int)` 轉型不產生指令 |
| 00033f92-00033fab | src/anim/aniui.c:816 | 行為相同 | 五次推入由右往左：`[ESP+0xC]`、`[ESP+0xC]` 是入口 +0xC 的 `tile_y`（第 5 個參數）與入口 +8 的 `tile_x`（第 4 個參數），之後三次 `[ESP+0x14]` 依序是 `tile_y`（第 3 個）、`tile_x`（第 2 個）、入口 +4 的 `char_slot`（第 1 個）；`CALL fd2_animate_warp_teleport_char`（0x22253）後 `ADD ESP,0x14` 清掉 5 個參數；新位置與動畫所在格是同一組值 |
| 00033fae-00033fae | src/anim/aniui.c:817 | 行為相同 | `RET` 不帶位元組數返回（cdecl，呼叫者清除 3 個參數），不設 EAX，函式為 void；全程沒有讀 EAX、EDX、ECX 當參數，沒有全域寫入 |
