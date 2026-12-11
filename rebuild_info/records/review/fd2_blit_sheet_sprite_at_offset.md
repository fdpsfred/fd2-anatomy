# fd2_blit_sheet_sprite_at_offset

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001685c-00016866 | src/gfx/blitspr.c:205-208 | 行為相同 | `PUSH 0x14`、`CALL __CHK`（0x36CD7）是建置選項產生的堆疊探測；`PUSH EBX` 保存 EBX。沒有配置區域變數，`sprite_addr` 只在 EDX。原型 `(uint32 dst, uint32 dst_pitch, uint32 sheet, uint32 sprite_idx)` 是 cdecl 堆疊參數，依序在入口 +4、+8、+0xC、+0x10 |
| 00016867-0001686f | src/gfx/blitspr.c:210 | 行為相同 | `PUSH EBX` 後 ESP 為入口 −4：`MOV EDX,[ESP+0x10]` 讀入口 +0xC 的 `sheet`，`MOV EAX,[ESP+0x14]` 讀入口 +0x10 的 `sprite_idx`；`ADD EDX,[EDX+EAX*4+0x6]` 讀 `sheet + 6 + sprite_idx * 4` 的 32 位元位移並加回 `sheet`，即 `sprite_addr = sheet + *(int32 *)(sheet + 6 + sprite_idx * 4)`。32 位元相加的結果與位移的號性無關；不檢查 `sprite_idx` 的範圍，與 src 相同 |
| 00016873-00016881 | src/gfx/blitspr.c:211 | 行為相同 | 依由右到左推入：`PUSH [ESP+0xC]`（ESP 為入口 −4，即入口 +8 的 `dst_pitch`）、`PUSH EDX`（`sprite_addr`）、`PUSH [ESP+0x10]`（兩次推入後 ESP 為入口 −0xC，即入口 +4 的 `dst`）；`CALL 0x4E9BB` 是 `fd2_blit_sprite_raw_with_header(uint32 dst, uint32 sprite_hdr, uint32 stride)`，參數順序與 src 的 `(dst, sprite_addr, dst_pitch)` 相同；`ADD ESP,0xc` 由呼叫者清除 3 個參數（cdecl）。callee 以 PUSHAD／POPAD 保存全部暫存器，沒有回傳值 |
| 00016884-00016885 | src/gfx/blitspr.c:212 | 行為相同 | `POP EBX` 還原、`RET` 不清參數（cdecl，呼叫者清除）；函式是 `void`，EAX 返回時仍是 `sprite_idx`（0x1686B 載入後沒有再設定），functions/ 紀錄判定沒有回傳值 |
