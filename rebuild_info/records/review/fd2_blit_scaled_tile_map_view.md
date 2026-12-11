# fd2_blit_scaled_tile_map_view

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f558-0001f566 | src/gfx/blittile.c:175-190 | 行為相同 | 原版 `PUSH 0x3c`／`CALL __CHK`、推入 EBX、ESI、EDI、EBP，`SUB ESP,0x1c` 配置 7 個 dword 的區域槽；重建版的序言逐條相同（同一個探測值與框架大小）。四個參數都走堆疊（入口 +4、+8、+0xC、+0x10），呼叫者清除，與 `watcom_abi.md` 的 `-3s` 相符；原型沒有改。 |
| 0001f569-0001f577 | src/gfx/blittile.c:192 | 行為相同 | 原版 `IMUL EBX,[scale],0x9c`，以入口 +4 的 `src_cx_fp` 減去，結果放 EBX。src/ 的 `src_cx_fp - scale * (BATTLE_VIEW_WIDTH / 2)`，`BATTLE_VIEW_WIDTH / 2` 是 0x138 / 2 = 0x9C；uint32 的乘與減取低 32 bit，與 `IMUL`／`SUB` 的結果相同，存入 int32。重建版是同樣的 `IMUL`／`MOV`／`SUB`／`MOV`。 |
| 0001f579-0001f58b | src/gfx/blittile.c:193 | 行為相同 | 原版以 `SHL 2`、`SUB`、`SHL 5` 算 scale × 0x60，由入口 +8 的 `src_cy_fp` 減去，結果放 ECX；src/ 的 `BATTLE_VIEW_HEIGHT / 2` 是 0xC0 / 2 = 0x60，低 32 bit 相同，重建版產生同樣的移位序列。 |
| 0001f58d-0001f59b | src/gfx/blittile.c:198 | 行為相同 | 原版 `MOV ESI,0xc00`、EDX 以 `SAR 0x1f` 符號擴展後 `IDIV ESI`，商放 ESI（tile_x）。src/ 的 `src_x / SCALED_BLIT_FP_TILE`：`src_x` 是 int32、常數 0xC00，有號除法向零取整，與 `IDIV` 相同。 |
| 0001f59d-0001f5ab | src/gfx/blittile.c:199 | 行為相同 | 原版 `MOV EDI,0xc00`、對同一個被除數再做一次有號 `IDIV`，餘數放 EBX（sub_x）；src/ 的 `src_x % SCALED_BLIT_FP_TILE` 是有號取餘數，餘數與被除數同號，與 `IDIV` 的 EDX 相同。 |
| 0001f5ad-0001f5b6 | src/gfx/blittile.c:200 | 行為相同 | 原版 `src_y` 符號擴展後 `IDIV EDI`，商存框架 −0x14（tile_y）；src/ 的 `src_y / SCALED_BLIT_FP_TILE` 是同一個有號除法。 |
| 0001f5ba-0001f5c3 | src/gfx/blittile.c:201 | 行為相同 | 原版再做一次有號 `IDIV EDI`，餘數存框架 −0x20（sub_y）；src/ 的 `src_y % SCALED_BLIT_FP_TILE`。四次除法的順序（x 商、x 餘、y 商、y 餘）兩邊相同，都沒有副作用。 |
| 0001f5c7-0001f5cf | src/gfx/blittile.c:202-205 | 行為相同 | 原版 `TEST EDX,EDX`／`JGE` 跳過；負數時 sub_y 加 0xC00、tile_y 減 1。src/ 的 `if (sub_y < 0)` 是有號比較，`+= SCALED_BLIT_FP_TILE`、`tile_y--`，值相同；先修正 y 再修正 x 的順序也相同。 |
| 0001f5d3-0001f5dd | src/gfx/blittile.c:206-209 | 行為相同 | 原版 `TEST EBX,EBX`／`JGE`，負數時 EBX 加 0xC00、ESI 減 1；src/ 的 `if (sub_x < 0)` 相同。 |
| 0001f5de-0001f5e2 | src/gfx/blittile.c:210-211 | 行為相同 | 原版把修正後的 tile_x 存框架 −0x28、sub_x 存框架 −0x2C，每列結束時從這兩格重新載入 ESI、EBX（0x1F66C）；src/ 的 `left_tile_x`、`left_sub_x`，重建版放在同樣的兩個框架位置。 |
| 0001f5e5-0001f5f0 | src/gfx/blittile.c:213 | 行為相同 | 原版讀 `data_fd2_graphics_work_area_ptr`（0x53A49）、`LEA ECX,[EAX+0x504]` 存框架 −0x18（本列起點）；src/ 的 `data_fd2_graphics_work_area_ptr + BATTLE_VIEW_SCREEN_OFFSET`，常數是 4 × 0x140 + 4 = 0x504，`uint8 *` 加法以 byte 為單位。 |
| 0001f5f4-0001f601 | src/gfx/blittile.c:214 | 行為相同 | 原版依序推入 0xFA00、0、緩衝區起點（上一段讀出、仍在 EAX），呼叫 memset（0x375C0），`ADD ESP,0xc`；src/ 的 `memset(data_fd2_graphics_work_area_ptr, 0, SCREEN_SIZE)`，`SCREEN_SIZE` 是 320 × 200 = 0xFA00，cdecl 推入順序與值相同，清的是整個緩衝區（不只輸出區）。 |
| 0001f604-0001f60c | src/gfx/blittile.c:216 | 行為相同 | 原版把框架 −0x24（out_row）設 0 後跳到 0x1F69D 的條件；src/ 的 `for (out_row = 0; …)` 先測條件，0 次的情形不存在（常數上限）。 |
| 0001f611-0001f618 | src/gfx/blittile.c:222 | 行為相同 | 原版欄迴圈的遞增與條件：`INC ECX`、`CMP ECX,0x138`／`JGE` 離開；src/ 的 `out_col < BATTLE_VIEW_WIDTH`，int32 與常數 0x138 的有號比較，迴圈跑 312 次。 |
| 0001f61a-0001f624 | src/gfx/blittile.c:223 | 行為相同 | 原版 `TEST ESI,ESI`／`JL` 與 `CMP ESI,[0x53ac1]`／`JGE`，tile_x 為負或不小於 `data_fd2_battle_map_width_tiles` 時跳過寫入；src/ 的 `tile_x >= 0 && tile_x < data_fd2_battle_map_width_tiles`，兩邊都是 int32，有號比較。 |
| 0001f626-0001f63e | src/gfx/blittile.c:224 | 行為相同 | 原版 sub_x 以 `SAR 0x1f`／`SHL 7`／`SBB`／`SAR 7` 有號除以 0x80，加上 EBP（本列在目前圖塊影像中的起點）讀一個 byte，寫到本列起點 + out_col。src/ 的 `tile_row[sub_x / SCALED_BLIT_FP_PIXEL]` 是 int32 的有號除法（sub_x 在 0～0xBFF，結果 0～23），`out_row_ptr[out_col]` 寫一個 byte；讀寫的位置與寬度相同。 |
| 0001f641-0001f64b | src/gfx/blittile.c:226-227 | 行為相同 | 原版 `ADD EBX,[scale]`、`CMP EBX,0xc00`／`JL` 回到 0x1F611；src/ 的 `sub_x += scale`（低 32 bit 相同）與 `sub_x >= SCALED_BLIT_FP_TILE`，int32 有號比較，條件不成立時進下一欄。寫成 `>=` 才編成原版的 `CMP 0xc00`／`JL`（寫成 `> 0xBFF` 會是 `CMP 0xbff`／`JLE`，行為相同）。 |
| 0001f64d-0001f66a | src/gfx/blittile.c:228-231 | 行為相同 | 原版 tile_y `SHL 6`、`INC ESI`、EBX 減 0xC00、加 ESI 後 `SHL 2`、加入口 +0x10 的表位址，讀出 dword 再加框架 −0x1C（列 byte 位移）放 EBP，跳回 0x1F611。src/ 依序 `tile_x++`、`sub_x -= SCALED_BLIT_FP_TILE`，以 `((uint32 *)tile_data_table)[tile_y * SCALED_TILE_TABLE_COLS + tile_x]`（每列 0x40 項、每項 4 byte）讀出指標加 `tile_row_offset`。tile_x 已超出地圖時讀到的值不使用（下一次寫入前有 0x1F61A 的檢查），兩邊相同。 |
| 0001f66c-0001f670 | src/gfx/blittile.c:235-236 | 行為相同 | 原版在每列結束（欄迴圈跑完，或整列在地圖外而跳過）時從框架 −0x28、−0x2C 載回 ESI、EBX；src/ 在 `if` 之後無條件執行 `tile_x = left_tile_x`、`sub_x = left_sub_x`，兩條路徑都經過。 |
| 0001f673-0001f689 | src/gfx/blittile.c:237-241 | 行為相同 | 原版 sub_y 加 scale，`CMP [sub_y],0xc00`／`JL` 跳過，否則 tile_y 加 1、sub_y 減 0xC00；src/ 的 `sub_y += scale`、`sub_y >= SCALED_BLIT_FP_TILE`（int32 有號）、`tile_y++`、`sub_y -= SCALED_BLIT_FP_TILE`，順序與值相同。 |
| 0001f691-0001f691 | src/gfx/blittile.c:242 | 行為相同 | 原版本列起點加 0x140；src/ 的 `out_row_ptr += SCREEN_PITCH`（0x140），`uint8 *` 以 byte 為單位。 |
| 0001f699-0001f6a5 | src/gfx/blittile.c:216 | 行為相同 | 原版 `INC [out_row]`、`CMP [out_row],0xc0`／`JGE` 跳到 0x18888（`fd2_render_decimal_number_to_buffer` 內的 `ADD ESP,0x1c`／`POP EBP,EDI,ESI,EBX`／`RET`，與本函式序言的框架相同，是編譯器共用的尾段）。src/ 的 `out_row++`、`out_row < BATTLE_VIEW_HEIGHT`（0xC0，有號），跑 192 列；重建版在本函式內有同樣的收尾指令，堆疊與暫存器的還原相同，沒有回傳值。 |
| 0001f6ab-0001f6bf | src/gfx/blittile.c:217 | 行為相同 | 原版 sub_y 有號除以 0x80（`SAR`／`SHL`／`SBB`／`SAR`），`IMUL EAX,EAX,0x18` 後存框架 −0x1C；src/ 的 `sub_y / SCALED_BLIT_FP_PIXEL * TILE_SIZE`，int32 有號除法再乘 0x18，每列都算（整列在地圖外時也算），與原版相同。 |
| 0001f6c3-0001f6d4 | src/gfx/blittile.c:218 | 行為相同 | 原版 `CMP [tile_y],0`／`JL` 與 `CMP EAX,[0x53ac5]`／`JGE` 跳到 0x1F66C（不畫這列）；src/ 的 `tile_y >= 0 && tile_y < data_fd2_battle_map_height_tiles`，int32 有號比較。 |
| 0001f6d6-0001f6e4 | src/gfx/blittile.c:220-221 | 行為相同 | 原版 tile_y `SHL 6`、加 ESI（tile_x）、`SHL 2`、加表位址讀 dword，加列 byte 位移放 EBP；src/ 的表項讀取與 `+ tile_row_offset` 相同。tile_x 可能為負（地圖第 0 列時讀到表之前的 dword）或超出寬度，兩邊都照樣讀、只在 0x1F61A 檢查通過時使用。 |
| 0001f6e8-0001f6ea | src/gfx/blittile.c:222 | 行為相同 | 原版 `XOR ECX,ECX` 後跳到 0x1F612 的欄條件；src/ 的 `for (out_col = 0; …)` 先測條件。 |
