# fd2_paint_char_sprite_at_world_with_mode

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001da16-0001da24 | src/gfx/rndscene.c:615-628 | 行為相同 | 入口 `PUSH 0x28`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,4` 配置一個區域槽（[ESP] 是 `walk_phase`），其餘區域變數都在暫存器：ESI `pos_x`、EBP `pos_y`、EDI `sprite_slot`、EDX `facing`、ECX `walk_step`、EBX `frame`。cdecl、五個堆疊參數，ESP 為入口 −0x14，參數在 [ESP+0x18]～[ESP+0x28]；沒有回傳值（呼叫者不讀 EAX）。重建版整個函式的指令序列與暫存器和原版相同，只有結尾不同：重建版是自己的一份，原版跳到 0x22BBE |
| 0001da27-0001da3b | src/gfx/rndscene.c:631 | 行為相同 | [ESP+0x20] 是第 3 個參數（入口 +0xC）`char_idx`；×4、加回、×16 得 `char_idx` × 0x50（`sizeof(runtime_char)`），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr` |
| 0001da3d-0001da50 | src/gfx/rndscene.c:632-636 | 行為相同 | 在視窗判斷之前依 +0～+4 的順序讀出 `pos_x`、`pos_y`、`sprite_slot`、`facing`、`walk_phase`（存 [ESP]），五個都是 `MOVZX` 零擴展的 uint8 欄位。不讀 +5 的 `flags` 與 +0x26 的麻痺回合數 |
| 0001da53-0001da90 | src/gfx/rndscene.c:638-645 | 行為相同 | 四個有號比較：`pos_x` < 0x53AA9 − 1（`DEC`、`JL`）、`pos_x` > 0x53AA9 + 0x51A87（`JG`）、`pos_y` < 0x53AAD − 1（`JL`）、`pos_y` > 0x53AAD + 0x51A8B + 1（`INC`、`JG`），任一成立就跳到 0x22BBE 返回，不改變任何狀態。src/ 把右邊轉成 int32 後比較，重建版四個都是有號跳躍；邊界值本身（原點 − 1、原點 + 寬、原點 + 高 + 1）都不返回 |
| 0001da96-0001dabc | src/gfx/rndscene.c:649-657 | 行為相同 | `TEST EDX,EDX`、`CMP EDX,1`、`CMP EDX,2` 依面向把每一相位的位移放進 ECX：0 是列距（[ESP+0x1C]）`SHL 2`、1 是 −4、2 是列距 `NEG` 後跳回同一條 `SHL`（0x1DABA 到 0x1DA9E）、其他值是 4。src/ 的 `FACING_DOWN`、`FACING_LEFT`、`FACING_UP`、`else` 順序相同，`(0 - dst_stride) << 2` 是 32 位元環繞運算，與 `NEG`、`SHL` 的結果相同 |
| 0001dac1-0001dacf | src/gfx/rndscene.c:659-663 | 行為相同 | `CMP dword ptr [ESP],0`：`walk_phase` 為 0 時取 0x53C0B `data_fd2_graphics_chapter_ambient_palette_anim_idx`，否則取 0x53C07 `data_fd2_graphics_chapter_walk_anim_alt_palette_idx`，都讀 dword 到 EBX（`frame`） |
| 0001dad5-0001dada | src/gfx/rndscene.c:664-666 | 行為相同 | `CMP EBX,3`、`JNZ`：計數 3 換成畫格 1，相等比較，沒有號性問題。src/ 的 `CHAR_SPRITE_FRAMES_PER_FACING` 是 3 |
| 0001dadf-0001daeb | src/gfx/rndscene.c:672-673 | 行為相同 | EDI × 0xC（`sprite_slot` × 4 個面向 × 3 畫格）；EDX × 3（×4 減 1）加 EDI 加 EBX，索引在 EAX。src/ 的索引存回 `facing`，之後不再當面向使用，與原版相同（EDX 隨後被 0x1DAED 覆寫） |
| 0001daed-0001daf6 | src/gfx/rndscene.c:674-675 | 行為相同 | 0x53A61 `data_fd2_portrait_sprite_cache` 開頭位移表的第 EAX 個 dword（`[EDX+EAX*4]`），加回快取起點得 RLE 串流位址（`sprite_ptr`，留在 EAX） |
| 0001daf8-0001db27 | src/gfx/rndscene.c:679-682 | 行為相同 | `pos_y` 減 0x53AAD、乘列距、`IMUL 0x18` 放 EBX；`dst_buf`（[ESP+0x18]）減列距 × 6，加上 EBX；`pos_x` 減 0x53AA9 後 `IMUL 0x18` 加進去；最後加上 [ESP]（`walk_phase`）乘 ECX（`walk_step`），結果在 EDX（`dst`）。全部是 32 位元環繞的加減乘，負的差值（視窗外一格）得負的位移；src/ 混用有號與無號只影響型別，不影響低 32 位元的結果 |
| 0001db29-0001db3e | src/gfx/rndscene.c:684-685 | 行為相同 | `CMP dword ptr [ESP+0x24],0`：第 4 個參數 `mode` 是 `CHAR_SPRITE_PAINT_NORMAL` 時由右到左推入列距、`dst`、`sprite_ptr`，呼叫 0x4DEDA `fd2_tile_blit_24x24_passthrough`（cdecl 三個參數），`ADD ESP,0xC` 後跳到結尾；重建版這條 `JMP` 也在，跳到自己的結尾 |
| 0001db43-0001db60 | src/gfx/rndscene.c:686-689 | 行為相同 | `mode` 是 2（`CHAR_SPRITE_PAINT_SILHOUETTE`）時推入第 5 個參數 `color`、列距、`dst`、`sprite_ptr`，呼叫 0x4DDD7 `fd2_tile_blit_24x24_solid_color`（cdecl 四個參數，不讀第 4 個，填色取自列距的低 byte）；其他值以 `JNZ` 直接到結尾、不畫。最後的 `JMP 0x22BBE` 進入 `fd2_composite_battle_frame_zero` 本體內的結尾（`ADD ESP,4`、還原 EBP、EDI、ESI、EBX、`RET`）；重建版的結尾是自己的同一組指令，少這一條 `JMP`（`tests/timing/shared_epilogue.tsv`） |
