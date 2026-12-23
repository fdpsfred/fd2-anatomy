# fd2_close_settings_dialog_with_slide

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000176b4-000176c5 | src/ui_menu/menucfg.c:209-217 | 行為相同 | 編譯器序言 `PUSH 0x44`、`CALL __CHK`（0x36CD7）的堆疊探測，重建版同為 0x44；保存 EBX、ESI、EDI、EBP，`SUB ESP,0x18` 配置框架（入口 ESP 為 0 時）：−40 起的 `slot_offsets[MENU_SLOT_COUNT]`（16 byte）、−24 的 `cursor_char_idx`、−20 的 `frame`。`MOV EBP,[ESP+0x30]` 是第 2 個 cdecl 堆疊參數 `disabled_flags`（入口 +8），第 1 個參數 `sprite_groups`（入口 +4）在迴圈內讀。整個函式 87 條指令與重建版逐條相同（`fndiff.py` differing 0） |
| 000176c9-000176d8 | src/ui_menu/menucfg.c:219-220 | 行為相同 | 由右而左推入 1（播放次數）、8（`COMMON_SFX_SETTINGS_DIALOG`）與 [0x53EEC]（`data_fd2_audio_fdother_sfx_bank_buf_ptr`），`CALL 0x25A96`（`fd2_play_sfx_with_handle`），`ADD ESP,0xC` 由呼叫者清堆疊；在找游標下的角色之前，與 src/ 的敘述順序相同 |
| 000176db-000176e0 | src/ui_menu/menucfg.c:221 | 行為相同 | `CALL 0x12C0D`（`fd2_find_char_at_cursor_pos`，無參數）的回傳 EAX 存進框架 −24（`[ESP+0x10]`），即 `cursor_char_idx` |
| 000176e4-00017713 | src/ui_menu/menucfg.c:226-228 | 行為相同 | EDI = [0x53AB9]（`data_fd2_battle_cursor_screen_x`，`int32`）× 0x18（`TILE_SIZE`）+ [0x53A49]（`data_fd2_graphics_work_area_ptr`）+ 0x8088（`WORK_AREA_VIEW_OFFSET`）+ [0x53ABD]（`data_fd2_battle_cursor_screen_y`，`int32`）× 0x2AC0（`TILE_SIZE * WORK_AREA_PITCH`；`SHL 2`／`ADD`、`SHL 2`／`SUB`、`SHL 6`、`SHL 3`／`ADD` 依序是 ×5、×19、×0x4C0、×0x2AC0）。都是 32 位元乘加取低 32 位元，號性不影響結果；只在迴圈前算一次，即 `cursor_tile` |
| 00017715-0001772c | src/ui_menu/menucfg.c:230-233 | 行為相同 | 四條 `MOV dword [ESP+n],imm` 把 0xFFFFDC60（`SETTINGS_CORNER_OFFSET_UP`，−0x23A0）、0x378（`SETTINGS_CORNER_OFFSET_LEFT`）、0x3A8（`SETTINGS_CORNER_OFFSET_RIGHT`）、0x2AC0（`SETTINGS_CORNER_OFFSET_DOWN`）依序寫進 `slot_offsets[MENU_SLOT_UP..MENU_SLOT_DOWN]`（`enum menu_slot` 0～3） |
| 00017734-0001773c | src/ui_menu/menucfg.c:235 | 行為相同 | 框架 −20 的 `frame` 設為 0，`JMP 0x177C4` 先做條件判斷 |
| 000177c0-000177c9 | src/ui_menu/menucfg.c:235 | 行為相同 | `INC dword [ESP+0x14]` 是 `frame++`；`CMP dword [ESP+0x14],4`／`JGE 0x177ED`：`int` 與常數 4 的有號比較。迴圈固定 4 次，不會 0 次 |
| 000177cb-000177dc | src/ui_menu/menucfg.c:236-239 | 行為相同 | 每畫格先移動再畫：上槽 `ADD 0x8E8`、左槽 `ADD 6`、右槽 `SUB 6`、下槽 `SUB 0x8E8`（0x8E8 = `5 * WORK_AREA_PITCH`），直接改寫框架上的四個 `int32`；4 畫格後上槽為 0、左右槽都是 0x390、下槽 0x720 |
| 000177e4-000177e4 | src/ui_menu/menucfg.c:241 | 行為相同 | `CALL 0x17643`（`fd2_restore_dialog_area_from_buffer`，無參數），在移動位移之後、畫精靈之前 |
| 000177e9-000177eb | src/ui_menu/menucfg.c:243 | 行為相同 | `XOR ESI,ESI` 是 `slot = 0`，`JMP 0x1777C` 先做條件判斷 |
| 00017741-00017759 | src/ui_menu/menucfg.c:244 | 行為相同 | EAX = ESI（`slot`）；`MOV EDX,[ESP+0x2C]`（`sprite_groups`）、`MOV EBX,[EDX+EAX*4]` 讀 `sprite_groups[slot]`，`SHL 2`／`SUB` 乘 3；`MOV EDX,[EBP+EAX*4]` 讀 `disabled_flags[slot]`，`ADD EDX,EDX` 乘 2 再加前項。兩者都是 `int32` 的 32 位元乘加，沒有寬度或號性問題；兩個陣列只讀不寫 |
| 0001775b-00017764 | src/ui_menu/menucfg.c:249-251 | 行為相同 | `MOV EBX,[0x53A89]` 讀 `data_fd2_menu_dialog_box_sprite_sheet_ptr`，`MOV EDX,[EBX+EDX*4]` 讀精靈集開頭位移表的第 `sprite` 項，`ADD EDX,EBX` 加回精靈集起點，即 `sprite_addr`。src/ 分成兩個敘述才編出這三條；合成一個運算式時少一條 `MOV` |
| 00017766-00017778 | src/ui_menu/menucfg.c:252-253 | 行為相同 | 由右而左推入 0x1C8（`WORK_AREA_PITCH`）與 `sprite_addr`（EDX），兩次 `PUSH` 後以 `[ESP+ESI*4+8]` 讀 `slot_offsets[slot]`、`ADD EAX,EDI` 加上 `cursor_tile` 再推入；負的上方位移以二補數相加。`CALL 0x4E9E4`（`fd2_blit_sprite_with_stride_setup`，手寫組語，原型帶 `modify [eax ebx ecx edx]`），呼叫者 `ADD ESP,0xC` 清堆疊；跨越呼叫只依賴 ESI、EDI、EBP 與堆疊 |
| 0001777b-0001777f | src/ui_menu/menucfg.c:243 | 行為相同 | `INC ESI` 是 `slot++`；`CMP ESI,4`／`JL 0x17741`：與 `(int)MENU_SLOT_COUNT` 的有號比較，每畫格固定 4 次 |
| 00017781-00017791 | src/ui_menu/menucfg.c:256-258 | 行為相同 | `CMP dword [ESP+0x10],-1`／`JZ 0x17794`：`cursor_char_idx` 等於 `CHAR_IDX_NONE`（−1）時跳過；否則推入它呼叫 0x127E0（`fd2_paint_char_sprite_at_world_pos`，一個 dword 參數），`ADD ESP,4` |
| 00017794-000177bd | src/ui_menu/menucfg.c:260-262 | 行為相同 | 由右而左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、[0x53A49] + 0x8088（`data_fd2_graphics_work_area_ptr` 加 `WORK_AREA_VIEW_OFFSET`，每畫格重讀指標）、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），`CALL 0x11EB0`（`fd2_blit_rectangle`），`ADD ESP,0x18`；每畫格寫一次 VGA，畫格之間沒有等待 |
| 000177ed-000177f7 | src/ui_menu/menucfg.c:265-267 | 行為相同 | 迴圈後再 `CALL 0x17643`（`fd2_restore_dialog_area_from_buffer`，只改工作區、不推到畫面）與 `CALL 0x4E031`（`fd2_clear_keyboard_buffer`），`JMP 0x13FCC` 到與其他函式共用的編譯器結尾（`ADD ESP,0x18`、`POP EBP/EDI/ESI/EBX`、`RET`）；回傳 `void`，沒有亂數抽取 |
