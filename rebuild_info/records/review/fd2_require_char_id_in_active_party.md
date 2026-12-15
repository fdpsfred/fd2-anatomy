# fd2_require_char_id_in_active_party

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00031dbe-00031dc9 | src/util/misc.c:185-188 | 行為相同 | 編譯器序言 `PUSH 0x30`、`CALL 0x36CD7`（__CHK）的堆疊探測，`PUSH EBX` 保存 callee-saved 暫存器，`SUB ESP,0x4` 配置框架 −8 的 byte 區域變數 `found`。cdecl 兩個堆疊參數，沒有暫存器參數；`req_char_id` 宣告成 `uint8`，呼叫者仍推一個 dword，佔一個 4 byte 堆疊格。重建版相同 |
| 00031dcc-00031ddb | src/util/misc.c:190-191 | 行為相同 | `MOV ECX,[ESP+0xC]` 取入口 +4 的 `max_chars`；`MOV byte [ESP],0` 是 `found = 0`；`XOR EDX,EDX` 是 `i = 0`，`JMP 0x31DD9` 先跳到測試；`INC EDX` 是 `i++`；`CMP EDX,ECX`／`JGE 0x31E03` 是 `i < (int32)max_chars` 的有號比較，`max_chars` 為 0 或負值（0x80000000 以上）時本體 0 次。重建版相同 |
| 00031ddd-00031dfb | src/util/misc.c:192 | 行為相同 | `LEA EBX,[EDX+1]`、`SHL 2`、`ADD`、`SHL 4` 得 (i+1)×0x50（`RUNTIME_CHAR_SIZE`）；`MOV EAX,[0x53A45]` 讀 `data_fd2_battle_runtime_char_array_ptr`，`MOVZX EBX,byte [EBX+EAX+8]` 讀第 i+1 筆的 `runtime_char.char_id`；`MOVZX EAX,byte [ESP+0x10]` 是入口 +8 的 `req_char_id`（`uint8` 參數，只讀堆疊格的低 byte）；32 位元 `CMP` 後 `JNZ 0x31DD8` 回遞增。兩邊都零擴展，比較的是 byte 值。重建版相同，迴圈的暫存器配置也相同 |
| 00031dfd-00031e01 | src/util/misc.c:193 | 行為相同 | 相符時 `MOV byte [ESP],1` 是 `found = 1`，`JMP 0x31DD8` 回遞增，不提早離開迴圈；之後再相符也只重寫 1。重建版相同 |
| 00031e03-00031e09 | src/util/misc.c:196 | 行為相同 | `MOVZX EAX,byte [ESP]`、`TEST`／`JNZ 0x31E77`：`found` 不是 0 時跳到回傳，略過錯誤對話框。重建版相同 |
| 00031e0b-00031e12 | src/util/misc.c:197 | 行為相同 | 推入 0x4B（`UNIT_UNUSED_4B`），`CALL 0x1956B` 呼叫 fd2_dialog_open_speaker_portrait（cdecl 一個 dword 參數），`ADD ESP,4` 由呼叫者清除。重建版相同 |
| 00031e15-00031e1b | src/util/misc.c:198 | 行為相同 | `MOVZX EAX,byte [ESP+0x10]`（`uint8` 的 `req_char_id` 零擴展）、`INC EAX`，即 `req_char_id + 1`，寫進 0x53AD9 `data_fd2_dialog_last_action_text_id_param`（dword）：頁 0x291 的 [SUB_DIALOG_A] 插入的角色名稱頁。重建版相同 |
| 00031e20-00031e47 | src/util/misc.c:199-201 | 行為相同 | 由右而左推入 1（眨眼旗標）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA951F（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)` = 0xA0000 + 119×0x140 + 95）、0x291（`GAME_TEXT_CHAR_MUST_DEPLOY`）與 0x53A7D `data_fd2_all_game_text_ptr` 的值，`CALL 0x15F84` 呼叫 fd2_display_dialog_scene（cdecl 9 個 dword 參數），`ADD ESP,0x24` 清除；回傳值不用。重建版相同 |
| 00031e4a-00031e51 | src/util/misc.c:202 | 行為相同 | 推入 0，`CALL 0x16559` 呼叫 fd2_paint_portrait_to_dialog_area（畫格 0），`ADD ESP,4`。重建版相同 |
| 00031e54 | src/util/misc.c:203 | 行為相同 | 0x53A51 `data_fd2_battle_tile_map_ptr` 寫入 dword 1（`BATTLE_TILE_MAP_DIALOG_ONLY`），不保存原值。重建版相同 |
| 00031e5e-00031e65 | src/util/misc.c:204 | 行為相同 | 推入 0，`CALL 0x16C57` 呼叫 fd2_wait_for_input_dialog_with_blink（不畫動畫游標），`ADD ESP,4`；回傳的掃描碼不用。重建版相同 |
| 00031e68 | src/util/misc.c:205 | 行為相同 | `data_fd2_battle_tile_map_ptr` 寫入 dword 0，不是還原原值；呼叫時機（fd2_chapter_transition_menu 開頭釋放 tile map 並清成 0，之後才直接或經 fd2_chapter_transition_with_intro 進入招募畫面）下原值就是 0。重建版同樣寫 0 |
| 00031e72 | src/util/misc.c:206 | 行為相同 | `CALL 0x2D31B` 呼叫 fd2_close_intro_dialog_with_slide_out（沒有參數）。重建版相同 |
| 00031e77-00031e7f | src/util/misc.c:208-209 | 行為相同 | `MOVZX EAX,byte [ESP]` 是 `return found`：函式回傳 `int`，callee 自己把 byte 的 `found`（0 或 1）零擴展成整個 EAX，呼叫者（0x31CC1、0x31CD2 `MOV EDI,EAX`）直接用整個暫存器，`ADD ESP,4`、`POP EBX`、`RET`（不帶 byte 數，cdecl）。全域寫入只有上面三處（0x53AD9、0x53A51 兩次），都在沒找到的分支內。重建版相同 |
