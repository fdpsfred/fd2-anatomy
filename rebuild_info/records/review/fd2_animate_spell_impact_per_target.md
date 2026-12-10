# fd2_animate_spell_impact_per_target

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001c4cc-0001c4dd | src/anim/anicombt.c:126-153 | 行為相同 | 入口 `PUSH 0xa0`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x74`（三個 33 byte 的區域陣列各佔 0x24，加備份緩衝區指標與精靈位址）。cdecl、四個堆疊參數：第 1 個（施法者索引）不讀，第 2 個（法術編號）放 EBP，第 3 個（目標數）、第 4 個（目標索引陣列的位址）在迴圈中從堆疊讀；呼叫者清除 |
| 0001c4e4-0001c4f4 | src/anim/anicombt.c:133-137 | 行為相同 | `MOV ECX,8`、`LEA EDI,[ESP+0x48]`、`MOV ESI,0x51f33`、`REP MOVSD`、`MOVSB`：資料區的 33 byte 複製到框架。src/ 是帶初值的區域陣列 `first_sprite`，初值與 0x51F33 的內容逐 byte 相同；重建版三個陣列在框架上的先後與原版不同，不影響行為 |
| 0001c4f5-0001c503 | src/anim/anicombt.c:138-141 | 行為相同 | 同上：0x51F54 的 33 byte 複製到框架底，區域陣列 `frame_count` |
| 0001c504-0001c514 | src/anim/anicombt.c:142-145 | 行為相同 | 同上：0x51F75 的 33 byte 複製到 `[ESP+0x24]`，區域陣列 `frame0_sfx` |
| 0001c515-0001c51c | src/anim/anicombt.c:155 | 行為相同 | `PUSH 0` 呼叫 fd2_composite_battle_frame（0x11CAC） |
| 0001c51f-0001c539 | src/anim/anicombt.c:157-161 | 行為相同 | `PUSH 0x25680`（`WORK_AREA_SIZE`）呼叫 malloc（0x36D16），結果存 `[ESP+0x6C]`；`TEST EAX,EAX`、`JNE`；是 0 時推入 0x50195（"Out of memory at Get_EasyMagic \n"）、`JMP 0x10056`：fd2_load_save_and_init_engine 本體內的共用尾段（呼叫 printf、`exit(1)`）。重建版在這裡是自己的 printf 與 exit 呼叫，多 3 條指令，只在記憶體不足時執行 |
| 0001c53e-0001c552 | src/anim/anicombt.c:162 | 行為相同 | 推入 0x25680、`[0x53a49]` `data_fd2_graphics_work_area_ptr`、備份緩衝區呼叫 memmove（0x373C4） |
| 0001c555-0001c557 | src/anim/anicombt.c:164 | 行為相同 | `XOR EDI,EDI`（畫格）、`JMP 0x1C66F` 先到測試 |
| 0001c55c-0001c564 | src/anim/anicombt.c:171 | 行為相同 | 0x1C55C `INC ESI`；`CMP ESI,[ESP+0x90]`（第 3 個參數）、`JGE 0x1C617`（有號，src/ 的 `(int)` 轉型相同；0 或負數時本體 0 次） |
| 0001c56a-0001c58a | src/anim/anicombt.c:172-175 | 行為相同 | `MOVZX EDX,byte [ESI+EAX]`（第 4 個參數指向的第 i 個 byte，零延伸）×0x50 加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr`；`MOVZX EDX,byte [EAX]`（`pos_x`）、`MOVZX EBX,byte [EAX+1]`（`pos_y`） |
| 0001c58e-0001c596 | src/anim/anicombt.c:176-177 | 行為相同 | `[0x53aa9]` `data_fd2_battle_view_window_origin_x` 減 1；`CMP EDX,EAX`、`JL 0x1C55C`（有號） |
| 0001c598-0001c5a5 | src/anim/anicombt.c:178-179 | 行為相同 | `[0x53aa9]` + `[0x51a87]` `data_fd2_battle_view_window_width_tiles`；`CMP`、`JG 0x1C55C`（有號） |
| 0001c5a7-0001c5af | src/anim/anicombt.c:180-181 | 行為相同 | `[0x53aad]` `data_fd2_battle_view_window_origin_y` 減 1；`CMP EBX,EAX`、`JL`（有號） |
| 0001c5b1-0001c5bf | src/anim/anicombt.c:182-183 | 行為相同 | `[0x53aad]` + `[0x51a8b]` `data_fd2_battle_view_window_height_tiles` + 1；`CMP`、`JG`（有號） |
| 0001c5c1-0001c5d8 | src/anim/anicombt.c:184-185 | 行為相同 | `MOV EAX,EDX`、`SUB EAX,[0x53aa9]`、`IMUL EAX,EAX,0x18`（`TILE_SIZE`）；EDX = `[0x53a49]` + 0x8088（`WORK_AREA_VIEW_OFFSET`）；`LEA ECX,[EDX+EAX]`。重建版直接在 EDX 上減與乘（`SUB EDX,[…]`、`IMUL EDX,EDX,0x18`），少 0x1C5C1 的 `MOV EAX,EDX` 一條：EDX 之後立刻被覆寫，這條複製不改變任何值。試過而不能重現原版的寫法：整個位址寫成一個運算式、先把 x 與 y 各減去視窗原點、乘積與基底分成兩個敘述、x 與 y 改成 `uint32`（`tests/timing/register_move.tsv`） |
| 0001c5db-0001c612 | src/anim/anicombt.c:186-190 | 行為相同 | （`pos_y` − `[0x53aad]`）× 0x2AC0（24 × 0x1C8）加 ECX、減 0xAB0（6 × 0x1C8）；推入 0x1C8、`[ESP+0x74]`（精靈位址）、EAX 呼叫 fd2_blit_sprite_with_decoded_pixels（0x4E85B，三個堆疊參數），`JMP 0x1C55C`。重建版在算列位移之前就推入 0x1C8 與精靈位址，推入的值與順序相同 |
| 0001c617-0001c640 | src/anim/anicombt.c:192-194 | 行為相同 | 推入 0xC0、0x138、0x1C8、`[0x53a49]` + 0x8088、0x140、0xA0504 呼叫 fd2_blit_rectangle（0x11EB0，cdecl 六個參數） |
| 0001c643-0001c661 | src/anim/anicombt.c:196-198 | 行為相同 | `TEST EDI,EDI`、`JNE 0x1C6B0`；`CMP byte [ESP+EBP+0x24],0`（`frame0_sfx[spell_id]`）、`JE 0x1C6B0`；第 0 格而且不是 0 時推入 1、`MOVZX EAX,byte [ESP+EBP+0x28]`（同一項，零延伸）、`[0x53b13]` `data_fd2_audio_status_effect_sfx_handle_ptr` 呼叫 fd2_play_sfx_with_handle（0x25A96，cdecl 三個參數）。0x1C656 起是各個音效分支共用的呼叫 |
| 0001c664-0001c675 | src/anim/anicombt.c:164、217-218 | 行為相同 | `PUSH 1` 呼叫 fd2_wait_n_bios_ticks（0x17AA9）；`INC EDI`；`MOVZX EAX,byte [ESP+EBP]`（`frame_count[spell_id]`，零延伸）、`CMP EDI,EAX`、`JGE 0x1C740`（有號；畫格數 0 時本體 0 次）。法術編號當索引沒有範圍檢查 |
| 0001c67b-0001c68e | src/anim/anicombt.c:166-168 | 行為相同 | `MOVZX EAX,byte [ESP+EBP+0x48]`（`first_sprite[spell_id]`）加 EDI；EDX = `[0x53ad1]` `data_fd2_resource_portrait_sheet_ptr`；`MOV EAX,[EDX+EAX*4+6]`、`ADD EAX,EDX`，存 `[ESP+0x70]` |
| 0001c692-0001c6ab | src/anim/anicombt.c:169、171 | 行為相同 | 推入 0x25680、備份緩衝區、`[0x53a49]` 呼叫 memmove：每格先還原工作區；`XOR ESI,ESI`、`JMP 0x1C55D` 到內層測試 |
| 0001c6b0-0001c6be | src/anim/anicombt.c:199-200 | 行為相同 | `CMP EBP,0x16`（`SPELL_SILENCE`）、`CMP EDI,7`：都相等時推入 1、3，`JMP 0x1C656`；任一不等就接著比下一個法術 |
| 0001c6c0-0001c6d3 | src/anim/anicombt.c:201-203 | 行為相同 | `CMP EBP,0x19`（`SPELL_REACTIVATE`）；相等時第 3 或第 6 格推入 1、5，其他格 `JNE 0x1C664` 直接去等待（不再比其他法術） |
| 0001c6d5-0001c6e3 | src/anim/anicombt.c:204-205 | 行為相同 | `CMP EBP,0x12`（`SPELL_MAGIC_ARMOR`）、`CMP EDI,4`：都相等時推入 1、7 |
| 0001c6e8-0001c6ff | src/anim/anicombt.c:206-208 | 行為相同 | `CMP EBP,0x13`（`SPELL_HASTE`）；第 3 或第 6 格推入 1、8，其他格去等待 |
| 0001c704-0001c71b | src/anim/anicombt.c:209-211 | 行為相同 | `CMP EBP,8`（`SPELL_HOLY_BOLT`）；第 3 或第 6 格推入 1、0xA |
| 0001c720-0001c73b | src/anim/anicombt.c:212-215 | 行為相同 | `CMP EBP,9`（`SPELL_DEATH_CURSE`）、不等就去等待；第 0xF 或第 0x13 格推入 1、0xF |
| 0001c740-0001c75d | src/anim/anicombt.c:220-222 | 行為相同 | 以備份緩衝區呼叫 free（0x37416）；`PUSH 0` 呼叫 fd2_composite_battle_frame；`ADD ESP,4`、`ADD ESP,0x74`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`：自己的結尾 |
