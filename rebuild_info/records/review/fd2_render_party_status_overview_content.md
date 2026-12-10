# fd2_render_party_status_overview_content

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b41d-0001b42e | src/gfx/rndstat.c:865-867 | 行為相同 | 入口 `PUSH 0x34`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI，沒有堆疊上的區域變數。cdecl、兩個堆疊參數：第 1 個（目的）放 ESI、第 2 個（列距）放 EBX，呼叫者清除 |
| 0001b432-0001b44c | src/gfx/rndstat.c:869-870 | 行為相同 | 推入 0x85（`UI_SPRITE_OVERVIEW_CHAPTER_TURN`）、`[0x53a81]` `data_fd2_ui_anim_sprite_sheet_ptr`、EBX、ESI + 0x6D + EBX × 0x13 呼叫 fd2_blit_indexed_sprite_rle（0x16886，cdecl 四個參數） |
| 0001b44f-0001b469 | src/gfx/rndstat.c:871-872 | 行為相同 | 同上：0x86（`UI_SPRITE_OVERVIEW_CONDITIONS`），EBX × 0x25 + ESI + 0x4B（`LEA EDI,[ESI+0x4b]` 留給下一個呼叫） |
| 0001b46c-0001b48e | src/gfx/rndstat.c:873-874 | 行為相同 | 0x87（`UI_SPRITE_OVERVIEW_TEAM_COUNTS`），EBX × 0x9B（×5、×32 再減：155）加 EDI |
| 0001b491-0001b4b1 | src/gfx/rndstat.c:875-876 | 行為相同 | 0x88（`UI_SPRITE_OVERVIEW_GOLD`），EBX × 0xAC + ESI + 0x81 |
| 0001b4b4-0001b4d1 | src/gfx/rndstat.c:878-880 | 行為相同 | 推入 2、0x2A（`UI_SPRITE_DIGITS_GREEN`）、`[0x53c03]` `data_fd2_chapter_current_chapter_id` + 1、EBX、ESI + 0x8F + EBX × 0x18（乘積留在 EDI）呼叫 fd2_render_decimal_number_to_buffer（0x187D6，cdecl 五個參數） |
| 0001b4d4-0001b4ed | src/gfx/rndstat.c:881-883 | 行為相同 | 推入 3、0x2A、`[0x53bef]` `data_fd2_battle_turn_counter`、EBX、ESI + 0xBC + EDI |
| 0001b4f0-0001b50f | src/gfx/rndstat.c:884-886 | 行為相同 | 推入 8（`GOLD_DISPLAY_DIGITS`）、0x1F（`UI_SPRITE_DIGITS_WHITE`）、`[0x53bf3]` `data_fd2_shared_party_total_gold`、EBX、ESI + 0x8C + EBX × 0xB0 |
| 0001b512-0001b533 | src/gfx/rndstat.c:889-891 | 行為相同 | 推入 2、0x2A 之後才 `PUSH 0`（`TEAM_ENEMY`）呼叫 fd2_count_active_chars_for_team_filter（0x1B5F1，cdecl 一個參數）、`ADD ESP,4`，EAX 當第 3 個引數推入；再推 EBX、ESI + 0x78 + EBX × 0x9F（乘積留在 EDI）。人數的呼叫寫在引數中，求值順序相同 |
| 0001b536-0001b554 | src/gfx/rndstat.c:892-894 | 行為相同 | 同上：`PUSH 2`（`TEAM_PLAYER`），ESI + 0xB6 + EDI |
| 0001b557-0001b575 | src/gfx/rndstat.c:895-897 | 行為相同 | 同上：`PUSH 1`（`TEAM_NPC`），ESI + 0xE4 + EDI |
| 0001b578-0001b5a9 | src/gfx/rndstat.c:899-902 | 行為相同 | EDI = `[0x53c03]` × 2 + 0x255（`GAME_TEXT_VICTORY_CONDITION_BASE`）；推入 0、0x13（`DIALOG_LINE_HEIGHT`）、0（`DIALOG_TEXT_BG_NONE`）、0x4C、0xCD、EBX、ESI + 0x50 + EBX × 0x3D、EDI、`[0x53a7d]` `data_fd2_all_game_text_ptr` 呼叫 fd2_display_dialog_scene（0x15F84，cdecl 九個參數）；回傳值不用 |
| 0001b5ac-0001b5c3 | src/gfx/rndstat.c:906-910 | 行為相同 | `CMP dword [0x53c03],0x10`（`CH17`）、`JNE`；相等時 `PUSH 0x12`（`CHAR_MITTI`）呼叫 fd2_check_party_has_char_id（0x33499），`TEST EAX,EAX`、`JNE`：回傳 0 時 `SUB EDI,2` |
| 0001b5c6-0001b5f0 | src/gfx/rndstat.c:912-915 | 行為相同 | 推入 0、0x13、0、0x4C、0xCD、EBX、ESI + 0x50 + EBX × 0x74、`INC EDI`（頁碼 + 1）、`[0x53a7d]` 呼叫 fd2_display_dialog_scene；`POP EDI`、`POP ESI`、`POP EBX`、`RET`。重建版與原版逐條相同 |
