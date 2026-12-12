# fd2_animate_phase_banner_slide_out

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f30a-0001f317 | src/anim/anicombt.c:1200-1206 | 行為相同 | 編譯器序言 `PUSH 0x2c`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX、ESI、EDI、EBP，沒有堆疊框架；唯一的 cdecl 堆疊參數 `banner_sprite_id` 留在堆疊（保存後為 [ESP+0x14]）。EBX 保存而本體不用（痕跡候選）。重建版的探測量、保存順序與指令相同 |
| 0001f318-0001f318 | src/anim/anicombt.c:1208 | 行為相同 | `MOV EBP,0x11`：`mosaic_size = 0x11` 放在 EBP，整個迴圈留在暫存器 |
| 0001f31d-0001f32a | src/anim/anicombt.c:1209 | 行為相同 | `PUSH 0xfa00`（`SCREEN_SIZE`）、`CALL 0x36D16`（malloc）、`ADD ESP,4` 由呼叫者清除，回傳的區塊存進 ESI（`frame_buf`）；沒有檢查 NULL，兩邊相同 |
| 0001f32c-0001f339 | src/anim/anicombt.c:1210 | 行為相同 | 由右而左推入 `SCREEN_SIZE`、0、EAX（剛配置的 `frame_buf`），`CALL 0x375C0`（memset）、`ADD ESP,0xC`；把整張畫格清成色盤索引 0，回傳值不用 |
| 0001f33c-0001f341 | src/anim/anicombt.c:1212 | 行為相同 | `MOV EDI,0x10` 是 `dim_amount = 0x10`（int32，放在 EDI），`JMP 0x1F3D0` 先跳到迴圈測試（for 迴圈的一般排列，本體沒有 continue） |
| 0001f346-0001f353 | src/anim/anicombt.c:1213-1214 | 行為相同 | 由右而左推入 `[0x53A49]`（fixup 指向 data_fd2_graphics_work_area_ptr，dword）、ESI（`frame_buf`）、EBP（`mosaic_size`），`CALL 0x4E809`（fd2_scroll_buffer_block_with_wrap，cdecl 3 個參數，第 1 個是馬賽克方塊邊長）、`ADD ESP,0xC`；沒有回傳值 |
| 0001f356-0001f378 | src/anim/anicombt.c:1215-1218 | 行為相同 | 推入 `[ESP+0x14]`（入口 +4 的 `banner_sprite_id`；保存 4 個暫存器後 ESP 為入口 −0x10）、0x56（列索引）、0x59（欄位移）、0x140（`SCREEN_PITCH`）、ESI（`(uint32)frame_buf`）、`[0x53A81]`（fixup 指向 data_fd2_ui_anim_sprite_sheet_ptr），`CALL 0x15F0E`（fd2_alloc_and_blit_indexed_sprite_chunk，cdecl 6 個參數）、`ADD ESP,0x18`；回傳的 save buffer（EAX）直接 `PUSH EAX`、`CALL 0x37416`（free）、`ADD ESP,4`，即 `save_buf` 立刻釋放 |
| 0001f37b-0001f39e | src/anim/anicombt.c:1219-1222 | 行為相同 | 同上一段，精靈索引改為固定的 0x51（`UI_SPRITE_PHASE_BANNER_RIGHT`，推入時就是 imm8 0x51），欄位移 0xA9、列索引 0x56；回傳的 save buffer 同樣立刻 free |
| 0001f3a1-0001f3ae | src/anim/anicombt.c:1223 | 行為相同 | 推入 EDI（`dim_amount`，int32 以 uint32 的 `brightness_subtract` 傳入，值 0～0x10，位元相同）、0xFF（`VGA_DAC_LAST_INDEX`）、0x10（`PHASE_BANNER_FADE_FIRST_INDEX`），`CALL 0x11D40`（fd2_set_vga_palette_range）、`ADD ESP,0xC`；寫 VGA DAC 埠的副作用在 callee 內，兩邊每畫格呼叫一次 |
| 0001f3b1-0001f3c1 | src/anim/anicombt.c:1224 | 行為相同 | 推入 `SCREEN_SIZE`、ESI（`frame_buf`）、0xA0000（`SCREEN_BASE`），`CALL 0x373C4`（memmove）、`ADD ESP,0xC`；回傳值不用 |
| 0001f3c4-0001f3cb | src/anim/anicombt.c:1225 | 行為相同 | `PUSH 1`、`CALL 0x17AA9`（fd2_wait_n_bios_ticks）、`ADD ESP,4`：每畫格等 1 個 BIOS tick |
| 0001f3ce-0001f3d2 | src/anim/anicombt.c:1212-1226 | 行為相同 | `DEC EBP` 是 `mosaic_size--`，`DEC EDI` 是 `dim_amount--`；`TEST EDI,EDI`／`JGE 0x1F346` 是有號的 `dim_amount >= 0`。`dim_amount` 從 0x10 起，本體共執行 17 次（0x10…0，`mosaic_size` 0x11…1），不會是 0 次。重建版同樣是 `TEST`／`JGE`（舊寫法 `-1 < (int32)fade_iter` 編成 `CMP EDI,-1`／`JG`，行為相同、指令不同，這次改成原版的指令） |
| 0001f3d8-0001f3de | src/anim/anicombt.c:1229 | 行為相同 | `PUSH ESI`、`CALL 0x37416`（free）、`ADD ESP,4`：迴圈後釋放 `frame_buf` 一次 |
| 0001f3e1-0001f406 | src/anim/anicombt.c:1231-1234 | 行為相同 | 由右而左推入 `[0x53AAD]`（fixup 指向 data_fd2_battle_view_window_origin_y）、`[0x53AA9]`（data_fd2_battle_view_window_origin_x）、8（`BATTLE_VIEW_ROWS`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`），`MOV EAX,[0x53A49]`、`ADD EAX,0x8088`（`(uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET`，32 位元整數加法）、`PUSH EAX`，`CALL 0x11EEE`（fd2_composite_battle_tile_map，cdecl 6 個參數）、`ADD ESP,0x18` |
| 0001f409-0001f409 | src/anim/anicombt.c:1235 | 行為相同 | `CALL 0x127A9`（fd2_composite_all_chars_overlay），沒有參數、不清堆疊 |
| 0001f40e-0001f426 | src/anim/anicombt.c:1237-1241 | 行為相同 | `XOR ESI,ESI` 是 `split_frame = 0`，`JMP 0x1F423` 先跳到測試；本體推入 `[ESP+0x14]`（`banner_sprite_id`）與 `IMUL EAX,ESI,0x19`（`split_frame * 0x19`，有號乘法，值 0～0x64），`CALL 0x1F42D`（fd2_render_phase_banner_frame）、`ADD ESP,8`，`INC ESI`；`CMP ESI,4`／`JLE` 是有號的 `split_frame <= 4`，共 5 次。舊寫法 `< 5` 編成 `CMP ESI,5`／`JL`，行為相同、指令不同，這次改成 `<= 4` 重現原版並在 src/ 註明位址 |
| 0001f428-0001f42c | src/anim/anicombt.c:1242 | 行為相同 | 依序 `POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`（不帶 byte 數，呼叫者清除參數），沒有回傳值；全域寫入只在 callee 內 |
