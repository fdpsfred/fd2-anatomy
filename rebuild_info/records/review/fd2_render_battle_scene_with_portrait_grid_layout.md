# fd2_render_battle_scene_with_portrait_grid_layout

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00034010-00034015 | src/gfx/rndmenu.c:1053-1057 | 行為相同 | 編譯器序言 `PUSH 0x34`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述 |
| 0003401a-00034029 | src/gfx/rndmenu.c:1053-1062 | 行為相同 | 保存 EBX/ESI/EDI/EBP，`SUB ESP,0x8` 配置 digits[4]（框架 −0x18～−0x15）與 byte 索引 i（框架 −0x14）；入口 +4 的 tile_atlas_base 讀進 ESI、+0x10 的 player_tiles 讀進 EBP、+0x18 的 enemy_tiles 讀進 EDI。cdecl、七個參數都在堆疊（`watcom_abi.md`），沒有回傳值；原版沒有呼叫者，沒有呼叫端可對照 |
| 0003402d-0003403a | src/gfx/rndmenu.c:1064 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）呼叫 malloc（0x36D16），`ADD ESP,4`，回傳值存進 EBX 當 canvas；不檢查 NULL，src/ 也不檢查 |
| 0003403c-0003404b | src/gfx/rndmenu.c:1065 | 行為相同 | 由後往前推入 0xFA00、入口 +8 的 src_framebuffer、canvas（EAX），呼叫 memmove（0x373C4），`ADD ESP,0xC`；參數順序（目的、來源、長度）與 src/ 相同 |
| 0003404e-00034061 | src/gfx/rndmenu.c:1069 | 行為相同 | 推入入口 +0xC 的 chapter_id、0x502E8 的字串 "%02d"（fixup 指向格式字串；src/ 寫成同內容的字面值）、`LEA EAX,[ESP+8]` 得到的 digits 位址，呼叫 sprintf（0x377D9），`ADD ESP,0xC`；回傳值不用 |
| 00034064-0003408a | src/gfx/rndmenu.c:1070-1075 | 行為相同 | 推入 0x4B、0x96、0x140（`SCREEN_PITCH`）、canvas 後，`SUB byte ptr` 把 digits[0] 減 0x30 寫回、`MOVZX` 讀出、digits[1] 減 0x30 寫回，再 `ADD EAX,0x40`（`BATTLE_PREVIEW_DIGIT_TILE_BASE`）當 tile 索引推入，推入 ESI（tile_atlas_base），呼叫 fd2_blit_24x24_tile_to_battle_grid_position（0x3415E），`ADD ESP,0x18`。兩個減法都是 8 位元、在第一次呼叫之前完成，與 src/ 第 1070、1071 行的兩句先後相同；tile 索引是零擴展的 byte 加 0x40，與 src/ 的 `(uint8)` 加 enum 常數相同 |
| 0003408d-000340a9 | src/gfx/rndmenu.c:1076-1078 | 行為相同 | 推入 0x4B、0xA2、0x140、canvas，`MOVZX` 讀 digits[1] 加 0x40 推入，推入 tile_atlas_base，呼叫 0x3415E，`ADD ESP,0x18`；參數與 src/ 相同 |
| 000340ac-000340df | src/gfx/rndmenu.c:1080-1084 | 原本不同、已由行為修正 commit 修正 | byte 索引寫 0，`JMP` 到條件：`MOVZX` 讀索引與 6（`BATTLE_PREVIEW_PLAYER_TILE_COUNT`）做 32 位元 `CMP`、`JL` 有號比較，成立時迴圈本體推入 0x84、i×0x19+0x56、0x140、canvas、零擴展的 `player_tiles[i]`（`[EAX+EBP]`）、tile_atlas_base 呼叫 0x3415E，`ADD ESP,0x18`，`INC byte ptr` 遞增。固定 6 次，每次讀一個 byte。src/ 的 i 原本是 int32，由「src: 行為修正——fd2_render_battle_scene_with_portrait_grid_layout 的迴圈索引是一個 byte」改成 uint8，提升成 int 後與 `(int)` 常數做有號比較，與原版相同 |
| 000340e1-00034114 | src/gfx/rndmenu.c:1086-1090 | 原本不同、已由行為修正 commit 修正 | 同一個 byte 索引寫 0，`JMP` 到條件：`MOVZX` 讀索引與入口 +0x14 的 enemy_count 做 32 位元 `CMP`、`JL` 有號比較；本體推入 0x61、(i<<5)+0x74、0x140、canvas、零擴展的 `enemy_tiles[i]`（`[EDI+EAX]`）、tile_atlas_base 呼叫 0x3415E，`ADD ESP,0x18`，`INC byte ptr` 遞增。enemy_count ≤ 0 時 0 次；大於 255 時索引在 255 之後繞回 0，迴圈不會結束。src/ 原本的 int32 索引在這種情形會結束，由同一個行為修正 commit 改成 uint8：uint8 提升成 int 與 int32 的 enemy_count 有號比較，`i++` 在 8 位元繞回，與原版相同 |
| 00034116-00034137 | src/gfx/rndmenu.c:1092-1094 | 行為相同 | 推入 0x84、入口 +0x1C 的 cursor_slot ×0x19 +0x56（32 位元 `IMUL`）、0x140、canvas、0（`CURSOR_SPRITE_BRACKETS`）、0x53A4D（`data_fd2_cursor_highlight_sprite_sheet_ptr`，fixup 指向該全域）的值，呼叫 0x3415E，`ADD ESP,0x18`；參數與 src/ 相同 |
| 0003413a-0003414a | src/gfx/rndmenu.c:1096 | 行為相同 | 推入 0xFA00、canvas、0xA0000（`SCREEN_BASE`）呼叫 memmove（0x373C4），`ADD ESP,0xC`；把整個工作畫面複製到 VGA 畫面記憶體 |
| 0003414d-00034153 | src/gfx/rndmenu.c:1097 | 行為相同 | 推入 canvas 呼叫 free（0x37416），`ADD ESP,4` |
| 00034156-0003415d | src/gfx/rndmenu.c:1098 | 行為相同 | `ADD ESP,0x8` 釋放區域變數，還原 EBP/EDI/ESI/EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |
