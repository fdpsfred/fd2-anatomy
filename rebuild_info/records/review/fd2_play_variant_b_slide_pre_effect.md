# fd2_play_variant_b_slide_pre_effect

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021eb1-00021ec2 | src/spell/spellcin.c:486-492 | 行為相同 | 入口 `PUSH 0x34`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,8`（色彩對應表指標與圓心 x）。cdecl、兩個堆疊參數在入口 +4（半徑，放 ESI）、+8（每格的半徑增量），呼叫者清除 |
| 00021ec6-00021edb | src/spell/spellcin.c:494-495 | 行為相同 | `IMUL EAX,[0x53ab9],0x18`（`data_fd2_battle_cursor_screen_x` × `TILE_SIZE`）加 0xC 存 `[ESP+4]`；`IMUL EBP,[0x53abd],0x18`（`data_fd2_battle_cursor_screen_y`）加 0x10 放 EBP |
| 00021ede-00021eeb | src/spell/spellcin.c:497 | 行為相同 | `PUSH 0x25680`（`WORK_AREA_SIZE`）呼叫 malloc（0x36D16），結果放 EDI；不檢查是否為 0 |
| 00021eed-00021f0d | src/spell/spellcin.c:498-501 | 行為相同 | 推入 `[0x53aad]`、`[0x53aa9]`、8、0xD、0x1C8、EAX + 0x8088 呼叫 fd2_composite_battle_tile_map（0x11EEE，cdecl 六個參數） |
| 00021f10-00021f15 | src/spell/spellcin.c:503 | 行為相同 | `MOV EBX,9`、`JMP 0x21F8F` 先到測試 |
| 00021f17-00021f25 | src/spell/spellcin.c:505 | 行為相同 | EDX = `[0x53a6d]` `data_fd2_graphics_palette_remap_tables_base`；`MOV EAX,[EDX+EAX*4+6]`、`ADD EAX,EDX`，存 `[ESP]` |
| 00021f28-00021f39 | src/spell/spellcin.c:506 | 行為相同 | 推入 0x25680、EDI、`[0x53a49]` `data_fd2_graphics_work_area_ptr` 呼叫 memmove（0x373C4） |
| 00021f3c-00021f51 | src/spell/spellcin.c:507 | 行為相同 | 推入 `[ESP]`（對應表）、0xC0（`BATTLE_VIEW_HEIGHT`）、0、ESI（半徑）、EBP（圓心 y）、`[ESP+0x18]`（圓心 x）呼叫 fd2_render_filled_circle_band_anim（0x22046，cdecl 六個參數） |
| 00021f54-00021f7d | src/spell/spellcin.c:508-510 | 行為相同 | 推入 0xC0、0x138、0x1C8、`[0x53a49]` + 0x8088、0x140、0xA0504 呼叫 fd2_blit_rectangle（0x11EB0，cdecl 六個參數） |
| 00021f80-00021f91 | src/spell/spellcin.c:503、511-513 | 行為相同 | `ADD ESI,[ESP+0x20]`（半徑加第 2 個參數）；`PUSH 5` 呼叫 delay（0x375B2，毫秒）；`DEC EBX`、`TEST EBX,EBX`、`JG 0x21F17`（有號）：EBX 從 9 到 1，共 9 格 |
| 00021f93-00021f9d | src/spell/spellcin.c:514 | 行為相同 | `PUSH 0xc8` 呼叫 delay：200 毫秒 |
| 00021fa0-00021fa9 | src/spell/spellcin.c:516-517 | 行為相同 | `SUB ESI,[ESP+0x20]`：半徑退回最後一格畫出的值；`MOV EBX,3`、`JMP 0x2201F` 先到測試 |
| 00021fab-00021fb9 | src/spell/spellcin.c:518 | 行為相同 | 與 0x21F17-0x21F25 相同：第 EBX 張對應表的位址存 `[ESP]` |
| 00021fbc-00021fcd | src/spell/spellcin.c:519 | 行為相同 | memmove，參數與第一個迴圈相同 |
| 00021fd0-00021fe5 | src/spell/spellcin.c:520 | 行為相同 | fd2_render_filled_circle_band_anim，參數與第一個迴圈相同；半徑在這個迴圈不變 |
| 00021fe8-00022011 | src/spell/spellcin.c:521-523 | 行為相同 | fd2_blit_rectangle，參數與第一個迴圈相同 |
| 00022014-00022022 | src/spell/spellcin.c:517、524-525 | 行為相同 | `PUSH 5` 呼叫 delay；`INC EBX`、`CMP EBX,0xa`、`JL 0x21FAB`（有號）：EBX 從 3 到 9，共 7 格 |
| 00022024-00022041 | src/spell/spellcin.c:527-530 | 行為相同 | 以 EDI 呼叫 free（0x37416）；`PUSH 0` 呼叫 fd2_composite_battle_frame（0x11CAC）、`ADD ESP,4`；`PUSH 0xc8` 呼叫 delay；`JMP 0x10B43`：fd2_noop_stub_b43 的結尾（`ADD ESP,4` 清掉 delay 的參數、`ADD ESP,8`、四個 `POP`、`RET`）。重建版同樣以一條 `JMP` 進入同一個檔中 fd2_play_rising_pre_cast_effect 的相同結尾，條數與原版相同（逐次呼叫計數相等，`tests/timing/spell_pre_cast_effects.md`） |
