# fd2_play_full_combat_cinematic

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，本函式以不帶位元組數的 RET 返回、不清除參數）：攻擊方單位的 `runtime_char` 陣列索引，乘 0x50 得攻擊方紀錄 ESI（讀 +0x06 `team`、+0x07 `form_id`），並傳給 fd2_render_mini_char_status_panel_by_team、fd2_check_can_counter_attack 的第 1 個參數、fd2_play_char_intro_slide_in_anim 的第 1 個參數，以及 fd2_execute_combat_hit_cinematic（第一輪當第 1 個參數、反擊輪當第 2 個參數）。依據：00028aaf, 00028ade, 00028b51, 00028ce2, 00028cf3, 00028e72, 00028e96, 00028ed8, 00029116
- 第 2 個堆疊參數（入口 ESP +8）：防守方單位的 `runtime_char` 陣列索引，乘 0x50 得防守方紀錄（讀 +0x07 `form_id`），並傳給 fd2_check_can_counter_attack 的第 2 個參數、非接近段時的 fd2_render_mini_char_status_panel_by_team，以及 fd2_execute_combat_hit_cinematic（第一輪當第 2 個參數、反擊輪當第 1 個參數）。依據：00028ac6, 00028ad6, 00028cef, 00028d5d, 00028e92, 00028edc, 00028f13
- 沒有回傳值：返回前最後一次寫 EAX 的是 callee 呼叫（fd2_play_palette_fade_in 或 free 等），本函式沒有設定結果。依據：0002910a, 0002910f-00029116

## 手寫組語函式
- 否：入口是 `PUSH 0x64` 加 `CALL __CHK` 的編譯器序言，接著保存 EBX/ESI/EDI/EBP 並 `SUB ESP,0x30` 配置框架，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除；0x29112 起的 POP/RET 尾段另被 fd2_play_char_intro_slide_in_anim 的 0x292EB JL 跳入共用，還原順序與兩個函式入口保存順序一致。依據：00028a6c, 00028a71, 00028a76-00028a7a, 00028e7b, 00029112-00029116

## 時序敏感
- 否：本體沒有迴圈，只依序配置緩衝區、載入資源與呼叫各段動畫；畫格動畫在 fd2_play_char_intro_slide_in_anim 與 fd2_execute_combat_hit_cinematic 內，收尾以 fd2_wait_n_bios_ticks(6) 等待。依據：00028a7d-0002910f, 00028e76, 00028e9a, 0002909f

## 計算類函式
- 否：只有 `runtime_char` 索引 ×0x50、頭像編號 ×3（+1）的資源編號與背景編號的條件選擇，不計算遊戲數值；傷害計算在 fd2_execute_combat_hit_cinematic。依據：00028ab3-00028aba, 00028c5b-00028c62, 00028b72-00028c3c

## 痕跡候選
- 接近段旗標非 0 時，收尾只釋放 0x54103 與三個背景圖層，不釋放框架 −0x20 的防守方姿勢串流緩衝區（只有旗標為 0 的路徑在 0x29018 推入它給 free）。依據：00029011, 00029016, 00029018, 0002901e-0002904e
- `data_fd2_audio_figani_sfx_bank_buf_ptr`（0x54117）與 `data_fd2_audio_figani_sfx_bank_defender_buf_ptr`（0x5411B）只在非腳本模式寫入，釋放後也不清 0；腳本模式時 0x28E7E、0x28EFB 推給 fd2_execute_combat_hit_cinematic 的是先前某次呼叫留下的值（0x5411B 在全程式只由本函式 0x28E5B 寫入）。依據：00028e35, 00028e4a, 00028e5b, 00028e7e, 00028efb, 000290e5, 000290fc
- 框架 −0x38 與 EAX（TAI.DAT 資源編號）在 EBX 單位符合職業 0x13／種族 4、5、頭像不是 0x1C、章節預設值為 0 時分岔：只有 −0x38 改成格屬性，EAX 保持 0。依據：00028bcf, 00028bfa, 00028c01, 00028c06, 00028c41

## 只以位址傳出的堆疊實體
- 框架 −0x40 起 8 byte（−0x40～−0x39）的格屬性輸出區塊：位址以第 3 個參數傳給 fd2_read_tile_attribute_at_pos 兩次（0x28B99 `MOV EDX,ESP` 給 0x28BA5 的呼叫，0x28BB6 `MOV EAX,ESP` 給 0x28BC2 的呼叫，兩處 ESP 都是入口 −0x40），之後只讀 +6 byte 當 BG.DAT 背景編號。依據：00028b99, 00028b9b, 00028ba5, 00028bad, 00028bb6, 00028bb8, 00028bc2, 00028c01, 00028c0c
