# fd2_chapter_30_end

判斷者：agent

## 參數
- 無：不讀任何堆疊參數槽（框架內的存取都在 SUB ESP,0x3C 配置的區域內），EAX、EDX、ECX 不當輸入（ECX 在 0x25767 先被寫入，EAX、EDX 完全沒有讀取）；沒有回傳值，函式在 0x25975 以跳到自己的 JMP 停住，不會返回。依據：00025761-00025764, 00025767, 0002576c, 0002577c, 0002578c, 00025975

## 手寫組語函式
- 否：入口是 `PUSH 0x78` 加 `CALL __CHK` 的編譯器序言，區域陣列以 REP MOVSD 初始化，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除、編譯器的 for 迴圈形式（先 JMP 到條件）。依據：00025757, 0002575c, 00025775, 00025785, 00025793, 000257b9, 000258c3, 000258e6

## 時序敏感
- 否：本身只有 63 步的色盤減亮迴圈與 40 次的畫面停留迴圈，每步都以 fd2_delay_ms 或 fd2_wait_n_bios_ticks 等待固定時間，沒有直接存取硬體埠；對話、過場與畫面合成都交給 callee。依據：000258c5-000258e2, 000258e8-00025900, 000258d7, 000258f4

## 計算類函式
- 否：唯一的運算是游標畫面列加 1 當法術圓心與章節索引加 1，不計算遊戲數值。依據：0002583a-00025841, 00025855

## 痕跡候選
- 沒有返回路徑：0x25970 呼叫 fd2_play_game_ending_cinematic 之後 0x25975 是跳到自己的 JMP，函式在此無限迴圈，入口推入的 EBX、ESI、EDI 與 0x3C byte 框架都沒有釋放。依據：00025970, 00025975
- 沒有直接呼叫者：只以 0x51E5D 的章節結束處理表項目被 main、fd2_main_menu_dispatcher、fd2_execute_ai_offensive_spell、fd2_spell_selection_menu_main 間接呼叫。依據：00025757
- fd2_restore_all_chars_full_hp_mp 連續呼叫兩次，中間只把 `data_fd2_chapter_current_chapter_id` 加 1，而依該函式的紀錄它只讀名冊指標與名冊人數兩個全域，不讀章節索引。依據：00025850, 00025855, 0002585b

## 只以位址傳出的堆疊實體
- 框架 −0x20 起 20 byte 的每角色 X 座標陣列（`data_fd2_chapter_ch30_end_scene_char_pos_x_table` 的副本，0x2576C `LEA EDI,[ESP+0x28]` 當複製目的）：位址以第 1 個參數傳給 fd2_setup_chars_and_camera_for_intro（0x257AF `LEA EBX,[ESP+0x50]`）。依據：0002576c, 00025775, 000257af, 000257b3, 000257b4
- 框架 −0x34 起 20 byte 的每角色 Y 座標陣列（`data_fd2_chapter_ch30_end_scene_char_pos_y_table` 的副本，0x2577C `LEA EDI,[ESP+0x14]` 當複製目的）：位址以第 2 個參數傳給 fd2_setup_chars_and_camera_for_intro（0x257AA `LEA EBX,[ESP+0x38]`）。依據：0002577c, 00025785, 000257aa, 000257ae, 000257b4
- 框架 −0x48 起 20 byte 的每角色面向陣列（`data_fd2_chapter_ch30_end_scene_char_facing_table` 的副本，0x2578C `MOV EDI,ESP` 當複製目的）：位址以第 3 個參數傳給 fd2_setup_chars_and_camera_for_intro（0x257A5 `LEA EBX,[ESP+0x20]`）。依據：0002578c, 00025793, 000257a5, 000257a9, 000257b4
