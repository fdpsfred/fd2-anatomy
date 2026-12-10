# fd2_render_status_screen_static_layout

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00017eef-00017ef9 | src/gfx/rndstat.c:126-128 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK` 是編譯器的堆疊探測；只保存 EBX，沒有堆疊上的區域變數。cdecl、兩個堆疊參數在入口 +4（單位索引）、+8（目的緩衝區），呼叫者清除 |
| 00017efa-00017efa | src/gfx/rndstat.c:130 | 行為相同 | `MOV dword [0x53c67],0xc88`：`data_fd2_dialog_active_portrait_blit_offset` 寫入 10 × 0x140 + 8（`PIXEL_ADDR(0, SCREEN_PITCH, 8, 10)`） |
| 00017f04-00017f30 | src/gfx/rndstat.c:131-135 | 行為相同 | 第 1 個參數 ×0x50（`SHL 2`、`ADD`、`SHL 4`）加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`，`MOVZX EAX,byte [EBX+EAX+7]` 零延伸讀 `form_id`；推入它、`[0x53a85]` `data_fd2_portrait_sprite_buf_ptr`、0x51A70（"DATO.DAT"）呼叫 fd2_load_dat_resource（0x111BA，cdecl 三個參數），EAX 寫回 `[0x53a85]`。重建版把索引先放 EAX 再複製到 EBX（原版相反），條數相同 |
| 00017f35-00017f38 | src/gfx/rndstat.c:137-138 | 行為相同 | `MOVZX EBX,byte [EAX]`、`ADD EBX,EAX`：資源第 1 個 byte（零延伸）加資源位址，放 EBX |
| 00017f3a-00017f50 | src/gfx/rndstat.c:140-141 | 行為相同 | 推入 5、5（`PORTRAIT_FRAME_CELLS` 兩次）、7（`PORTRAIT_FRAME_TOP_ROW`）、5、0x140（`SCREEN_PITCH`）、第 2 個參數（`[ESP+0x20]`）呼叫 fd2_assemble_dialog_frame_layered（0x168B6，cdecl 六個參數） |
| 00017f53-00017f69 | src/gfx/rndstat.c:143-144 | 行為相同 | 推入 0x140、EBX、第 2 個參數加 `[0x53c67]`（剛寫入的 0xC88，從記憶體重讀）呼叫 fd2_dialog_sprite_blit_normal（0x4E8AF，cdecl 三個參數） |
| 00017f6c-00017f8a | src/gfx/rndstat.c:146-149 | 行為相同 | `MOV EBX,[0x53a81]`（`data_fd2_ui_anim_sprite_sheet_ptr`）、`ADD EBX,[EBX+0x56]`：精靈表位址加它 +0x56 的 dword；推入 0x140、EBX、第 2 個參數 + 0x91C（7 × 0x140 + 0x5C）呼叫 fd2_dialog_sprite_blit_normal。同一個暫存器接續當三個精靈位址，src/ 是同一個區域變數 |
| 00017f8d-00017fab | src/gfx/rndstat.c:151-154 | 行為相同 | 同上，位移表項目在 +0x5A，目的是第 2 個參數 + 0x7585（94 × 0x140 + 5） |
| 00017fae-00017fbf | src/gfx/rndstat.c:156-157 | 行為相同 | 推入第 2、第 1 個參數呼叫 fd2_render_full_char_stat_panel（0x17FC0，cdecl 兩個參數）；`POP EBX`、`RET` |
