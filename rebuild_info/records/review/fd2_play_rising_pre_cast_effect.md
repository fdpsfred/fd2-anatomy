# fd2_play_rising_pre_cast_effect

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002189a-000218ab | src/spell/spellcin.c:175-181 | 行為相同 | 入口 `PUSH 0x38`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,8`（圓心的兩個座標）。cdecl、三個堆疊參數在入口 +4（施法者索引）、+8（半徑，放 ESI）、+0xC（每格的半徑增量），呼叫者清除 |
| 000218af-000218d3 | src/spell/spellcin.c:183-184 | 行為相同 | 第 1 個參數 ×0x50 加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`；`MOVZX EDX,byte [EAX]`（`pos_x`，零延伸）減 `[0x53aa9]` `data_fd2_battle_view_window_origin_x`、`IMUL` 0x18（`TILE_SIZE`）、加 0xC，存 `[ESP]` |
| 000218d6-000218e6 | src/spell/spellcin.c:185-186 | 行為相同 | `MOVZX EAX,byte [EAX+1]`（`pos_y`）減 `[0x53aad]` `data_fd2_battle_view_window_origin_y`、`IMUL` 0x18、加 0x12，存 `[ESP+4]`；單位紀錄的位址只算一次，重建版相同 |
| 000218ea-000218f7 | src/spell/spellcin.c:188 | 行為相同 | `PUSH 0x25680`（`WORK_AREA_SIZE`）呼叫 malloc（0x36D16），結果放 EBP；不檢查是否為 0 |
| 000218f9-00021919 | src/spell/spellcin.c:189-192 | 行為相同 | 推入 `[0x53aad]`、`[0x53aa9]`、8（`BATTLE_VIEW_ROWS`）、0xD（`BATTLE_VIEW_COLS`）、0x1C8（`WORK_AREA_PITCH`）、EAX + 0x8088（`WORK_AREA_VIEW_OFFSET`）呼叫 fd2_composite_battle_tile_map（0x11EEE，cdecl 六個參數）：背景畫進剛配置的緩衝區 |
| 0002191c-0002191e | src/spell/spellcin.c:194 | 行為相同 | `XOR EBX,EBX`、`JMP 0x21993` 先到測試 |
| 00021920-0002192c | src/spell/spellcin.c:196 | 行為相同 | EDX = `[0x53a6d]` `data_fd2_graphics_palette_remap_tables_base`；`MOV EDI,[EDX+EAX*4+6]`（第 EBX 項位移，dword）、`ADD EDI,EDX` |
| 0002192e-0002193f | src/spell/spellcin.c:197 | 行為相同 | 推入 0x25680、EBP、`[0x53a49]` `data_fd2_graphics_work_area_ptr` 呼叫 memmove（0x373C4）：背景複製回工作區 |
| 00021942-0002195a | src/spell/spellcin.c:198 | 行為相同 | 推入 EDI、0xC0（`BATTLE_VIEW_HEIGHT`）、0、0xC、ESI（半徑）、`[ESP+0x18]` 兩次（依序是 `[ESP+4]` 的 y 與 `[ESP]` 的 x）呼叫 fd2_render_circle_anim_row（0x219AD，cdecl 七個參數） |
| 0002195d-0002195d | src/spell/spellcin.c:199 | 行為相同 | 呼叫 fd2_composite_all_chars_overlay（0x127A9，沒有參數） |
| 00021962-0002198b | src/spell/spellcin.c:200-202 | 行為相同 | 推入 0xC0、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8、`[0x53a49]` + 0x8088、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`）呼叫 fd2_blit_rectangle（0x11EB0，cdecl 六個參數） |
| 0002198e-00021996 | src/spell/spellcin.c:194、203-204 | 行為相同 | `ADD ESI,[ESP+0x24]`（半徑加第 3 個參數）、`INC EBX`、`CMP EBX,0xa`、`JL 0x21920`（有號）：固定 10 格，格與格之間沒有等待 |
| 00021998-000219a8 | src/spell/spellcin.c:206-208 | 行為相同 | 以 EBP 呼叫 free（0x37416）；`PUSH 0` 呼叫 fd2_composite_battle_frame（0x11CAC）；`JMP 0x10B43`：fd2_noop_stub_b43 的結尾（`ADD ESP,4` 清掉參數、`ADD ESP,8`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`）。重建版是自己的同一組指令、少一條 `JMP`（`tests/timing/shared_epilogue.tsv`）；其餘指令條數與原版相同，只差暫存器名稱 |
