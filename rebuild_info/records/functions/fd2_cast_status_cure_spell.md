# fd2_cast_status_cure_spell

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者清除；結尾經 0x22BB7 的 fd2_composite_battle_frame_zero 片段 POP 四個暫存器與不帶位元組數的 RET 返回）：施法者的 `runtime_char` 索引，只原樣轉傳給 fd2_animate_spell_impact_per_target 與 fd2_animate_status_effect_overlay_flicker 的第 1 個參數，而兩者都不讀它。依據：00022b10, 00022b14, 00022b28, 00022b2c, 00022bc5
- 第 2 個堆疊參數（入口 ESP +8）：法術編號，轉傳給兩個動畫函式當第 2 個參數，本體不另外使用。依據：00022b0c, 00022b24
- 第 3 個堆疊參數（入口 ESP +0xC）：目標數，轉傳給兩個動畫函式當第 3 個參數，並當逐目標迴圈的有號上限。依據：00022b08, 00022b20, 00022b45, 00022b49
- 第 4 個堆疊參數（入口 ESP +0x10）：目標的 `runtime_char` 索引 byte 陣列位址，轉傳給兩個動畫函式當第 4 個參數，迴圈中每項乘 0x50 取目標紀錄並傳給治療、數字與未命中顯示。依據：00022b04, 00022b1c, 00022b4b, 00022b4f, 00022b82
- 第 5 個堆疊參數（入口 ESP +0x14）：要檢查並清除的狀態 byte 在 `runtime_char` 內的位移，加到目標紀錄位址後讀寫該 byte。依據：00022b79, 00022b7d, 00022b7f, 00022ba9
- 沒有回傳值的用途：迴圈結束時 JGE 到 0x22BB7 呼叫 fd2_composite_battle_frame(0) 後返回，不設定 EAX。依據：00022b49, 00022bb7-00022bc5

## 手寫組語函式
- 否：入口是 `PUSH 0x24` 加 `CALL __CHK` 的編譯器序言，保存四個暫存器；×0x50 以 SHL 2、ADD、SHL 4 組成，迴圈條件放在尾端，結尾以條件跳躍併入與 fd2_play_chapter_21_hidden_stage_unlock_cinematic 共用的 0x22BB7 收尾，都是編譯器產生的寫法。依據：00022af6, 00022afb, 00022b00-00022b03, 00022b53-00022b5a, 00022b45, 00022b49

## 時序敏感
- 否：本體的逐目標迴圈只讀寫 `runtime_char` 欄位並呼叫治療計算與只入列的 fd2_show_damage_number／fd2_show_miss_indicator，沒有等待或硬體存取；畫格節奏由另外認定的 fd2_animate_spell_impact_per_target 與 fd2_animate_status_effect_overlay_flicker 決定。依據：00022b14, 00022b2c, 00022b38-00022bb5

## 計算類函式
- 否：本體自己只把（等級，職業 9～0x18 再加 30）×4 的整數加到 data_fd2_battle_pending_xp_credit 並把狀態 byte 清成 0，沒有亂數、除法或浮點，輸入只有等級、職業與狀態 byte；治療量的計算在另外認定的 fd2_apply_hp_heal_and_award_xp。依據：00022b64-00022b76, 00022b92, 00022ba9-00022baf

## 痕跡候選
- 等級加成（含進階職業 +30）在測試狀態 byte 之前對每個目標都計算，但只有狀態 byte 不為 0 的治癒路徑使用；未命中路徑直接丟棄。依據：00022b64-00022b76, 00022b8a, 00022b38-00022b44
- 第 1 個參數（施法者索引）本體不使用，只轉傳給兩個都不讀它的動畫函式。依據：00022b10, 00022b28

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域框架，也沒有把堆疊位址複製到暫存器的指令；傳給 callee 的都是值與呼叫者傳入的陣列位址。依據：00022b00-00022b03, 00022b04-00022b28
