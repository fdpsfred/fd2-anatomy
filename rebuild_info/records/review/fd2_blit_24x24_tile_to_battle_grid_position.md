# fd2_blit_24x24_tile_to_battle_grid_position

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0003415e-00034168 | src/gfx/blittile.c:343-351 | 行為相同 | `PUSH 0x14`、`CALL __CHK`（0x36CD7）是建置選項產生的堆疊探測；`PUSH EBX` 保存 EBX。沒有配置區域變數，`tile_stream` 與 `dst` 只在 EDX、EAX。原型 `(uint32 atlas_base, uint32 tile_index, uint32 dst_buffer, uint32 dst_row_stride, uint32 dst_x, uint32 dst_y)` 是 cdecl 堆疊參數，依序在入口 +4、+8、+0xC、+0x10、+0x14、+0x18 |
| 00034169-00034178 | src/gfx/blittile.c:352-354 | 行為相同 | `PUSH EBX` 後 ESP 為入口 −4：`MOV EAX,[ESP+0xC]` 讀入口 +8 的 `tile_index`，`SHL EAX,2` 乘 4，`ADD EAX,[ESP+0x8]` 加入口 +4 的 `atlas_base`；`MOV EDX,[ESP+0x8]` 再載入 `atlas_base`，`ADD EDX,[EAX+0x6]` 讀 `atlas_base + tile_index * 4 + 6` 的 32 位元位移並加回，即 `tile_stream = atlas_base + *(int32 *)(atlas_base + tile_index * 4 + 6)`。32 位元相加與位移的號性無關；不檢查 `tile_index` 的範圍，與 src 相同 |
| 0003417b-00034188 | src/gfx/blittile.c:355-358 | 行為相同 | `MOV EAX,[ESP+0x1C]` 讀入口 +0x18 的 `dst_y`，`IMUL EAX,[ESP+0x14]` 乘入口 +0x10 的 `dst_row_stride`（取低 32 位元，有號或無號乘法結果相同），`ADD EAX,[ESP+0x10]` 加入口 +0xC 的 `dst_buffer`，`ADD EAX,[ESP+0x18]` 加入口 +0x14 的 `dst_x`，即 `PIXEL_ADDR(dst_buffer, dst_row_stride, dst_x, dst_y)` = `dst_buffer + dst_y * dst_row_stride + dst_x` |
| 0003418c-00034197 | src/gfx/blittile.c:359 | 行為相同 | 依由右到左推入：`PUSH [ESP+0x14]`（ESP 為入口 −4，即入口 +0x10 的 `dst_row_stride`）、`PUSH EAX`（`dst`）、`PUSH EDX`（`tile_stream`）；`CALL 0x4DEDA` 是 `fd2_tile_blit_24x24_passthrough(uint32 src, uint32 dst, uint32 stride)`，參數順序與 src 的 `(tile_stream, dst, dst_row_stride)` 相同；`ADD ESP,0xc` 由呼叫者清除 3 個參數（cdecl）。callee 是手寫組語、沒有回傳值，src 依 `#pragma aux ... modify [eax ebx ecx edx]` 宣告它改動的暫存器 |
| 0003419a-0003419b | src/gfx/blittile.c:360 | 行為相同 | `POP EBX` 還原、`RET` 不清參數（cdecl，呼叫者清除）；函式是 `void`，沒有回傳值 |
