# fd2_render_horizontal_bar_segments

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00017d6f-00017d85 | src/gfx/rndstat.c:71-74 | 行為相同 | `PUSH 0x24`、`CALL __CHK`（0x36CD7）是建置選項產生的堆疊探測；`PUSH EBX/ESI/EDI/EBP` 保存四個暫存器後 ESP 為入口 −0x10，`[ESP+0x14]`、`[ESP+0x18]`、`[ESP+0x1C]` 依序是入口 +4、+8、+0xC 的 `dst_offset`（EDI）、`dst_pitch`（ESI）、`filled_count`（EBP），`sprite_base` 留在堆疊 `[ESP+0x20]`。原型 `void (uint32, uint32, uint32, uint32)` 是 `-3s` 的堆疊傳參、呼叫者清除；唯一呼叫者 0x187CD 推入 4 個值。沒有回傳值 |
| 00017d89-00017d8d | src/gfx/rndstat.c:76-77 | 行為相同 | `XOR EBX,EBX` 是 `column = 0`（`int32`，放在 EBX）；`TEST EBP,EBP`、`JZ 0x17DD2` 是 `filled_count != 0` 的反向跳躍，32 位元相等比較，與號性無關；為 0 時跳到空條分支 |
| 00017d8f-00017da0 | src/gfx/rndstat.c:78-80 | 行為相同 | 由右到左推入 `sprite_base`（`[ESP+0x20]`）、`data_fd2_ui_anim_sprite_sheet_ptr`（`[0x53A81]`，fixup 指向該 `uint32` 全域）、`dst_pitch`、`dst_offset`，`CALL 0x1685C` 是 `fd2_blit_sheet_sprite_at_offset(dst, dst_pitch, sheet, sprite_idx)`，`ADD ESP,0x10` 清除；第 0 欄畫左端段。callee 以 PUSHAD／POPAD 保留暫存器，EBX、ESI、EDI、EBP 在呼叫後仍是本函式的值 |
| 00017da3-00017dc6 | src/gfx/rndstat.c:81-85 | 行為相同 | `MOV EBX,0x1`、`JMP 0x17DC1` 是 `column = 1` 後先跳到測試；0x17DC1 `LEA EAX,[EDI+EBX]` 算 `dst_offset + column`，`CMP EBX,EBP`、`JL 0x17DAA` 是 `column < (int32)filled_count` 的有號比較（兩邊都是 `int32`）；本體 0x17DAA-0x17DBD 讀 `[ESP+0x20]` 加 1（`INC EDX`）為 `sprite_base + 1`，推入精靈表、`dst_pitch`、EAX，呼叫同一個 callee 並清除 0x10；0x17DC0 `INC EBX` 是 `column++`。`filled_count` 為 1 時迴圈 0 次；迴圈結束時 EBX = `filled_count`（正值時），EAX = `dst_offset + column` |
| 00017dc8-00017dd0 | src/gfx/rndstat.c:86-88 | 行為相同 | `MOV EDX,[ESP+0x20]`、`ADD EDX,0x2`、`PUSH EDX` 推入 `sprite_base + 2`，`JMP 0x17DF6` 進入與空條右端蓋共用的呼叫尾段（編譯器合併兩個分支相同的最後一次呼叫）；目的位址是迴圈測試留在 EAX 的 `dst_offset + column`，即第 `filled_count` 欄 |
| 00017dd2-00017dd5 | src/gfx/rndstat.c:89-92 | 行為相同 | `CMP EBX,0x66`、`JZ 0x17E06`：src 的 `filled_count != STAT_BAR_FULL_SEGMENTS`。此處只由 0x17D8D（`filled_count` 為 0）到達，`filled_count` 與 `column`（EBX）此時都是 0，編譯器比較的是 EBX；32 位元相等比較，永遠不成立，跳到結尾的路徑走不到。src 寫這個比較是為了讓編譯器產生同一條指令：寫成單純的 `else` 或比較 `column` 時編譯器不產生比較（以小型測試實測） |
| 00017dd7-00017df2 | src/gfx/rndstat.c:93-97 | 行為相同 | 迴圈頂端 0x17DD7 `INC EBX` 與 `LEA EAX,[EDI+EBX]` 是 `++column` 與 `dst_offset + column`；`CMP EBX,0x65`、`JG 0x17DF4` 是 `++column <= STAT_BAR_FULL_SEGMENTS - 1` 不成立時離開，有號比較（`column` 是 `int32`，常數寫成 N−1 而編成 `CMP 0x65`／`JG`）；本體推入 `UI_SPRITE_BAR_EMPTY`（0x1D）、精靈表、`dst_pitch`、EAX，呼叫同一個 callee 並清除，`JMP 0x17DD7` 回到頂端。迴圈畫第 1～0x65 欄共 0x65 次，第 0 欄不畫；離開時 EBX = 0x66 |
| 00017df4-00017e03 | src/gfx/rndstat.c:98-100 | 行為相同 | `PUSH 0x1E`（`UI_SPRITE_BAR_EMPTY_END`）後落入共用尾段 0x17DF6：推入精靈表、`dst_pitch`、EAX（`dst_offset + 0x66`），`CALL 0x1685C`、`ADD ESP,0x10`；填滿分支從 0x17DD0 跳到 0x17DF6 時第 4 個參數是先推入的 `sprite_base + 2`。兩個分支各自寫出最後一次呼叫，編譯器合併成這一段 |
| 00017e06-00017e0a | src/gfx/rndstat.c:101-102 | 行為相同 | `POP EBP/EDI/ESI/EBX` 還原保存的暫存器，`RET` 不清參數（呼叫者清除）；沒有寫任何全域，副作用只有 callee 的繪製 |
