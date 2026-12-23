# fd2_animate_spell_overlay_blink

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001cd17-0001cd28 | src/anim/anicombt.c:338-342、362 | 行為相同 | `PUSH 0x54`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x28`（ESP 為入口 −0x38）：[ESP] 起 30 byte 的 `color_base` 對齊成 32，[ESP+0x20] 是 `snapshot`，[ESP+0x24] 是 `dst_addr`，重建版的探測值、框架與三者的位置相同。`MOV EBP,[ESP+0x40]` 取第 2 個堆疊參數 `spell_id`，之後不變。第 1 個參數 `caster_idx` 本體不讀（src/ 的 `(void)caster_idx`）。cdecl 四個堆疊參數、呼叫者清除，與 anim.h 的原型相符；沒有回傳值。全函式兩邊都是 133 條指令，唯一的差別是 0x1CDC6 與 0x1CDC8 的先後（見該段） |
| 0001cd2c-0001cd3a | src/anim/anicombt.c:353-360 | 行為相同 | `MOV ECX,7`、`MOV EDI,ESP`、`MOV ESI,0x52006`、`REP MOVSD`、`MOVSW`：資料區 30 byte 複製到 [ESP]～[ESP+0x1D]，在第一個呼叫之前。src/ 是帶 30 個初值的區域陣列（詞彙補充請求第 52 則），重建版以同樣五條指令複製本檔資料段中的初值；初值與 0x52006 起 30 byte 逐 byte 相同（`20`×4、`08`×4、`c8`、`08`×5、`10`×4、`08`×2、`10`×3、`08`×2、`10`×3、`08`×2）。[ESP+0x1E]、[ESP+0x1F] 兩邊都沒有讀寫 |
| 0001cd3c-0001cd5e | src/anim/anicombt.c:364-365 | 行為相同 | `malloc(0x25680)`（`WORK_AREA_SIZE`，0x36D16），結果存 [ESP+0x20]，不檢查 NULL；`memmove(snapshot, [0x53a49] data_fd2_graphics_work_area_ptr, 0x25680)`（0x373C4），參數順序與呼叫者清除相同 |
| 0001cd61-0001cd63 | src/anim/anicombt.c:367 | 行為相同 | `XOR ESI,ESI`（`frame` = 0）、`JMP 0x1CD9C` 先到測試 |
| 0001cd65-0001cd98 | src/anim/anicombt.c:416-419 | 行為相同 | 內層迴圈結束後：推入 0xC0、0x138、0x1C8、`[0x53a49]` + 0x8088、0x140、0xA0504 呼叫 `fd2_blit_rectangle`（0x11EB0），依序是 `BATTLE_VIEW_HEIGHT`、`BATTLE_VIEW_WIDTH`、`WORK_AREA_PITCH`、`WORK_AREA_VIEW_OFFSET`、`SCREEN_PITCH`、`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`，`ADD ESP,0x18`；再 `fd2_wait_n_bios_ticks(1)`（0x17AA9）。工作區指標每格重讀 |
| 0001cd9b-0001cd9f | src/anim/anicombt.c:367 | 行為相同 | `INC ESI`；`CMP ESI,0xA`、`JGE`（有號）到 0x1CEB9：固定 10 格 |
| 0001cda5-0001cdb9 | src/anim/anicombt.c:368 | 行為相同 | `memmove([0x53a49], snapshot, 0x25680)`：每格先把工作區還原成快照 |
| 0001cdbc-0001cdbe | src/anim/anicombt.c:370 | 行為相同 | `XOR EDI,EDI`（`i` = 0）、`JMP 0x1CE02` 先到測試 |
| 0001cdc0-0001cdc0 | src/anim/anicombt.c:402-403 | 行為相同 | `ADD EBX,[0x53c0b]`：待命畫格計數不是 3 的那一支，`sprite` 加上 `data_fd2_graphics_chapter_ambient_palette_anim_idx` |
| 0001cdc6-0001cdd1 | src/anim/anicombt.c:406-409 | 行為相同 | `MOV EAX,EBX`、`MOV EDX,[0x53a61]`、`MOV EBX,[EDX+EAX*4]`、`ADD EBX,EDX`：`data_fd2_portrait_sprite_cache` 開頭位移表第 `sprite` 項（dword）加上快取起點，32 位元環繞加法。指令差別（行為相同）：重建版 `MOV EDX,[0x53a61]` 在 `MOV EAX,EBX` 之前，其餘相同；兩條讀寫的暫存器與記憶體互不相關，先後不影響任何值，指令條數相等。試過而仍相反的寫法：索引先存進另一個變數、加號兩邊對調、指標改成 `uint32` 或 `int32 *`、分成兩個敘述 |
| 0001cdd3-0001cdfe | src/anim/anicombt.c:411-413 | 行為相同 | 由右到左推入：`7 - frame % 8`（`MOV ECX,8`、`SAR EDX,0x1F`、`IDIV` 有號取餘數，`frame` 為 0～9，得 7、6、5、4、3、2、1、0、7、6）；`MOVZX EAX,byte [ESP+EBP+4]` 即 `color_base[spell_id]` 零延伸，沒有範圍檢查；0x1C8（`WORK_AREA_PITCH`）；`dst_addr`；`sprite`。呼叫 `fd2_tile_blit_24x24_with_tint_offset`（0x4DC34），`ADD ESP,0x14` |
| 0001ce01-0001ce06 | src/anim/anicombt.c:370、385 | 行為相同 | `INC EDI`（`i++`，`continue` 也跳到這裡）；`CMP EDI,[ESP+0x44]`、`JGE`：有號比較 `i < (int)target_count`，`target_count` ≤ 0 時內層 0 次，仍照樣複製畫面與等待 |
| 0001ce0c-0001ce2d | src/anim/anicombt.c:371-377 | 行為相同 | 第 4 個參數 `target_idx_array` 加 `i` 讀 1 byte 零延伸，×5、`SHL 4` 得 ×0x50（`runtime_char` 的大小），加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`；`MOVZX` 讀 +0 `pos_x`、+1 `pos_y`、+2 `sprite_slot`，三個都在視窗檢查之前讀，重建版的暫存器與先後相同 |
| 0001ce31-0001ce62 | src/anim/anicombt.c:379-386 | 行為相同 | x：`[0x53aa9]` `data_fd2_battle_view_window_origin_x` 減 1，`JL`（有號）跳到 0x1CE01；原點加 `[0x51a87]` 寬，`JG` 跳走。y：`[0x53aad]` 原點減 1，`JL`；原點加 `[0x51a8b]` 高再加 1，`JG`。四個都是有號比較，與 src/ 的 `(int)` 轉型相符，順序與短路相同；被裁掉的目標不畫 |
| 0001ce64-0001ce9d | src/anim/anicombt.c:388-395 | 行為相同 | `(pos_x − origin_x) × 0x18` 加（`[0x53a49]` + 0x8088），再加 `(pos_y − origin_y) × 0x2AC0`（`TILE_SIZE * WORK_AREA_PITCH`，以移位與加減展開）、減 0xAB0（`6 * WORK_AREA_PITCH`），存 [ESP+0x24]。32 位元環繞運算；和累加在 ECX，src/ 因此以 byte 指標分兩個敘述寫，重建版逐條相同 |
| 0001cea1-0001ceb4 | src/anim/anicombt.c:397-401 | 行為相同 | `IMUL EBX,EBX,0xC`（`FACING_COUNT * CHAR_SPRITE_FRAMES_PER_FACING`）；`CMP dword [0x53c0b],3`（`CHAR_SPRITE_FRAMES_PER_FACING`，只比相等）、`JNZ` 到 0x1CDC0 的 else 支；等於 3 時 `ADD EBX,2`、`JMP 0x1CDC6` 跳過加計數。沒有加面向，固定是面向 0 |
| 0001ceb9-0001cee1 | src/anim/anicombt.c:422-424 | 行為相同 | 結束時把快照（[ESP+0x20] + 0x8088）複製到畫面，其餘五個參數與迴圈中相同 |
| 0001cee4-0001cee8 | src/anim/anicombt.c:425-426 | 行為相同 | 推入 [ESP+0x20]（`snapshot`）後 `JMP 0x1C4BC`：與 `fd2_animate_status_effect_overlay_flicker` 共用的結尾（`CALL free`、`ADD ESP,4`、`ADD ESP,0x28`、還原 EBP、EDI、ESI、EBX、`RET`）。兩個函式在同一個檔，重建版同樣編成跳進該函式結尾的 `JMP`。工作區不還原，最後一格的圖像留在工作區 |
