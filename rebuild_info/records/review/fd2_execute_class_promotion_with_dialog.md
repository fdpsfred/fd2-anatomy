# fd2_execute_class_promotion_with_dialog

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00031602-0003160e | src/ui_menu/promote.c:344-349 | 行為相同 | 編譯器序言 `PUSH 0x34` 加 `CALL __CHK`（0x36CD7）是堆疊探測；保存 EBX、ESI、EDI，沒有區域堆疊槽。唯一的參數是入口 +4 的 32 位元堆疊參數（`runtime_char` 陣列索引），由呼叫者清除（0x315E7 `PUSH EDI`、0x315ED `ADD ESP,4`），以不帶位元組數的 `RET` 返回，與原型 `void fd2_execute_class_promotion_with_dialog(uint32)` 相符；索引只用於乘法與原樣轉傳，沒有比較，號性無關 |
| 0003160f-00031623 | src/ui_menu/promote.c:351 | 行為相同 | `[ESP+0x10]`（三個 PUSH 後即入口 +4）的索引經 `SHL 2`、`ADD`、`SHL 4` 乘 0x50，加上 `data_fd2_battle_runtime_char_array_ptr`（0x53A45 的值）得角色紀錄位址放在 ESI；之後全函式沿用 ESI（callee 都保存 ESI），對應 `unit` 只算一次，不在 fd2_close_intro_dialog_with_slide_out 之後重讀全域指標 |
| 00031625-00031631 | src/ui_menu/promote.c:352 | 行為相同 | `MOVZX` 讀 +0x07 `form_id`（byte，零擴展）推入，呼叫 0x4E4D1 fd2_get_char_growth_entry（cdecl 一個 int），回傳的 `character_growth` 位址存進 EDI，`ADD ESP,4` 清除 |
| 00031634-00031643 | src/ui_menu/promote.c:353-354 | 行為相同 | 呼叫 0x4E031 fd2_clear_keyboard_buffer（無參數）；再以 `MOVZX` 讀 +0x07 `form_id` 推入，呼叫 0x1956B fd2_dialog_open_speaker_portrait（cdecl 一個 uint32），`ADD ESP,4` 清除 |
| 00031646-0003164f | src/ui_menu/promote.c:355-356 | 行為相同 | `MOVZX` 讀 +0x20 `job_id`，加 0x96（`GAME_TEXT_JOB_NAME_BASE`），32 位元寫入 0x53AD9 `data_fd2_dialog_last_action_text_id_param` |
| 00031654-0003167b | src/ui_menu/promote.c:357-359 | 行為相同 | 由右至左推入 1（眨眼旗標）、0x13 `DIALOG_LINE_HEIGHT`、0x4A `DIALOG_TEXT_BG_COLOR`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、0x140 `SCREEN_PITCH`、0xA951F（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`）、0x253 `GAME_TEXT_JOB_CHANGED` 與 0x53A7D `data_fd2_all_game_text_ptr` 的值，呼叫 0x15F84 fd2_display_dialog_scene（cdecl 九個參數），`ADD ESP,0x24` 清除；回傳值不使用 |
| 0003167e-00031688 | src/ui_menu/promote.c:360-361 | 行為相同 | 推入 0 呼叫 0x16559 fd2_paint_portrait_to_dialog_area，`ADD ESP,4` 清除；再呼叫 0x4E031 fd2_clear_keyboard_buffer |
| 0003168d-0003169e | src/ui_menu/promote.c:363-364 | 行為相同 | 推入行號 1、0x1EA `GAME_TEXT_AP_INCREASED`、EDI（`&growth->ap`，位移 0）與 `LEA ESI+0x37`（`&unit->base_ap`），呼叫 0x1E529 fd2_roll_stat_gain_and_show_message（cdecl 四個參數），`ADD ESP,0x10` 清除；回傳的下一行行號留在 EAX |
| 000316a1-000316b4 | src/ui_menu/promote.c:365-366 | 行為相同 | 上一次回傳的 EAX 直接推入當第 4 個參數，推入 0x1EB `GAME_TEXT_DP_INCREASED`、`LEA EDI+2`（`&growth->dp`）、`LEA ESI+0x39`（`&unit->base_dp`），呼叫同一函式並清除 0x10 |
| 000316b7-000316ca | src/ui_menu/promote.c:367-368 | 行為相同 | 推入上一次的行號、0x1EC `GAME_TEXT_DX_INCREASED`、`LEA EDI+4`（`&growth->dx`）、`LEA ESI+0x3E`（`&unit->base_dx`），呼叫並清除 0x10 |
| 000316cd-000316e0 | src/ui_menu/promote.c:369-370 | 行為相同 | 推入上一次的行號、0x1ED `GAME_TEXT_HP_MAX_INCREASED`、`LEA EDI+6`（`&growth->hp`）、`LEA ESI+0x42`（`&unit->hp_max`，轉成 `int16 *` 只改指標型別，不產生指令），呼叫並清除 0x10 |
| 000316e3-000316f8 | src/ui_menu/promote.c:371-372 | 行為相同 | 推入上一次的行號、0x1EE `GAME_TEXT_MP_MAX_INCREASED`、`ADD EDI,8`（`&growth->mp`；成長表位址之後不再使用）、`LEA ESI+0x46`（`&unit->mp_max`），呼叫後 `MOV EDI,EAX` 把回傳的下一行行號存進 EDI 當 `line`，再清除 0x10；五次呼叫依序各一次，亂數的抽取都在 callee 內 |
| 000316fb-00031705 | src/ui_menu/promote.c:374-375 | 行為相同 | `MOVZX` 讀 +0x07 `form_id` 推入，呼叫 0x4E48D fd2_get_class_promotion_data_entry（cdecl 一個 int），`ADD ESP,4` 清除（不改 EAX）；回傳的項目位址就是 `const class_promotion_data_entry *`，src/ 不轉型 |
| 00031708-0003170e | src/ui_menu/promote.c:376 | 行為相同 | `MOVZX EAX,byte [EAX+1]` 讀 `mv_bonus`（零擴展），`TEST EAX,EAX`／`JZ 0x31761`：為 0 時跳過整個區塊，對應 `!= 0` 的寫法（original_compiler.md 的 `MOVZX`／`TEST` 列） |
| 00031710-00031710 | src/ui_menu/promote.c:377 | 行為相同 | 已零擴展的 EAX 以 32 位元寫入 0x53AE1 `data_fd2_dialog_last_action_value_param`（只讀項目一次，沿用暫存器） |
| 00031715-0003174c | src/ui_menu/promote.c:378-381 | 行為相同 | 推入 1、0x13、0x4A、0x4C、0xCD、0x140 後計算 EDI（`line`）×0x17C0 的乘法分解（`SHL 2`、`SUB`、`SHL 5`、`SUB`、`SHL 6`，即 `line * (DIALOG_LINE_HEIGHT * SCREEN_PITCH)`），加 0xA951F 推入當起始位址，再推入 0x254 `GAME_TEXT_MOVE_INCREASED` 與 `data_fd2_all_game_text_ptr` 的值，呼叫 0x15F84 fd2_display_dialog_scene，`ADD ESP,0x24` 清除；`line` 是 `int`，乘法與加法的低 32 位元與號性無關 |
| 0003174f-00031756 | src/ui_menu/promote.c:382 | 行為相同 | 推入 0 呼叫 0x16C57 fd2_wait_for_input_dialog_with_blink（cdecl 一個 uint32），`ADD ESP,4` 清除；回傳的掃描碼不使用 |
| 00031759-0003175e | src/ui_menu/promote.c:383 | 行為相同 | `MOV AL,[0x53AE1]` 讀回 `data_fd2_dialog_last_action_value_param` 的低 byte，`ADD byte [ESI+0x3B],AL` 加到 `move_range`（byte 加法，溢位回繞）；不從表項目重讀 |
| 00031761-0003176a | src/ui_menu/promote.c:386 | 行為相同 | 兩條路徑到這裡 ESP 都是入口 −0xC，`[ESP+0x10]` 即入口 +4 的 `char_idx`，推入呼叫 0x1B750 fd2_recalculate_combat_stats（cdecl 一個 uint32），`ADD ESP,4` 清除 |
| 0003176d-0003176d | src/ui_menu/promote.c:387 | 行為相同 | 呼叫 0x2D31B fd2_close_intro_dialog_with_slide_out（無參數） |
| 00031772-00031786 | src/ui_menu/promote.c:388-391 | 行為相同 | 經保留的 ESI：byte 寫入 +0x21 `level` = 1、+0x3C `exp` = 0；word 讀 +0x42 `hp_max` 寫到 +0x40 `hp_current`，word 讀 +0x46 `mp_max` 寫到 +0x44 `mp_current`（`uint16` 對 `uint16`，沒有擴展） |
| 0003178a-00031792 | src/ui_menu/promote.c:392-393 | 行為相同 | 呼叫 0x4E031 fd2_clear_keyboard_buffer，POP EDI、ESI、EBX 後 `RET`；EAX 是 callee 留下的值，void 回傳，呼叫者不讀 |
