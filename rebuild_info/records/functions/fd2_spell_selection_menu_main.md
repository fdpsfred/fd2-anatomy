# fd2_spell_selection_menu_main

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者 0x19014 以 ADD ESP,4 清除，本函式以不帶位元組數的 RET 返回）：施法者在 `runtime_char` 陣列中的索引，原樣傳給 fd2_render_status_screen_static_layout、fd2_draw_spell_selection_list、fd2_spell_select_input_loop、fd2_build_usable_spell_list、fd2_pan_cursor_to_char、fd2_play_spell_cast_sequence、處理表函式與 fd2_process_battle_drop_entries 的第 1 個參數。依據：0001d071, 0001d088, 0001d0c8, 0001d158, 0001d269, 0001d3d3, 0001d435, 0001d472, 0001d4a2, 0001d4ca
- 回傳值 EAX：三值結果碼，−1 表示在法術清單按 Esc（選取迴圈回傳 −1，0x1D149 原樣回傳）、0 表示選目標時取消（呼叫者 0x19019 為 0 時重新開啟本函式）、1 表示已施法並處理完死亡掉落。依據：00019017-0001901e, 0001d144-0001d14b, 0001d3ec, 0001d4bb

## 手寫組語函式
- 否：入口是 `PUSH 0x108` 加 `CALL __CHK` 的編譯器序言，之後保存 4 個暫存器並 SUB ESP,0xD8 配置框架，其餘是一般的 cdecl 呼叫與 ADD ESP 清除，以 ADD ESP,0xD8、POP 四個暫存器收尾。依據：0001cff0-0001cffe, 0001d4c0-0001d4ca

## 時序敏感
- 是：開啟與關閉法術選單時各以 12 個畫格逐格呼叫 fd2_render_status_screen_slide_frame（畫格 0xB 倒數到 0 滑入、0 到 0xB 滑出），迴圈中沒有等待呼叫，動畫的長度取決於每格合成與複製的執行時間。依據：0001d097-0001d0bc, 0001d0dd-0001d100

## 計算類函式
- 否：只配置與複製畫面緩衝區、驅動選單與選目標的流程並分派施法函式，不計算遊戲數值。依據：0001cff0-0001d4ca

## 痕跡候選
- 0x1D2A0 的 JZ 永不成立：走到 0x1D28F 必須是 `spell_effect` +3 非 0 而且法術編號不是 0x17（0x1D193 跳來時 EAX 為 0、0x1D289 已跳走），所以再比一次 0x17 的分支走不到。依據：0001d18d-0001d1aa, 0001d287-0001d2a0
- 0x1D479 的間接呼叫只在法術編號 9～0x1B 且不是 0x18 時執行，所以本呼叫點用不到 `data_fd2_battle_spell_handler_table` 的第 0～8 項與第 0x18 項（表另外被 fd2_execute_ai_offensive_spell 0x1541F 引用）。依據：0001d40c-0001d421, 0001d479
- 施法距離為 0 的分支先在 0x1D188 把 `data_fd2_battle_cursor_overlay_mode` 寫成 `area` + 2，0x1D366 讀回減 2 當範圍代碼後在 0x1D36E 覆寫成 1，中間沒有呼叫會讀它。依據：0001d188, 0001d366-0001d36e

## 只以位址傳出的堆疊實體
- 框架 −0xE8 起 0x64 byte（到 −0x84）的目標 `runtime_char` 索引 byte 陣列：位址以第 3 個參數傳給 fd2_compute_aoe_targets（0x1D1B8、0x1D200、0x1D2AE、0x1D319、0x1D37D 的 LEA）與 fd2_scan_chars_along_line_with_team_filter（0x1D34B 的 LEA），以第 3 個參數傳給 fd2_wait_for_action_target_input（0x1D1D1、0x1D2DA `MOV EBX,ESP`，0x1D3A6 `MOV EAX,ESP`），以第 4 個參數傳給 fd2_play_spell_cast_sequence（0x1D423 `MOV EAX,ESP`），以第 3 個參數傳給處理表函式（0x1D46E `MOV EBX,ESP`）；本函式自己只在 0x1D230 讀第 0 項。依據：0001d1b8, 0001d1d1, 0001d200, 0001d230, 0001d2ae, 0001d2da, 0001d319, 0001d34b, 0001d37d, 0001d3a6, 0001d423, 0001d46e
- 框架 −0x84 起 0x64 byte（到 −0x20）的死亡掉落紀錄陣列（每筆 3 byte）：位址以唯一參數傳給 fd2_collect_pending_death_drops 填入（0x1D488 的 LEA），再以第 3 個參數傳給 fd2_process_battle_drop_entries（0x1D49C 的 LEA），筆數是前者的回傳值。依據：0001d488, 0001d48d, 0001d492, 0001d49c, 0001d4a9
- 框架 −0x20 起 0xC byte（到 −0x14 的區域變數為止）的法術編號 byte 陣列：位址以第 2 個參數傳給 fd2_build_usable_spell_list 填入每個已學法術的編號（0x1D150 的 LEA），本函式之後以 `data_fd2_ui_menu_cursor_idx` 為索引讀選定的法術；callee 依已學法術數寫入、沒有長度上限；隊員能學會的法術最多正好 12 個（悠妮升級成召喚師：初始與升級習得 6 個，加上召喚師形態習得 6 個，依 `data_fd2_battle_character_base_table` 的初始法術與 `data_fd2_battle_spell_learning_table`），其他隊員都較少，所以不會溢位。依據：0001d150, 0001d15f, 0001d16c
