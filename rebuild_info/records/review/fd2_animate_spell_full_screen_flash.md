# fd2_animate_spell_full_screen_flash

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001cac7-0001cad2 | src/anim/anicombt.c:278-286 | 行為相同 | `PUSH 0x24`、`CALL __CHK` 是編譯器的堆疊探測序言，不讀參數；之後保存 EBX、ESI。四個參數都是 cdecl 堆疊參數（呼叫者以 `ADD ESP,0x10` 清除）；本體只讀入口 +0xC 與 +0x10，caster_idx 與 spell_id 從未讀取，src/ 以 `(void)` 標示不用，不產生指令 |
| 0001cad3-0001cae8 | src/anim/anicombt.c:288-291 | 行為相同 | 由右到左推入 `PORTRAIT_SHEET_SPELL_FLASH_A`（0x4A）、入口 +0x10 的 target_idx_array、入口 +0xC 的 target_count（ESP 為入口 −0xC／−0x10，`[ESP+0x1C]` 即兩個參數）、`[0x53A49]`（fixup 指向 `data_fd2_graphics_work_area_ptr`），呼叫 0x1CB94 fd2_composite_chars_with_spell_effect_overlay（cdecl 4 個參數，`ADD ESP,0x10` 清除）；回傳值不用 |
| 0001caeb-0001caf8 | src/anim/anicombt.c:293-294 | 行為相同 | `PUSH 0x25680`（`WORK_AREA_SIZE`）、`CALL` 0x36D16 malloc、`ADD ESP,4`；回傳值存進 ESI（image_b），之後只當指標加位移與傳給 free 用，不檢查 NULL，src/ 也不檢查 |
| 0001cafa-0001cb0a | src/anim/anicombt.c:295-297 | 行為相同 | 推入 `PORTRAIT_SHEET_SPELL_FLASH_B`（0x4B）、入口 +0x10、入口 +0xC（ESP 偏移同上一段）、EAX（malloc 的回傳值，與 ESI 相同），再呼叫 fd2_composite_chars_with_spell_effect_overlay，`ADD ESP,0x10` |
| 0001cb0d-0001cb0f | src/anim/anicombt.c:300 | 行為相同 | EBX（cycle）清 0 後跳到 0x1CB7A 的條件；0 < 4，迴圈至少執行一次，共 4 次 |
| 0001cb11-0001cb44 | src/anim/anicombt.c:301-304 | 行為相同 | 由右到左推入 `BATTLE_VIEW_HEIGHT`（0xC0）、`BATTLE_VIEW_WIDTH`（0x138）、`WORK_AREA_PITCH`（0x1C8）、`[0x53A49]` + `WORK_AREA_VIEW_OFFSET`（0x8088，以 MOV/ADD 算出）、`SCREEN_PITCH`（0x140）、`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`（0xA0504），呼叫 0x11EB0 fd2_blit_rectangle（cdecl 6 個參數，`ADD ESP,0x18`）；接著 `PUSH 0x5A`、`CALL` 0x375B2 delay、`ADD ESP,4`，src/ 寫成十進位 90 |
| 0001cb47-0001cb76 | src/anim/anicombt.c:305-308 | 行為相同 | 同上一段，第 3 個參數改為 `LEA EAX,[ESI+0x8088]`，即 image_b + `WORK_AREA_VIEW_OFFSET`；之後同樣 delay(90) |
| 0001cb79-0001cb7d | src/anim/anicombt.c:300 | 行為相同 | `INC EBX`、`CMP EBX,4`、`JL 0x1CB11`：有號比較，cycle 是 int、從 0 數到 3，執行 4 輪 |
| 0001cb7f-0001cb86 | src/anim/anicombt.c:311-312 | 行為相同 | `PUSH 0`、呼叫 0x11CAC fd2_composite_battle_frame（cdecl 1 個參數，`ADD ESP,4`）；參數 0 表示要推進調色盤循環動畫 |
| 0001cb89-0001cb8f | src/anim/anicombt.c:313-314 | 行為相同 | `PUSH ESI`、`CALL` 0x37416 free，再 `JMP 0x14B72` 進入與 fd2_collect_unmarked_tile_positions 共用的收尾（`ADD ESP,4` 丟掉 free 的參數、`POP ESI`、`POP EBX`、`RET`，此時 ESP 同為入口 −0xC）；重建版是自己的收尾，沒有回傳值，兩個呼叫者不讀 EAX |
