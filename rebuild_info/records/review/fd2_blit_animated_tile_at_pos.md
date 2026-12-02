# fd2_blit_animated_tile_at_pos

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00012ac6-00012ad1 | src/gfx/blittile.c:84-91 | 行為相同 | 原版 `PUSH 0x1c`／`CALL __CHK`、`PUSH EBX`、`SUB ESP,0x4` 配置 4 byte 的區域槽（框架 −8，放換色表位址）；重建版同樣以 `PUSH 0x1c` 探測、`PUSH EBX`、`SUB ESP,0x4`，堆疊用量相同。三個參數都走堆疊，呼叫者以 `ADD ESP,0xc` 清除（0x12A19 等），與 `watcom_abi.md` 的 `-3s` 相符；原型沒有改。 |
| 00012ad4-00012ade | src/gfx/blittile.c:93 | 行為相同 | 原版讀 `data_fd2_battle_view_window_origin_x`（0x53AA9）、減 1，與入口 +8 的 `tile_x` 比較，`JG` 成立（原點 x − 1 > tile_x，有號）就返回。src/ 的 `(int)origin_x - 1 <= tile_x` 兩邊都是有號 32 位元，不成立時離開；重建版是同樣的 `DEC`／`CMP`／`JG`。等號（tile_x = 原點 x − 1）繼續。 |
| 00012ae4-00012af3 | src/gfx/blittile.c:94-95 | 行為相同 | 原版 `origin_x + data_fd2_battle_view_window_width_tiles`（0x51A87），`JL` 成立（和 < tile_x，有號）就返回。src/ 先以 uint32 相加再轉 `(int)`，低 32 bit 與原版 `ADD` 相同，比較為有號；等號（tile_x = 原點 x + 寬）繼續。重建版同樣是 `ADD`／`CMP`／`JL`。 |
| 00012af9-00012b03 | src/gfx/blittile.c:96 | 行為相同 | 原版讀 `data_fd2_battle_view_window_origin_y`（0x53AAD）、減 1，與入口 +0xC 的 `tile_y` 比較，`JG` 成立就返回；src/ 的 `(int)origin_y - 1 <= tile_y` 是同一個有號比較。 |
| 00012b09-00012b19 | src/gfx/blittile.c:97-98 | 行為相同 | 原版 `origin_y + data_fd2_battle_view_window_height_tiles`（0x51A8B）再 `INC`，`JL` 成立（和 < tile_y，有號）就返回；src/ 的 `(int)(origin_y + height + 1)` 以 uint32 相加後轉有號，值相同，等號繼續。 |
| 00012b1f-00012b24 | src/gfx/blittile.c:99 | 行為相同 | 原版 `CMP [tile_y],0`／`JL`，tile_y 為負就返回；src/ 的 `tile_y >= 0`（int32）相同。五個條件的求值順序與原版相同，都沒有副作用。tile_x 沒有自己的下限檢查，兩邊相同。 |
| 00012b2a-00012b44 | src/gfx/blittile.c:101-102 | 行為相同 | 原版 `tile_y` 以 `IMUL` 乘 `data_fd2_battle_map_width_tiles`（0x53AC1，int32）、加 `tile_x`、左移 2，加 `data_fd2_battle_tile_map_ptr`（0x53A51）再加 4，EDX 是該格的位址。src/ 的 `&data_fd2_battle_tile_map_ptr->tiles[tile_y * width + tile_x]`：索引是 int32 乘加，`tiles` 位於 +4（`ASSERT_OFFSET`）、`battle_tile` 每格 4 byte，位址相同。重建版先算格位移（EDX），再算「起點 + 4」（EAX）後相加，同樣 7 條指令，只是相加的順序與暫存器不同，沒有可觀察的差異。 |
| 00012b47-00012b4d | src/gfx/blittile.c:103 | 行為相同 | 原版讀格 +0 word、`AND AH,0x3`、`MOVZX` 成 32 位元；src/ 讀 `tile->tile_word`（+0，uint16）與 `BATTLE_TILE_ID_MASK`（0x3FF）相交後零擴展存入 uint32，值相同。 |
| 00012b50-00012b58 | src/gfx/blittile.c:104 | 行為相同 | 原版以圖塊編號 × 4 索引 `data_fd2_tile_attribute_flags_buffer_ptr`（0x53A69）、`MOVZX` 讀 +0 byte；src/ 讀 `data_fd2_tile_attribute_flags_buffer_ptr[tile_id].flags`（`tile_attribute` 每筆 4 byte、`flags` 在 +0，uint8）存入 uint32，零擴展相同。重建版是同一條 `MOVZX EBX,byte ptr [ECX+EBX*4]`。 |
| 00012b5c-00012b69 | src/gfx/blittile.c:106-108 | 行為相同 | 原版 `TEST BL,0x8`，成立時圖塊編號加上 `data_fd2_graphics_bg_anim_flip_flag`（0x53A40）的 2 倍（`ADD ECX,ECX`）；src/ 以 `TILE_ATTR_ANIM_STEP_2`（0x08）測試、`tile_id += flag * 2`，uint32 加法，值相同。位元 0x10 與 0x04 兩邊都不測。 |
| 00012b6b-00012b6e | src/gfx/blittile.c:110 | 行為相同 | 原版 `TEST BL,0x80`／`JZ` 到收尾，位元 7 為 0 就返回、什麼都不畫；src/ 以 `TILE_ATTR_OVER_CHARS`（0x80）測試同一個旗標 byte（加過圖塊編號之後才測，旗標本身沒變）。 |
| 00012b74-00012b7e | src/gfx/blittile.c:112-114 | 行為相同 | 原版讀 `data_fd2_battle_scene_tile_gfx_ptr`（0x53A5D）、讀 `[起點 + 編號×4 + 0xA]` 的 32 位元位移、加回起點得圖塊影像位址（ECX）。src/ 的 `sizeof(tile_sheet_header) + (tile_id + 1) * 4` 是 6 + 4 + 編號×4，編譯器摺成同一個 `+0xA`；重建版是同樣的 `MOV EBX`／`MOV ECX,[EBX+EAX*4+0xA]`／`ADD ECX,EBX`。 |
| 00012b80-00012b98 | src/gfx/blittile.c:118-121 | 行為相同 | 原版讀 `data_fd2_battle_tile_map_anim_frame_counter`（0x53C1F），以它索引 `data_fd2_graphics_tile_anim_palette_phase_lookup`（0x51A97，`MOVZX` byte），再讀 `data_fd2_tile_anim_table_base`（0x53A6D）`+ 6 + 相位×4` 的位移、加回起點，存入框架 −8。這一段在 +3 byte 的比較之前、兩條繪製路徑都執行；src/ 把 `remap_table` 的計算放在分支之前，重建版同樣在這裡算出並存入 `[ESP]`，讀取的位置、寬度與順序相同。只有讀取，沒有副作用。 |
| 00012b9b-00012bb9 | src/gfx/blittile.c:124-125 | 行為相同 | 原版 `tile_y − origin_y` 後以移位與加減乘 0x2AC0（((d×5)×4 − d)×64×9）；src/ 的 `(tile_y - (int)origin_y) * (TILE_SIZE * WORK_AREA_PITCH)`，常數是 0x18 × 0x1C8 = 0x2AC0，重建版產生相同的移位序列。乘積只取低 32 bit 加進位址，號性不影響結果。 |
| 00012bbb-00012bc5 | src/gfx/blittile.c:123 | 行為相同 | 原版讀入口 +4 的 `buf`、加 0x8088、加列位移；src/ 的 `buf + WORK_AREA_VIEW_OFFSET + …`，`WORK_AREA_VIEW_OFFSET` 是 0x8088，重建版同樣是 `ADD EBX,0x8088`／`ADD EBX,EAX`。 |
| 00012bc7-00012bd4 | src/gfx/blittile.c:126 | 行為相同 | 原版 `tile_x − origin_x` 以 `IMUL` 乘 0x18 後加到上一段的和，EAX 是目的位址；src/ 乘 `TILE_SIZE`（0x18）後相加，32 位元加法的結果與相加順序無關。 |
| 00012bd6-00012be0 | src/gfx/blittile.c:129 | 行為相同 | 原版 `MOVZX` 讀格 +3 byte、`CMP EDX,0xff`／`JNZ`；src/ 把 `tile->range_mark`（+3，uint8）轉成 uint32 後與 `BATTLE_TILE_NOT_IN_RANGE`（0xFF）比較，重建版是同樣的 `MOVZX EDX,byte ptr [EDX+3]`／`CMP EDX,0xff`／`JNE`。改寫前的重建版以 `MOVSX` 讀、與 −1 比較，結果相同（只有 0xFF 相等），這次改成與原版相同的零擴展。 |
| 00012be2-00012bf5 | src/gfx/blittile.c:130 | 行為相同 | 原版依序推入 0x1C8、目的位址、圖塊影像位址，呼叫 `fd2_tile_blit_24x24_passthrough`（0x4DEDA），`ADD ESP,0xc` 清參數後收尾返回；src/ 的呼叫是（image, dst, `WORK_AREA_PITCH`），cdecl 由右至左推入，順序與值相同。 |
| 00012bf6-00012c05 | src/gfx/blittile.c:132-133 | 行為相同 | 原版依序推入框架 −8 的換色表位址、0x1C8、目的位址、圖塊影像位址，呼叫 `fd2_tile_blit_24x24_with_remap_table`（0x4DD52），`ADD ESP,0x10`；src/ 的呼叫是（image, dst, `WORK_AREA_PITCH`, remap_table），四個參數的順序與值相同。 |
| 00012c08-00012c0c | src/gfx/blittile.c:136-137 | 行為相同 | 原版 `ADD ESP,0x4`、`POP EBX`、`RET`（呼叫者清參數），是每條提早返回路徑與換色路徑共用的收尾；函式沒有回傳值，重建版的 `void` 函式結尾相同。 |
