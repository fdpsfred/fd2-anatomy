# fd2_paint_portrait_to_dialog_area

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00016559-00016563 | src/gfx/rndstat.c:29-32 | 行為相同 | `PUSH 0x14`、`CALL __CHK`（0x36CD7）是建置選項產生的堆疊探測；`PUSH EBX` 保存放 `dst` 的暫存器。沒有配置區域：`dst` 在 EBX、`sprite` 在 EAX。原型 `void (uint32 frame)` 是 cdecl 一個堆疊參數，呼叫者（例如 0x16D5F、0x16D8B）推入一個值後以 `ADD ESP,4` 清除 |
| 00016564-00016569 | src/gfx/rndstat.c:34 | 行為相同 | `MOV EBX,0xA0000`、`ADD EBX,[0x53C67]` 是 `dst = SCREEN_BASE + data_fd2_dialog_active_portrait_blit_offset`；32 位元無號加法，fixup 指向 `data_fd2_dialog_active_portrait_blit_offset`（`uint32`） |
| 0001656f-0001657c | src/gfx/rndstat.c:35-36 | 行為相同 | `MOV EAX,[ESP+0x8]`：`PUSH EBX` 後 ESP 為入口 −4，[ESP+8] 即入口 +4 的 `frame`；`MOV EDX,[0x53A85]` 讀 `data_fd2_portrait_sprite_buf_ptr`；`MOV EAX,[EDX+EAX*4]` 讀畫格位移表第 `frame` 筆 dword，與 `((uint32 *)data_fd2_portrait_sprite_buf_ptr)[frame]` 相同（4 倍率、32 位元讀取，沒有擴展）；`ADD EAX,EDX` 加回緩衝區起點，得到 `sprite` |
| 0001657e-00016588 | src/gfx/rndstat.c:40 | 行為相同 | `CMP dword ptr [0x53C67],0x9017`、`JZ 0x1659B` 是 `data_fd2_dialog_active_portrait_blit_offset != DIALOG_PORTRAIT_POS_BOTTOM`（0x9017 = 115 × 0x140 + 87）的反向跳躍，32 位元相等比較，與號性無關；相等時跳到鏡像繪製，否則往下走到一般繪製 |
| 0001658a-0001659a | src/gfx/rndstat.c:41 | 行為相同 | 依由右到左推入 `SCREEN_PITCH`（0x140）、`sprite`（EAX）、`dst`（EBX），`CALL 0x4E8AF` 是 `fd2_dialog_sprite_blit_normal(uint32 dst, uint32 sprite_hdr, uint32 stride)`，以 `ADD ESP,0xC` 清除，與原型的參數順序相同；callee 以 `modify [eax ebx ecx edx]` 宣告，EBX 由本函式的 `POP EBX` 還原，`RET` 不清參數 |
| 0001659b-000165ab | src/gfx/rndstat.c:42-43 | 行為相同 | 同上推入 `SCREEN_PITCH`、`sprite`、`dst`（此時 `dst` 等於 0xA9017），`CALL 0x4E8E1` 是 `fd2_dialog_sprite_blit_mirrored(uint32 dst, uint32 sprite_hdr, uint32 stride)`，`ADD ESP,0xC` 清除，`POP EBX`、`RET` |
