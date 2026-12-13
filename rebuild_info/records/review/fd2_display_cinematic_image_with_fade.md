# fd2_display_cinematic_image_with_fade

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f73f-0001f749 | src/anim/anicine.c:152-155 | 行為相同 | `PUSH 0x20`／`CALL __CHK` 是編譯器的堆疊探測序言，src/ 不寫；`PUSH EBX` 保存 EBX，之後 ESP 為入口 −4。沒有配置區域框架，`image_buf` 只留在 EAX。cdecl 四個堆疊參數（入口 +4 `image1_idx`、+8 `palette_idx`、+0xC `src_buf`、+0x10 `row_idx`），唯一呼叫者以 `ADD ESP,0x10` 清除，與宣告的順序一致 |
| 0001f74a-0001f760 | src/anim/anicine.c:158-159 | 行為相同 | 呼叫 0x1F882 `fd2_play_palette_fade_to_black`；推入 0xFA00 `SCREEN_SIZE`、0、0xA0000 `SCREEN_BASE`，呼叫 0x375C0 `memset`，`ADD ESP,0xC` 清除，回傳值不用 |
| 0001f763-0001f77a | src/anim/anicine.c:160-162 | 行為相同 | [ESP+0xC] 即入口 +8 的 `palette_idx`、[0x53A65] `data_fd2_vga_palette_data_ptr` 的舊值、0x51A4D `data_fd2_string_resource_filename_fdother_dat`，依 src/ 的參數順序由右而左推入；呼叫 0x111BA `fd2_load_dat_resource`，`ADD ESP,0xC` 後把 EAX 寫回 [0x53A65]（dword） |
| 0001f77f-0001f78f | src/anim/anicine.c:163-164 | 行為相同 | [ESP+8] 即入口 +4 的 `image1_idx`、0、0x51A4D 推入後呼叫 0x111BA `fd2_load_dat_resource`，`ADD ESP,0xC`；回傳值只留在 EAX（`image_buf`），沒有寫入全域，之後也不釋放 |
| 0001f792-0001f7a8 | src/anim/anicine.c:165-166 | 行為相同 | 推入 −1 `RLE_PALETTE_OP_PASSTHROUGH`、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`、0（y）、0（x）、EAX（`image_buf`），呼叫 0x4E63D `fd2_rle_blit_sprite`，`ADD ESP,0x18` 清除，回傳值不用 |
| 0001f7ab-0001f7c4 | src/anim/anicine.c:167-170 | 行為相同 | 呼叫 0x1F525 `fd2_play_palette_fade_in`；推入 1 呼叫 0x17AA9 `fd2_wait_n_bios_ticks`、`ADD ESP,4`；推入 6 再呼叫 0x17AA9、`ADD ESP,4`；呼叫 0x1F882 `fd2_play_palette_fade_to_black`。四個呼叫依序各一次，沒有條件 |
| 0001f7c9-0001f7de | src/anim/anicine.c:173-175 | 行為相同 | 推入 0x65 `FDOTHER_ATTRACT_SCROLL_PALETTE`、[0x53A65] 的舊值、0x51A4D，呼叫 0x111BA `fd2_load_dat_resource`，`ADD ESP,0xC` 後把 EAX 寫回 [0x53A65] |
| 0001f7e3-0001f814 | src/anim/anicine.c:176-178 | 行為相同 | 推入 0xC8 `SCREEN_HEIGHT`、0x140 `SCREEN_WIDTH`、0x140 `SCREEN_PITCH`（來源列距）；三次推入後 ESP 為入口 −0x10，[ESP+0x20] 是入口 +0x10 的 `row_idx`，SHL 2、ADD、SHL 6 得 ×0x140，在 32 位元上做，結果與 `(uint32)row_idx * SCREEN_PITCH` 相同（有號或無號乘法的低 32 位元一樣），再加 [ESP+0x1C] 即入口 +0xC 的 `src_buf`；推入結果、0x140 `SCREEN_PITCH`、0xA0000 `SCREEN_BASE`，呼叫 0x11EB0 `fd2_blit_rectangle`，六個參數順序與 src/ 相同，`ADD ESP,0x18` 清除 |
| 0001f817-0001f81d | src/anim/anicine.c:179-180 | 行為相同 | 呼叫 0x1F525 `fd2_play_palette_fade_in`；`POP EBX` 恢復、不帶位元組數的 `RET`，沒有設定 EAX，與 void 返回相同。整個函式沒有條件跳躍或迴圈，全域寫入只有兩次 [0x53A65] |
