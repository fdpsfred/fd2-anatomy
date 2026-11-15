# fd2_execute_variant_b_heal_cast

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除，經共用尾段 0x21190 以不帶位元組數的 RET 返回）：施法者的 runtime_char 索引，轉給兩個動畫函式的第 1 個參數與 fd2_deduct_caster_mp 的第 1 個參數。依據：00021b3e, 00021b50, 00021b5d, 00021b61, 000211a3
- 第 2 個堆疊參數（入口 ESP +8）：法術編號，轉給 fd2_animate_spell_impact_per_target、fd2_animate_status_effect_overlay_flicker、fd2_deduct_caster_mp 與 fd2_apply_heal_spell_to_target 的第 2 個參數。依據：00021b26, 00021b3d, 00021b4f, 00021b5c, 00021b6d
- 第 3 個堆疊參數（入口 ESP +0xC）：目標數，轉給兩個動畫函式的第 3 個參數，也是目標迴圈的有號上限。依據：00021b2a, 00021b3c, 00021b4e, 00021b90, 00021b92
- 第 4 個堆疊參數（入口 ESP +0x10）：被治療角色 runtime_char 索引 byte 陣列的位址，轉給兩個動畫函式的第 4 個參數，迴圈中逐項讀出目標索引。依據：00021b38, 00021b4a, 00021b6e, 00021b72, 00021b7f
- 沒有回傳值：迴圈結束後 JMP 進共用尾段 0x21190，EAX 是 fd2_animate_spell_projectile_paths 的殘值。依據：00021b94, 00021190-000211a3

## 手寫組語函式
- 否：入口是 `PUSH 0x24` 加 `CALL __CHK` 的編譯器序言，其餘是保存暫存器、全域清 0、cdecl 呼叫與 `ADD ESP` 清除，結尾併入編譯器的共用尾段。依據：00021b18-00021b1d, 00021b22-00021b25, 00021b2e, 00021b42, 00021b47, 00021b94

## 時序敏感
- 否：本體只依序呼叫兩個動畫函式與扣 MP，再對每個目標呼叫治療與數字顯示；迴圈次數是目標數，每輪只有幾條指令加呼叫，畫格節奏在 callee 內。依據：00021b42, 00021b54, 00021b61, 00021b6d-00021b92

## 計算類函式
- 否：治療量由 fd2_apply_heal_spell_to_target 計算、MP 由 fd2_deduct_caster_mp 扣除，本函式只把回傳值交給數字顯示。依據：00021b61, 00021b77, 00021b86, 00021b87

## 痕跡候選
- 傳給 fd2_animate_status_effect_overlay_flicker 第 2 個參數的法術編號依 callee 紀錄最後只成為 fd2_tile_blit_24x24_solid_color 不讀的第 4 個參數。依據：00021b4f, 00021b54

## 只以位址傳出的堆疊實體
- 無：本函式沒有把堆疊位址複製到暫存器或傳給 callee；第 4 個參數的陣列由呼叫者提供。依據：00021b22-00021b94
